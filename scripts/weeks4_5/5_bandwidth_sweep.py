import os
import json
import glob
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

TARGET_SR = 24000
BANDWIDTHS = {
    "narrowband_3k4": 3400.0,
    "wideband_7k0": 7000.0,
    "fullband_11k5": 11500.0,
}

def apply_lowpass(audio: np.ndarray, cutoff_hz: float, fs: int = TARGET_SR, order: int = 8) -> np.ndarray:
    nyq = 0.5 * fs
    norm_cutoff = min(cutoff_hz / nyq, 0.99)
    sos = butter(order, norm_cutoff, btype="low", output="sos")
    filtered = sosfiltfilt(sos, audio)
    return filtered.astype(np.float32)

def process_condition(condition_dir: str):
    cond_name = os.path.basename(os.path.normpath(condition_dir))
    wav_files = sorted(glob.glob(os.path.join(condition_dir, "*.wav")))
    wav_files = [w for w in wav_files if not w.endswith("_full_raw.wav")]

    if not wav_files:
        print(f"[Skip] No sliced .wav clips found in {condition_dir}")
        return

    for bw_label, cutoff in BANDWIDTHS.items():
        out_dir = os.path.join("recordings", f"{cond_name}_{bw_label}")
        os.makedirs(out_dir, exist_ok=True)
        for wav_path in wav_files:
            y, sr = sf.read(wav_path, dtype="float32")
            if y.ndim != 1:
                raise ValueError(f"Expected mono audio, got {y.shape} in {wav_path}")
            if sr != TARGET_SR:
                raise ValueError(f"Expected {TARGET_SR} Hz, got {sr} Hz in {wav_path}")
            y_filt = apply_lowpass(y, cutoff_hz=cutoff, fs=sr)
            out_path = os.path.join(out_dir, os.path.basename(wav_path))
            sf.write(out_path, y_filt, TARGET_SR)
        print(f"[Done] Created {len(wav_files)} clips -> {out_dir}/ ({cutoff} Hz LPF)")

if __name__ == "__main__":
    base_rec = "recordings"
    if not os.path.exists(base_rec):
        print("No 'recordings/' directory found. Run Week 1-3 capture scripts first.")
    else:
        for entry in sorted(os.listdir(base_rec)):
            full_path = os.path.join(base_rec, entry)
            if os.path.isdir(full_path) and not any(entry.endswith(bw) for bw in BANDWIDTHS):
                process_condition(full_path)
