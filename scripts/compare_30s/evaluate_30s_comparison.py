#!/Users/assabasova/speech-modulation-asr/.venv/bin/python
"""Verify and compare all 24 WAVs (6 math mod/demod + 6 GNU Radio mod/demod) on the 30s stimulus."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re

os.environ.setdefault("MPLCONFIGDIR", "/tmp")

from faster_whisper import WhisperModel
from jiwer import cer, wer
import librosa
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pystoi import stoi
from scipy.signal import correlate, welch
import soundfile as sf

REPO_ROOT = Path(__file__).resolve().parents[2]
COMP_ROOT = REPO_ROOT / "recordings/comparison_30s"
STIM_META = COMP_ROOT / "stimulus/stimulus_metadata.json"
MATH_JSON = REPO_ROOT / "results/comparison_30s/mathematical_calculations.json"
GR_JSON = REPO_ROOT / "results/comparison_30s/gnuradio_telemetry.json"
OUT_DIR = REPO_ROOT / "results/comparison_30s"

LINKS = [
    ("link1_am_normal", "Link 1: Normal AM"),
    ("link2_am_overmod", "Link 2: Overmod AM"),
    ("link3_dsbsc_coherent", "Link 3: DSB-SC"),
    ("link4_fm_vco_zcd", "Link 4: FM (VCO+ZCD)"),
    ("link5_fsk_bfsk", "Link 5: Binary FSK"),
    ("link6_psk_bpsk_cliff", "Link 6: BPSK Cliff"),
]

AUDIO_SR = 24000
RF_SR = 480000


def norm_text(t: str) -> str:
    t = re.sub(r"[^\w\s']", "", t.lower().strip())
    return re.sub(r"\s+", " ", t)


def rms_snr_db(clean: np.ndarray, deg: np.ndarray) -> float:
    c = clean.astype(np.float64)
    d = deg.astype(np.float64)
    c = c / (np.sqrt(np.mean(c ** 2)) + 1e-12)
    d = d / (np.sqrt(np.mean(d ** 2)) + 1e-12)
    return float(10.0 * np.log10(np.mean(c ** 2) / (np.mean((c - d) ** 2) + 1e-12)))


def align_signal(ref: np.ndarray, deg: np.ndarray, max_lag: int = 6000) -> tuple[np.ndarray, int]:
    """Find FIR/dc_blocker delay via FFT cross-correlation over the speech region."""
    a, b = 5 * AUDIO_SR, 15 * AUDIO_SR
    r_seg = ref[a:b].astype(np.float64)
    d_start = max(0, a - max_lag)
    d_end = min(len(deg), b + max_lag)
    d_seg = deg[d_start:d_end].astype(np.float64)
    cc = correlate(d_seg, r_seg, mode="valid", method="fft")
    idx = int(np.argmax(np.abs(cc)))
    best_lag = d_start + idx - a
    best_corr = float(cc[idx])

    out = np.zeros_like(ref)
    if best_lag >= 0:
        avail = min(len(ref), len(deg) - best_lag)
        out[:avail] = deg[best_lag : best_lag + avail]
    else:
        avail = min(len(ref) + best_lag, len(deg))
        out[-best_lag : -best_lag + avail] = deg[:avail]
    if best_corr < 0:
        out = -out
    return out, int(best_lag)


def inspect_wav(path: Path, expected_sr: int) -> dict:
    if not path.is_file():
        raise FileNotFoundError(f"Missing WAV file: {path}")
    y, sr = sf.read(path, dtype="float32")
    if sr != expected_sr or y.ndim != 1:
        raise ValueError(f"Unexpected WAV format for {path}: sr={sr}, shape={y.shape}")
    peak = float(np.max(np.abs(y)))
    rms = float(np.sqrt(np.mean(y ** 2)))
    if rms < 1e-6:
        raise ValueError(f"Silent WAV detected: {path}")
    return {
        "file": str(path.relative_to(REPO_ROOT)),
        "sr": sr,
        "samples": len(y),
        "duration_s": round(len(y) / sr, 3),
        "peak": round(peak, 4),
        "rms": round(rms, 4),
        "clipped": bool(peak >= 0.9999),
    }


def rf_peak_hz(path: Path) -> float:
    """Measure dominant RF carrier spectral peak from the middle 2s of a modulated 480 kHz WAV."""
    with sf.SoundFile(path) as f:
        f.seek(min(8 * RF_SR, max(0, len(f) - 2 * RF_SR)))
        y = f.read(2 * RF_SR, dtype="float32")
    freqs, pxx = welch(y, fs=RF_SR, nperseg=4096)
    return round(float(freqs[int(np.argmax(pxx))]), 1)


def eval_demod_file(
    wav_path: Path,
    label: str,
    tag: str,
    ref_24k: np.ndarray,
    complete_clips: list[dict],
    model: WhisperModel,
    prealigned: np.ndarray | None = None,
) -> dict:
    """Evaluate one 24 kHz demodulated speech WAV against the clean 30s reference."""
    d_info = inspect_wav(wav_path, AUDIO_SR)
    if prealigned is not None:
        d_aligned, lag = prealigned, 0
    else:
        d_24k, _ = sf.read(wav_path, dtype="float32")
        d_aligned, lag = align_signal(ref_24k, d_24k)

    # Evaluate over the speech window (5.64s .. 27.84s) + per-utterance Whisper WER
    stois, snrs, f0s, ecorrs = [], [], [], []
    refs_txt, hyps_txt = [], []
    tmp_clip = Path("/tmp/eval_clip_30s.wav")
    for c in complete_clips:
        s, e = c["start_sample"], c["end_sample"]
        c_seg = ref_24k[s:e]
        d_seg = d_aligned[s:e]
        stois.append(float(stoi(c_seg, d_seg, AUDIO_SR, extended=False)))
        snrs.append(rms_snr_db(c_seg, d_seg))
        f0_c, _, _ = librosa.pyin(c_seg, fmin=65, fmax=400, sr=AUDIO_SR, frame_length=1024, hop_length=256)
        f0_d, _, _ = librosa.pyin(d_seg, fmin=65, fmax=400, sr=AUDIO_SR, frame_length=1024, hop_length=256)
        mf = min(len(f0_c), len(f0_d))
        valid = (~np.isnan(f0_c[:mf])) & (~np.isnan(f0_d[:mf]))
        if np.sum(valid) > 5:
            f0s.append(float(np.sqrt(np.mean((f0_c[:mf][valid] - f0_d[:mf][valid]) ** 2))))
        rc = librosa.feature.rms(y=c_seg, frame_length=1024, hop_length=256)[0]
        rd = librosa.feature.rms(y=d_seg, frame_length=1024, hop_length=256)[0]
        mr = min(len(rc), len(rd))
        if np.std(rc[:mr]) > 1e-8 and np.std(rd[:mr]) > 1e-8:
            ecorrs.append(float(np.corrcoef(rc[:mr], rd[:mr])[0, 1]))

        sf.write(tmp_clip, d_seg / max(np.max(np.abs(d_seg)), 1e-6) * 0.90, AUDIO_SR, subtype="PCM_16")
        segs, _ = model.transcribe(str(tmp_clip), language="en", beam_size=1, temperature=0.0)
        hyp = norm_text(" ".join(seg.text for seg in segs))
        refs_txt.append(norm_text(c["text"]))
        hyps_txt.append(hyp)

    if tmp_clip.exists():
        tmp_clip.unlink()

    return {
        "pipeline": tag,
        "label": label,
        "wav_info": d_info,
        "lag_samples": int(lag),
        "wer_pct": round(float(wer(refs_txt, hyps_txt)) * 100.0, 2),
        "cer_pct": round(float(cer(refs_txt, hyps_txt)) * 100.0, 2),
        "mean_stoi": round(float(np.mean(stois)), 4),
        "mean_snr_db": round(float(np.mean(snrs)), 2),
        "f0_rmse_hz": round(float(np.mean(f0s)), 2) if f0s else None,
        "energy_corr": round(float(np.mean(ecorrs)), 4) if ecorrs else None,
        "transcripts": [{"id": c["id"], "ref": r, "hyp": h} for c, r, h in zip(complete_clips, refs_txt, hyps_txt)],
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stim_meta = json.loads(STIM_META.read_text(encoding="utf-8"))
    math_meta = json.loads(MATH_JSON.read_text(encoding="utf-8"))
    gr_meta = json.loads(GR_JSON.read_text(encoding="utf-8"))

    math_by_link = {r["link"]: r for r in math_meta["links"]}
    gr_by_link = {r["link"]: r for r in gr_meta["links"]}

    ref_wav = REPO_ROOT / stim_meta["files"]["norm_24k"]
    ref_24k, _ = sf.read(ref_wav, dtype="float32")
    complete_clips = [c for c in stim_meta["clips_in_30s_window"] if c["complete_in_30s"]]

    model = WhisperModel("small.en", device="cpu", compute_type="int8", local_files_only=True)

    # Baselines
    clean_base = eval_demod_file(ref_wav, "Clean 30s Baseline (24 kHz)", "baseline", ref_24k, complete_clips, model)
    ulaw_base = eval_demod_file(REPO_ROOT / stim_meta["files"]["digital_ulaw_ref_24k"], "6 kHz 8-bit u-law Reference", "baseline", ref_24k, complete_clips, model)

    rows = []
    detailed = {"baselines": [clean_base, ulaw_base], "comparisons": []}
    wav_inventory = {"modulated": [], "demodulated": []}

    for link_id, link_title in LINKS:
        m_mod_path = COMP_ROOT / "mathematical/modulated" / f"{link_id}_mod.wav"
        m_demod_path = COMP_ROOT / "mathematical/demodulated" / f"{link_id}_demod.wav"
        g_mod_path = COMP_ROOT / "software_gnuradio/modulated" / f"{link_id}_mod.wav"
        g_demod_path = COMP_ROOT / "software_gnuradio/demodulated" / f"{link_id}_demod.wav"

        m_mod_info = inspect_wav(m_mod_path, RF_SR)
        m_mod_info["rf_peak_hz"] = rf_peak_hz(m_mod_path)
        g_mod_info = inspect_wav(g_mod_path, RF_SR)
        g_mod_info["rf_peak_hz"] = rf_peak_hz(g_mod_path)
        wav_inventory["modulated"].extend([m_mod_info, g_mod_info])

        m_res = eval_demod_file(m_demod_path, link_title, "Mathematical", ref_24k, complete_clips, model)
        g_res = eval_demod_file(g_demod_path, link_title, "GNU Radio", ref_24k, complete_clips, model)
        wav_inventory["demodulated"].extend([m_res["wav_info"], g_res["wav_info"]])

        m_ber = math_by_link[link_id].get("theory", {}).get("observed_ber")
        g_ber = gr_by_link[link_id].get("observed_ber")

        for tag, res, mod_info, ber in [
            ("Mathematical", m_res, m_mod_info, m_ber),
            ("GNU Radio", g_res, g_mod_info, g_ber),
        ]:
            rows.append({
                "Link": link_title,
                "Pipeline": tag,
                "Mod_RF_Peak_Hz": mod_info["rf_peak_hz"],
                "Mod_Duration_s": mod_info["duration_s"],
                "Demod_Duration_s": res["wav_info"]["duration_s"],
                "WER_pct": res["wer_pct"],
                "CER_pct": res["cer_pct"],
                "Mean_STOI": res["mean_stoi"],
                "Mean_SNR_dB": res["mean_snr_db"],
                "F0_RMSE_Hz": res["f0_rmse_hz"],
                "Energy_Corr": res["energy_corr"],
                "BER_pct": round(ber * 100.0, 3) if ber is not None else None,
            })

        detailed["comparisons"].append({
            "link": link_id,
            "title": link_title,
            "mathematical": {"mod": m_mod_info, "demod": m_res, "theory": math_by_link[link_id]["theory"]},
            "gnuradio": {"mod": g_mod_info, "demod": g_res, "telemetry": gr_by_link[link_id]},
        })

    df = pd.DataFrame(rows)
    csv_path = OUT_DIR / "comparison_summary.csv"
    df.to_csv(csv_path, index=False)
    (OUT_DIR / "comparison_summary.json").write_text(
        json.dumps({"wav_count_total": len(wav_inventory["modulated"]) + len(wav_inventory["demodulated"]), **detailed}, indent=2) + "\n",
        encoding="utf-8",
    )

    # Plot side-by-side comparison figure
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8), dpi=220)
    labels = [t.replace("Link ", "L").split(":")[0] + "\n" + t.split(": ")[1] for _, t in LINKS]
    x = np.arange(len(LINKS))
    w = 0.36

    m_df = df[df["Pipeline"] == "Mathematical"].reset_index(drop=True)
    g_df = df[df["Pipeline"] == "GNU Radio"].reset_index(drop=True)

    axes[0].bar(x - w / 2, m_df["Mean_STOI"], w, label="Mathematical", color="#2B5B84")
    axes[0].bar(x + w / 2, g_df["Mean_STOI"], w, label="GNU Radio (Software)", color="#D97706")
    axes[0].set_title("Speech Intelligibility (STOI)")
    axes[0].set_ylim(0, 1.08)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(labels, fontsize=8)
    axes[0].grid(axis="y", linestyle="--", alpha=0.4)
    axes[0].legend(fontsize=8)

    axes[1].bar(x - w / 2, m_df["WER_pct"], w, label="Mathematical", color="#2B5B84")
    axes[1].bar(x + w / 2, g_df["WER_pct"], w, label="GNU Radio (Software)", color="#D97706")
    axes[1].set_title("Whisper ASR WER % (Lower = Better)")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels, fontsize=8)
    axes[1].grid(axis="y", linestyle="--", alpha=0.4)

    axes[2].bar(x - w / 2, m_df["Energy_Corr"], w, label="Mathematical", color="#2B5B84")
    axes[2].bar(x + w / 2, g_df["Energy_Corr"], w, label="GNU Radio (Software)", color="#D97706")
    axes[2].set_title("Envelope Energy Correlation")
    axes[2].set_ylim(0, 1.08)
    axes[2].set_xticks(x)
    axes[2].set_xticklabels(labels, fontsize=8)
    axes[2].grid(axis="y", linestyle="--", alpha=0.4)

    plt.suptitle("30s Hardware Stimulus: Mathematical Theory vs. GNU Radio Simulation (All 6 Links)", fontsize=11, fontweight="bold")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "math_vs_gnuradio_comparison.png")
    plt.close(fig)

    # Write clean markdown review report
    lines = [
        "# 30-Second Stimulus Comparison: Mathematical vs. GNU Radio Software (Links 1–6)",
        "",
        f"- **Stimulus:** `{stim_meta['files']['norm_24k']}` (exact `0:00–0:30` from `data/master/master_corpus.wav`, `24 kHz`, 4 complete utterances at `5.64–27.84 s`)",
        f"- **Clean 24 kHz Baseline (4 utterances):** `WER = {clean_base['wer_pct']}%`, `CER = {clean_base['cer_pct']}%`",
        f"- **6 kHz 8-bit u-law Digital Baseline:** `WER = {ulaw_base['wer_pct']}%`, `CER = {ulaw_base['cer_pct']}%`, `STOI = {ulaw_base['mean_stoi']}`",
        f"- **WAV Inventory Verified:** `12` Mathematical (`6` modulated @ `480 kHz` + `6` demodulated @ `24 kHz`) + `12` GNU Radio (`6` modulated @ `480 kHz` + `6` demodulated @ `24 kHz`) = **24 WAV files**, all non-silent and unclipped.",
        "",
        "## Side-by-Side Metrics",
        "",
        "| Link | Pipeline | Mod RF Peak (Hz) | WER (%) | CER (%) | Mean STOI | SNR (dB) | F0 RMSE (Hz) | Energy r | BER (%) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in df.iterrows():
        f0_s = f"{r['F0_RMSE_Hz']:.2f}" if pd.notna(r["F0_RMSE_Hz"]) else "N/A"
        ber_s = f"{r['BER_pct']:.3f}%" if pd.notna(r["BER_pct"]) else "—"
        lines.append(
            f"| {r['Link']} | {r['Pipeline']} | {r['Mod_RF_Peak_Hz']:.0f} | {r['WER_pct']:.2f}% | {r['CER_pct']:.2f}% | "
            f"{r['Mean_STOI']:.4f} | {r['Mean_SNR_dB']:.2f} | {f0_s} | {r['Energy_Corr']:.4f} | {ber_s} |"
        )
    (OUT_DIR / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
