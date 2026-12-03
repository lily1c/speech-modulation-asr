"""Generate simulated RF + baseband + spectrum plots for all 6 links and Colab training curves."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import numpy as np
import soundfile as sf
from scipy.signal import welch
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parent.parent
NEURAL_REPO = Path("/Users/assabasova/.gemini/antigravity/scratch/rf-neural-receiver")
ASSETS_DIR = Path(__file__).resolve().parent / "assets"

sys.path.insert(0, str(NEURAL_REPO / "src"))
from rf_rx.links import AUDIO_SR, OSR, LinkParams, synthesize_link_iq  # noqa: E402


LINK_SPECS = [
    (
        "link1_am_normal.png",
        "Link 1: Simulated Normal AM (m = 0.70, SNR = 22 dB)",
        LinkParams("am_normal", snr_db=22.0, phase_deg=0.0, mod_index=0.70),
        "sim_am_normal",
    ),
    (
        "link2_am_overmod.png",
        "Link 2: Simulated Overmodulated AM (m = 1.35, Carrier Pinch-Off)",
        LinkParams("am_overmod", snr_db=20.0, phase_deg=0.0, mod_index=1.35),
        "sim_am_overmod",
    ),
    (
        "link3_dsbsc_phase.png",
        "Link 3: Simulated Coherent DSB-SC (LO Phase Error Δφ = 60°)",
        LinkParams("dsbsc_phase", snr_db=18.0, phase_deg=60.0),
        "sim_dsbsc_phase60",
    ),
    (
        "link4_fm_nbfm.png",
        "Link 4: Simulated Narrowband FM (Δf = 3.5 kHz, Constant Envelope)",
        LinkParams("fm_nbfm", snr_db=28.0, phase_deg=0.0, fm_dev_hz=3500.0),
        "sim_fm_nbfm",
    ),
    (
        "link5_fsk_bfsk.png",
        "Link 5: Simulated Orthogonal BFSK Digital Speech Link (SNR = 3.5 dB)",
        LinkParams("fsk_bfsk", snr_db=3.5, phase_deg=0.0),
        "sim_fsk_bfsk",
    ),
    (
        "link6_psk_cliff.png",
        "Link 6: Simulated Coherent PSK / Digital Cliff (BER = 1.5%, Phase Drift)",
        LinkParams("psk_bpsk", snr_db=3.5, phase_deg=35.0),
        "sim_qpsk_cliff",
    ),
]


def plot_link_panel(clean: np.ndarray, sim_wav: np.ndarray, params: LinkParams, title: str, out_path: Path) -> None:
    rng = np.random.default_rng(42)
    iq_2ch, clean_aligned = synthesize_link_iq(clean, params, rng)
    z = iq_2ch[0] + 1j * iq_2ch[1]
    env = np.abs(z)

    fig = plt.figure(figsize=(11.5, 5.6), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0])
    ax_rf = fig.add_subplot(gs[0, 0])
    ax_aud = fig.add_subplot(gs[0, 1])
    ax_psd = fig.add_subplot(gs[1, :])

    # 1) RF Complex Baseband (zoom onto peak active speech syllable; 12ms for digital, 60ms for analog)
    win_ms = 12.0 if params.link_name in ("fsk_bfsk", "psk_bpsk") else 60.0
    win_rf = int((win_ms / 1000.0) * AUDIO_SR * OSR)
    peak_idx_rf = int(np.argmax(np.abs(clean_aligned))) * OSR
    i0 = max(0, min(len(z) - win_rf, peak_idx_rf - win_rf // 2))
    i1 = min(len(z), i0 + win_rf)
    t_rf_ms = np.arange(i1 - i0) / (AUDIO_SR * OSR) * 1000.0

    ax_rf.plot(t_rf_ms, iq_2ch[0, i0:i1], color="#0284c7", linewidth=0.9, alpha=0.85, label="Baseband In-Phase (I)")
    ax_rf.plot(t_rf_ms, env[i0:i1], color="#d97706", linewidth=1.4, label="Envelope |I + jQ|")
    if params.link_name in ("dsbsc_phase", "psk_bpsk", "fm_nbfm"):
        ax_rf.plot(t_rf_ms, iq_2ch[1, i0:i1], color="#0f766e", linewidth=0.8, alpha=0.65, label="Quadrature (Q)")
    ax_rf.set_title(f"Simulated Complex Baseband RF ({win_ms:.0f} ms Window @ 96 kHz)", fontsize=10.5, fontweight="bold")
    ax_rf.set_xlabel("Time (ms)")
    ax_rf.set_ylabel("Norm. Amplitude")
    ax_rf.grid(True, alpha=0.25)
    ax_rf.legend(loc="upper right", fontsize=8)

    # 2) Clean vs Simulated Demodulated Speech
    n = min(len(clean_aligned), len(sim_wav))
    t_aud = np.arange(n) / AUDIO_SR
    c_norm = clean_aligned[:n] / max(float(np.max(np.abs(clean_aligned[:n]))), 1e-6)
    s_norm = sim_wav[:n] / max(float(np.max(np.abs(sim_wav[:n]))), 1e-6)
    ax_aud.plot(t_aud, c_norm, color="#0f2747", linewidth=0.9, alpha=0.65, label="Clean Speech")
    ax_aud.plot(t_aud, s_norm, color="#2563eb", linewidth=0.8, alpha=0.85, label=f"Recovered ({params.link_name})")
    ax_aud.set_title("Full-Utterance Speech Waveform Recovery (24 kHz)", fontsize=10.5, fontweight="bold")
    ax_aud.set_xlabel("Time (s)")
    ax_aud.set_ylabel("Amplitude")
    ax_aud.grid(True, alpha=0.25)
    ax_aud.legend(loc="upper right", fontsize=8)

    # 3) Welch PSD (0–8 kHz)
    fc, pc = welch(c_norm, fs=AUDIO_SR, nperseg=1024)
    fs_, ps = welch(s_norm, fs=AUDIO_SR, nperseg=1024)
    ax_psd.semilogy(fc / 1000.0, pc + 1e-12, color="#0f2747", linewidth=1.4, label="Clean Reference PSD")
    ax_psd.semilogy(fs_ / 1000.0, ps + 1e-12, color="#dc2626", linewidth=1.2, alpha=0.85, label="Simulated Demodulated PSD")
    ax_psd.set_xlim(0.0, 8.0)
    ax_psd.set_ylim(1e-9, 1e-1)
    ax_psd.set_title("Power Spectral Density (Formant & High-Frequency Fricative Preservation)", fontsize=10.5, fontweight="bold")
    ax_psd.set_xlabel("Frequency (kHz)")
    ax_psd.set_ylabel("PSD (V²/Hz)")
    ax_psd.grid(True, which="both", alpha=0.25)
    ax_psd.legend(loc="upper right", fontsize=8.5)

    fig.suptitle(title, fontsize=12.5, fontweight="bold", color="#0f2747")
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_training_history(history_json: Path, out_path: Path) -> None:
    rows = json.loads(history_json.read_text(encoding="utf-8"))
    epochs = [r["epoch"] for r in rows]
    losses = [r["train_loss"] for r in rows]
    stois = [r["val_stoi"] for r in rows]
    accs = [r["val_link_acc"] * 100.0 for r in rows]

    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.0), constrained_layout=True)

    axes[0].plot(epochs, losses, marker="o", markersize=3.5, color="#dc2626", linewidth=1.8)
    axes[0].set_title("Training Loss (L1 + MR-STFT + CE)", fontweight="bold")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Loss")
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(epochs, stois, marker="o", markersize=3.5, color="#0284c7", linewidth=1.8)
    axes[1].axhline(0.7521, color="#0f2747", linestyle="--", linewidth=1.0, label="Best: 0.7521 (Ep 25)")
    axes[1].set_title("Validation Intelligibility (STOI)", fontweight="bold")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Mean Val STOI")
    axes[1].set_ylim(0.50, 0.82)
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(fontsize=8.5)

    axes[2].plot(epochs, accs, marker="o", markersize=3.5, color="#059669", linewidth=1.8)
    axes[2].axhline(97.6, color="#0f2747", linestyle="--", linewidth=1.0, label="Peak Val: 97.6% (Ep 12)")
    axes[2].set_title("Blind 6-Link Classifier Accuracy", fontweight="bold")
    axes[2].set_xlabel("Epoch")
    axes[2].set_ylabel("Accuracy (%)")
    axes[2].set_ylim(25.0, 105.0)
    axes[2].grid(True, alpha=0.3)
    axes[2].legend(fontsize=8.5)

    fig.suptitle("RFNeuralRx Colab T4 GPU Training Progression (~20 s/epoch, 25 Epochs)", fontsize=12, fontweight="bold", color="#0f2747")
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    clean_path = REPO_ROOT / "data/master/clean/libri_89c6d81d254822430c7c.wav"
    clean, sr = sf.read(clean_path, dtype="float32")
    assert sr == AUDIO_SR

    for fname, title, params, sim_dir in LINK_SPECS:
        sim_wav, _ = sf.read(REPO_ROOT / "simulation/outputs" / sim_dir / "libri_89c6d81d254822430c7c.wav", dtype="float32")
        plot_link_panel(clean, sim_wav, params, title, ASSETS_DIR / fname)
        print(f"Generated {ASSETS_DIR / fname}")

    hist_path = NEURAL_REPO / "outputs/torch_rx/history.json"
    if hist_path.exists():
        plot_training_history(hist_path, ASSETS_DIR / "rf_neural_rx_training_curve.png")
        print(f"Generated {ASSETS_DIR / 'rf_neural_rx_training_curve.png'}")

    bench_png = NEURAL_REPO / "outputs/benchmark/benchmark_comparison.png"
    if bench_png.exists():
        (ASSETS_DIR / "rf_neural_rx_benchmark.png").write_bytes(bench_png.read_bytes())
        print(f"Copied {ASSETS_DIR / 'rf_neural_rx_benchmark.png'}")


if __name__ == "__main__":
    main()
