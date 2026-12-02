from __future__ import annotations
import argparse
import os
import json
import numpy as np
import pandas as pd
import soundfile as sf
import librosa
import matplotlib.pyplot as plt
from scipy.signal import welch
from pystoi import stoi

TARGET_SR = 24000
CLEAN_DIR = "data/master"
REC_BASE = "recordings"
RESULTS_DIR = "results"
OUT_DIR = "analysis_outputs"

def compute_rms_normalized_difference_db(clean: np.ndarray, degraded: np.ndarray) -> float:
    n = min(len(clean), len(degraded))
    c = clean[:n].astype(np.float64)
    d = degraded[:n].astype(np.float64)
    c = c / (np.sqrt(np.mean(c**2)) + 1e-12)
    d = d / (np.sqrt(np.mean(d**2)) + 1e-12)
    noise = c - d
    p_sig = np.mean(c**2)
    p_noise = np.mean(noise**2) + 1e-12
    return float(10.0 * np.log10(p_sig / p_noise))

def compute_f0_and_energy(clean: np.ndarray, degraded: np.ndarray, sr: int = TARGET_SR):
    n = min(len(clean), len(degraded))
    c = clean[:n]
    d = degraded[:n]

    f0_c, v_c, _ = librosa.pyin(c, fmin=65, fmax=400, sr=sr, frame_length=1024, hop_length=256)
    f0_d, v_d, _ = librosa.pyin(d, fmin=65, fmax=400, sr=sr, frame_length=1024, hop_length=256)

    min_frames = min(len(f0_c), len(f0_d))
    f0_c, f0_d = f0_c[:min_frames], f0_d[:min_frames]
    valid = (~np.isnan(f0_c)) & (~np.isnan(f0_d))

    f0_rmse = float(np.sqrt(np.mean((f0_c[valid] - f0_d[valid])**2))) if np.sum(valid) > 5 else np.nan

    rms_c = librosa.feature.rms(y=c, frame_length=1024, hop_length=256)[0]
    rms_d = librosa.feature.rms(y=d, frame_length=1024, hop_length=256)[0]
    m_rms = min(len(rms_c), len(rms_d))
    if m_rms > 5 and np.std(rms_c[:m_rms]) > 1e-8 and np.std(rms_d[:m_rms]) > 1e-8:
        energy_corr = float(np.corrcoef(rms_c[:m_rms], rms_d[:m_rms])[0, 1])
    else:
        energy_corr = np.nan

    return f0_rmse, energy_corr

def analyze_all(
    clean_dir: str = CLEAN_DIR,
    rec_base: str = REC_BASE,
    results_dir: str = RESULTS_DIR,
    out_dir: str = OUT_DIR,
    manifest_path: str | None = None,
):
    os.makedirs(out_dir, exist_ok=True)
    manifest_path = manifest_path or os.path.join(clean_dir, "master_manifest.json")
    if not os.path.exists(manifest_path):
        raise FileNotFoundError(f"Missing manifest: {manifest_path}")

    with open(manifest_path) as f:
        raw = json.load(f); manifest = raw["clips"] if isinstance(raw, dict) and "clips" in raw else raw

    conditions = [d for d in sorted(os.listdir(rec_base)) if os.path.isdir(os.path.join(rec_base, d))]
    summary_rows = []
    psd_curves = {}

    for cond in conditions:
        cond_dir = os.path.join(rec_base, cond)
        snrs, stois, f0_rmses, e_corrs = [], [], [], []
        psd_accum = None
        psd_count = 0

        for item in manifest:
            clean_path = item.get("clean_path", item.get("path"))
            deg_path = os.path.join(cond_dir, f"{item['id']}.wav")
            if not (os.path.exists(clean_path) and os.path.exists(deg_path)):
                continue

            c, sr_c = sf.read(clean_path, dtype="float32")
            d, sr_d = sf.read(deg_path, dtype="float32")
            if sr_c != TARGET_SR or sr_d != TARGET_SR:
                raise ValueError(f"Expected {TARGET_SR} Hz: {clean_path}={sr_c}, {deg_path}={sr_d}")
            if c.ndim != 1 or d.ndim != 1:
                raise ValueError(f"Expected mono audio: {clean_path}, {deg_path}")
            if not np.any(c) or not np.any(d):
                raise ValueError(f"Silent clip cannot produce meaningful relative metrics: {clean_path}, {deg_path}")
            n = min(len(c), len(d))
            if n < TARGET_SR * 0.5:
                continue

            snrs.append(compute_rms_normalized_difference_db(c[:n], d[:n]))
            stois.append(float(stoi(c[:n], d[:n], TARGET_SR, extended=False)))
            f0_err, e_cor = compute_f0_and_energy(c[:n], d[:n], TARGET_SR)
            if not np.isnan(f0_err):
                f0_rmses.append(f0_err)
            if not np.isnan(e_cor):
                e_corrs.append(e_cor)

            freqs, pxx = welch(d[:n], fs=TARGET_SR, nperseg=2048)
            pxx_db = 10.0 * np.log10(pxx + 1e-12)
            psd_accum = pxx_db if psd_accum is None else (psd_accum + pxx_db)
            psd_count += 1

        if psd_count > 0:
            psd_curves[cond] = (freqs, psd_accum / psd_count)

        wer_val, cer_val = np.nan, np.nan
        wer_json = os.path.join(cond_dir, "wer_results.json")
        if not os.path.exists(wer_json) and results_dir:
            wer_json = os.path.join(results_dir, cond, "wer_results.json")
        if os.path.exists(wer_json):
            with open(wer_json) as wf:
                wdata = json.load(wf)
                wer_raw = wdata.get("overall_wer")
                cer_raw = wdata.get("overall_cer")
                wer_val = float(wer_raw) * 100.0 if wer_raw is not None else np.nan
                cer_val = float(cer_raw) * 100.0 if cer_raw is not None else np.nan

        summary_rows.append({
            "Condition": cond,
            "Clips_Evaluated": len(snrs),
            "WER_pct": round(wer_val, 2) if not np.isnan(wer_val) else None,
            "CER_pct": round(cer_val, 2) if not np.isnan(cer_val) else None,
            "Mean_RMS_Normalized_Difference_dB": round(float(np.mean(snrs)), 2) if snrs else None,
            "Mean_STOI": round(float(np.mean(stois)), 4) if stois else None,
            "F0_RMSE_Hz": round(float(np.mean(f0_rmses)), 2) if f0_rmses else None,
            "Energy_Corr": round(float(np.mean(e_corrs)), 4) if e_corrs else None,
        })

    df = pd.DataFrame(summary_rows)
    csv_path = os.path.join(out_dir, "final_comparison_table.csv")
    df.to_csv(csv_path, index=False)
    print(f"Saved summary metrics table -> {csv_path}")
    print(df.to_string(index=False))

    # Figure 1: WER & STOI across conditions
    if not df.empty:
        fig, ax1 = plt.subplots(figsize=(10, 5), dpi=300)
        x = np.arange(len(df))
        width = 0.38

        wer_plot = pd.to_numeric(df["WER_pct"], errors="coerce")
        stoi_plot = pd.to_numeric(df["Mean_STOI"], errors="coerce") * 100.0

        ax1.bar(x - width/2, wer_plot, width, label="Word Error Rate (WER % - Lower is Better)", color="#C0392B")
        ax1.bar(x + width/2, stoi_plot, width, label="STOI x 100 (not percent correct)", color="#2471A3")
        ax1.set_xticks(x)
        ax1.set_xticklabels(df["Condition"], rotation=25, ha="right", fontsize=9)
        ax1.set_ylabel("WER (%) / STOI x 100")
        ax1.set_title("ASR Word Error Rate vs. Speech Intelligibility (STOI) Across Modulation Links")
        ax1.legend()
        ax1.grid(axis="y", linestyle="--", alpha=0.4)
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, "fig1_wer_and_stoi_comparison.png"))
        plt.close()

        # Figure 2: Prosody F0 RMSE
        fig, ax = plt.subplots(figsize=(9, 4.5), dpi=300)
        ax.bar(df["Condition"], pd.to_numeric(df["F0_RMSE_Hz"], errors="coerce"), color="#1E8449", width=0.5)
        ax.set_ylabel("Pitch F0 RMSE (Hz)")
        ax.set_title("Prosodic Fundamental Frequency (F0) Error Across Modulation Schemes")
        plt.xticks(rotation=25, ha="right", fontsize=9)
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, "fig2_prosody_f0_preservation.png"))
        plt.close()

    # Figure 3: Average Power Spectral Density (PSD)
    if psd_curves:
        fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
        for cond, (freqs, pxx_db) in psd_curves.items():
            ax.plot(freqs / 1000.0, pxx_db, label=cond, linewidth=1.4)
        ax.set_xlim(0, 12)
        ax.set_xlabel("Frequency (kHz)")
        ax.set_ylabel("Power Spectral Density (dB/Hz)")
        ax.set_title("Recovered Speech Spectral Envelope Comparison (0 - 12 kHz)")
        ax.legend(fontsize=8, loc="upper right")
        ax.grid(True, linestyle="--", alpha=0.4)
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, "fig3_psd_spectral_comparison.png"))
        plt.close()

    print(f"All figures saved in {out_dir}/")


def main():
    parser = argparse.ArgumentParser(description="Compute ASR, acoustic, and prosodic metrics and generate plots.")
    parser.add_argument("--clean-dir", default=CLEAN_DIR)
    parser.add_argument("--manifest", default=None)
    parser.add_argument("--rec-base", default=REC_BASE)
    parser.add_argument("--results-dir", default=RESULTS_DIR)
    parser.add_argument("--out-dir", default=OUT_DIR)
    args = parser.parse_args()
    analyze_all(
        clean_dir=args.clean_dir,
        rec_base=args.rec_base,
        results_dir=args.results_dir,
        out_dir=args.out_dir,
        manifest_path=args.manifest,
    )


if __name__ == "__main__":
    main()
