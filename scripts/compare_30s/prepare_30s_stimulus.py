#!/usr/bin/env python3
"""Extract and reformat the exact 0:00-0:30 hardware stimulus from master_corpus.wav."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, filtfilt, resample_poly

REPO_ROOT = Path(__file__).resolve().parents[2]
MASTER_WAV = REPO_ROOT / "data/master/master_corpus.wav"
MANIFEST_PATH = REPO_ROOT / "data/master/master_manifest.json"
OUT_DIR = REPO_ROOT / "recordings/comparison_30s/stimulus"

AUDIO_SR = 24000
RF_SR = 480000
DIGITAL_SR = 6000
DURATION_S = 30.0


def ulaw_quantize_8bit(x_6k: np.ndarray, mu: float = 255.0) -> tuple[np.ndarray, np.ndarray]:
    """Quantize [-1, 1] speech using G.711-style mu-law encoding at 6 kHz (6,000 samples/s x 8 bits = 48 kbit/s; standard G.711 telephony uses 8 kHz and 64 kbit/s)."""
    x_clip = np.clip(x_6k, -1.0, 1.0).astype(np.float64)
    comp = np.sign(x_clip) * np.log1p(mu * np.abs(x_clip)) / np.log1p(mu)
    # 8-bit unsigned index 0..255 centered at 127.5
    q = np.clip(np.round((comp + 1.0) * 127.5), 0, 255).astype(np.uint8)
    bits = np.unpackbits(q, bitorder="big")
    return q, bits


def ulaw_dequantize_8bit(bits: np.ndarray, mu: float = 255.0) -> np.ndarray:
    """Decode 8-bit MSB-first mu-law bitstream back to [-1, 1] 6 kHz speech."""
    usable = (len(bits) // 8) * 8
    q = np.packbits(bits[:usable], bitorder="big").astype(np.float64)
    comp = (q / 127.5) - 1.0
    x = np.sign(comp) * ((1.0 + mu) ** np.abs(comp) - 1.0) / mu
    return x.astype(np.float32)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    y_full, sr = sf.read(MASTER_WAV, dtype="float32")
    if sr != AUDIO_SR or y_full.ndim != 1:
        raise ValueError(f"Expected 24 kHz mono master WAV, got sr={sr}, shape={y_full.shape}")

    n_samples = int(DURATION_S * AUDIO_SR)  # 720,000 samples = 30.000 s
    y_raw = y_full[:n_samples].astype(np.float32)
    raw_peak = float(np.max(np.abs(y_raw)))
    raw_rms = float(np.sqrt(np.mean(y_raw ** 2)))

    # Normalize to 0.95 peak so AM modulation depths (m=0.70, m=1.35) & quantizer scale cleanly
    y_norm = (y_raw / max(raw_peak, 1e-8) * 0.95).astype(np.float32)
    norm_peak = float(np.max(np.abs(y_norm)))
    norm_rms = float(np.sqrt(np.mean(y_norm ** 2)))

    # Upsampled 480 kHz baseband (20x) for continuous RF math
    y_480k = resample_poly(y_norm, RF_SR // AUDIO_SR, 1).astype(np.float32)
    # Clip gently after polyphase overshoot
    y_480k = np.clip(y_480k, -0.99, 0.99).astype(np.float32)

    # Reformatted 6 kHz -> 8-bit mu-law round-trip reference (digital baseline for Links 5 & 6)
    y_6k = np.clip(resample_poly(y_norm, 1, AUDIO_SR // DIGITAL_SR), -1.0, 1.0).astype(np.float32)
    q_bytes, bits = ulaw_quantize_8bit(y_6k)
    y_6k_rt = ulaw_dequantize_8bit(bits)
    y_24k_ulaw_rt = resample_poly(y_6k_rt, AUDIO_SR // DIGITAL_SR, 1).astype(np.float32)[:n_samples]
    b_lpf, a_lpf = butter(5, 3000.0 / (0.5 * AUDIO_SR), btype="low")
    y_24k_ulaw_rt = filtfilt(b_lpf, a_lpf, y_24k_ulaw_rt).astype(np.float32)

    raw_wav = OUT_DIR / "master_0_30s_24k_raw.wav"
    norm_wav = OUT_DIR / "master_0_30s_24k_norm.wav"
    rf_wav = OUT_DIR / "master_0_30s_480k_rf_baseband.wav"
    ulaw_wav = OUT_DIR / "master_0_30s_6k_ulaw_ref.wav"

    sf.write(raw_wav, y_raw, AUDIO_SR, subtype="PCM_16")
    sf.write(norm_wav, y_norm, AUDIO_SR, subtype="PCM_16")
    sf.write(rf_wav, y_480k, RF_SR, subtype="PCM_16")
    sf.write(ulaw_wav, np.clip(y_24k_ulaw_rt, -0.99, 0.99), AUDIO_SR, subtype="PCM_16")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    clips_in_window = []
    for c in manifest["clips"]:
        if c["end_sample"] <= n_samples:
            clips_in_window.append({
                "id": c["id"],
                "text": c["text"],
                "start_sample": c["start_sample"],
                "end_sample": c["end_sample"],
                "start_sec": round(c["start_sample"] / AUDIO_SR, 4),
                "end_sec": round(c["end_sample"] / AUDIO_SR, 4),
                "complete_in_30s": True,
            })
        elif c["start_sample"] < n_samples:
            clips_in_window.append({
                "id": c["id"],
                "text": c["text"],
                "start_sample": c["start_sample"],
                "end_sample": n_samples,
                "start_sec": round(c["start_sample"] / AUDIO_SR, 4),
                "end_sec": DURATION_S,
                "complete_in_30s": False,
            })

    meta = {
        "source_master_wav": str(MASTER_WAV.relative_to(REPO_ROOT)),
        "master_duration_sec": round(len(y_full) / AUDIO_SR, 3),
        "slice_start_sec": 0.0,
        "slice_end_sec": DURATION_S,
        "audio_sr": AUDIO_SR,
        "rf_sr": RF_SR,
        "digital_speech_sr": DIGITAL_SR,
        "digital_bit_rate_bps": DIGITAL_SR * 8,
        "n_samples_24k": n_samples,
        "n_samples_480k": len(y_480k),
        "n_digital_bytes": int(len(q_bytes)),
        "n_digital_bits": int(len(bits)),
        "raw_peak": round(raw_peak, 6),
        "raw_rms": round(raw_rms, 6),
        "norm_peak": round(norm_peak, 6),
        "norm_rms": round(norm_rms, 6),
        "files": {
            "raw_24k": str(raw_wav.relative_to(REPO_ROOT)),
            "norm_24k": str(norm_wav.relative_to(REPO_ROOT)),
            "rf_baseband_480k": str(rf_wav.relative_to(REPO_ROOT)),
            "digital_ulaw_ref_24k": str(ulaw_wav.relative_to(REPO_ROOT)),
        },
        "clips_in_30s_window": clips_in_window,
    }
    (OUT_DIR / "stimulus_metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared 30.0s stimulus ({n_samples} @ 24kHz -> {len(y_480k)} @ 480kHz, {len(bits)} bits @ 48kbps)")
    print(f"Complete utterances in 0-30s: {sum(1 for c in clips_in_window if c['complete_in_30s'])}")


if __name__ == "__main__":
    main()
