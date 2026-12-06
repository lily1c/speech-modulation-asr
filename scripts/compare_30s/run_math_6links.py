#!/usr/bin/env python3
"""Theoretical / mathematical 6-link RF modulation and demodulation on the 30s hardware stimulus."""

from __future__ import annotations

import json
import math
from pathlib import Path
import time
import numpy as np
import soundfile as sf
from scipy.signal import butter, filtfilt, hilbert, resample_poly
from scipy.special import erfc

from prepare_30s_stimulus import AUDIO_SR, DIGITAL_SR, RF_SR, ulaw_dequantize_8bit, ulaw_quantize_8bit

REPO_ROOT = Path(__file__).resolve().parents[2]
STIMULUS_NORM = REPO_ROOT / "recordings/comparison_30s/stimulus/master_0_30s_24k_norm.wav"
OUT_ROOT = REPO_ROOT / "recordings/comparison_30s/mathematical"
RESULTS_JSON = REPO_ROOT / "results/comparison_30s/mathematical_calculations.json"

OSR_RF = RF_SR // AUDIO_SR  # 20
OSR_DIG = AUDIO_SR // DIGITAL_SR  # 4
SPS_DIG = RF_SR // DIGITAL_SR // 8  # 10 samples/bit at 48 kbps (480 kHz)


def lowpass_24k(x: np.ndarray, cutoff_hz: float, order: int = 5) -> np.ndarray:
    b, a = butter(order, cutoff_hz / (0.5 * AUDIO_SR), btype="low")
    return filtfilt(b, a, x).astype(np.float32)


def bandpass_480k(x: np.ndarray, low_hz: float, high_hz: float, order: int = 4) -> np.ndarray:
    b, a = butter(order, [low_hz / (0.5 * RF_SR), high_hz / (0.5 * RF_SR)], btype="band")
    return filtfilt(b, a, x).astype(np.float64)


def norm_for_wav(x: np.ndarray, target_peak: float = 0.90) -> tuple[np.ndarray, float]:
    peak = float(np.max(np.abs(x)))
    if peak < 1e-8:
        return np.zeros_like(x, dtype=np.float32), 1.0
    scale = target_peak / peak
    return (x * scale).astype(np.float32), float(scale)


def main() -> None:
    t0_all = time.perf_counter()
    mod_dir = OUT_ROOT / "modulated"
    demod_dir = OUT_ROOT / "demodulated"
    mod_dir.mkdir(parents=True, exist_ok=True)
    demod_dir.mkdir(parents=True, exist_ok=True)
    RESULTS_JSON.parent.mkdir(parents=True, exist_ok=True)

    x_24k, sr = sf.read(STIMULUS_NORM, dtype="float32")
    if sr != AUDIO_SR:
        raise ValueError(f"Expected {AUDIO_SR} Hz, got {sr}")
    n_24k = len(x_24k)
    x_rf = np.clip(resample_poly(x_24k, OSR_RF, 1), -1.0, 1.0).astype(np.float64)
    n_rf = len(x_rf)
    t_rf = np.arange(n_rf, dtype=np.float64) / RF_SR

    rng = np.random.default_rng(42)
    records = []

    # --- Link 1: Normal AM (fc = 100 kHz, VDC = 1.0, m = 0.70, noise = 0.02) ---
    t_start = time.perf_counter()
    fc_am = 100_000.0
    m1 = 0.70
    vdc1 = 1.0
    noise1_std = 0.02
    env_tx1 = vdc1 + m1 * x_rf
    tx1 = env_tx1 * np.cos(2.0 * np.pi * fc_am * t_rf)
    rx1 = tx1 + rng.normal(0.0, noise1_std, size=n_rf)
    # Envelope detection via analytic signal |z(t)| - DC
    ana1 = hilbert(rx1)
    env_rx1 = np.abs(ana1)
    demod1_rf = env_rx1 - np.mean(env_rx1)
    demod1_24k = lowpass_24k(resample_poly(demod1_rf, 1, OSR_RF)[:n_24k], 4500.0)
    mod1_wav, mod1_scale = norm_for_wav(rx1)
    demod1_wav, demod1_scale = norm_for_wav(demod1_24k)
    sf.write(mod_dir / "link1_am_normal_mod.wav", mod1_wav, RF_SR, subtype="PCM_16")
    sf.write(demod_dir / "link1_am_normal_demod.wav", demod1_wav, AUDIO_SR, subtype="PCM_16")
    p_norm1 = float(np.max(env_tx1))
    q_norm1 = float(np.min(env_tx1))
    m_meas1 = (p_norm1 - q_norm1) / (p_norm1 + q_norm1)
    eta1 = (m1 ** 2) / (2.0 + m1 ** 2)
    records.append({
        "link": "link1_am_normal",
        "equation_mod": "s(t) = (1.0 + 0.70 * x(t)) * cos(2*pi*100e3*t) + n(t)",
        "equation_demod": "y(t) = LPF_4.5k(|Hilbert(s(t))| - mean)",
        "fc_hz": fc_am,
        "rf_sr": RF_SR,
        "audio_sr": AUDIO_SR,
        "params": {"vdc": vdc1, "m_target": m1, "noise_std": noise1_std},
        "theory": {
            "modulation_index_m": round(m_meas1, 4),
            "envelope_P_norm": round(p_norm1, 4),
            "envelope_Q_norm": round(q_norm1, 4),
            "carrier_efficiency_pct": round(eta1 * 100.0, 2),
            "carson_bandwidth_hz": 9000.0,
        },
        "wav_scales": {"mod_scale": round(mod1_scale, 6), "demod_scale": round(demod1_scale, 6)},
        "elapsed_s": round(time.perf_counter() - t_start, 3),
    })

    # --- Link 2: Overmodulated AM (fc = 100 kHz, VDC = 0.0, m = 1.35, noise = 0.02) ---
    # Matches Emona Lab 6 VDC=0 V & gnuradio/link2_am_overmod.grc pinch-off
    t_start = time.perf_counter()
    m2 = 1.35
    vdc2 = 0.0
    noise2_std = 0.02
    env_tx2 = vdc2 + m2 * x_rf
    tx2 = env_tx2 * np.cos(2.0 * np.pi * fc_am * t_rf)
    rx2 = tx2 + rng.normal(0.0, noise2_std, size=n_rf)
    ana2 = hilbert(rx2)
    env_rx2 = np.abs(ana2)
    demod2_rf = env_rx2 - np.mean(env_rx2)
    demod2_24k = lowpass_24k(resample_poly(demod2_rf, 1, OSR_RF)[:n_24k], 4500.0)
    mod2_wav, mod2_scale = norm_for_wav(rx2)
    demod2_wav, demod2_scale = norm_for_wav(demod2_24k)
    sf.write(mod_dir / "link2_am_overmod_mod.wav", mod2_wav, RF_SR, subtype="PCM_16")
    sf.write(demod_dir / "link2_am_overmod_demod.wav", demod2_wav, AUDIO_SR, subtype="PCM_16")
    records.append({
        "link": "link2_am_overmod",
        "equation_mod": "s(t) = (0.0 + 1.35 * x(t)) * cos(2*pi*100e3*t) + n(t)  [VDC=0 pinch-off]",
        "equation_demod": "y(t) = LPF_4.5k(|Hilbert(s(t))| - mean)  [envelope rectifies |m(t)|]",
        "fc_hz": fc_am,
        "rf_sr": RF_SR,
        "audio_sr": AUDIO_SR,
        "params": {"vdc": vdc2, "m_target": m2, "noise_std": noise2_std},
        "theory": {
            "modulation_index_m": "inf (VDC=0 V; >1.1 pinch-off)",
            "envelope_P_norm": round(float(np.max(np.abs(env_tx2))), 4),
            "envelope_Q_norm": 0.0,
            "carrier_efficiency_pct": "N/A (VDC=0 suppressed carrier into diode detector)",
            "bandwidth_hz": ">9000 (harmonic fold distortion from |m(t)|)",
        },
        "wav_scales": {"mod_scale": round(mod2_scale, 6), "demod_scale": round(demod2_scale, 6)},
        "elapsed_s": round(time.perf_counter() - t_start, 3),
    })

    # --- Link 3: Coherent DSB-SC (fc = 100 kHz, locked delta_phi = 0 deg, noise = 0.02) ---
    t_start = time.perf_counter()
    phase3_deg = 0.0
    noise3_std = 0.02
    tx3 = x_rf * np.cos(2.0 * np.pi * fc_am * t_rf)
    rx3 = tx3 + rng.normal(0.0, noise3_std, size=n_rf)
    prod3 = rx3 * 2.0 * np.cos(2.0 * np.pi * fc_am * t_rf + math.radians(phase3_deg))
    demod3_24k = lowpass_24k(resample_poly(prod3, 1, OSR_RF)[:n_24k], 4500.0)
    mod3_wav, mod3_scale = norm_for_wav(tx3 if False else rx3)
    demod3_wav, demod3_scale = norm_for_wav(demod3_24k)
    sf.write(mod_dir / "link3_dsbsc_coherent_mod.wav", mod3_wav, RF_SR, subtype="PCM_16")
    sf.write(demod_dir / "link3_dsbsc_coherent_demod.wav", demod3_wav, AUDIO_SR, subtype="PCM_16")
    records.append({
        "link": "link3_dsbsc_coherent",
        "equation_mod": "s(t) = x(t) * cos(2*pi*100e3*t) + n(t)",
        "equation_demod": "y(t) = LPF_4.5k(2 * s(t) * cos(2*pi*100e3*t + 0 deg))",
        "fc_hz": fc_am,
        "rf_sr": RF_SR,
        "audio_sr": AUDIO_SR,
        "params": {"phase_deg": phase3_deg, "noise_std": noise3_std},
        "theory": {
            "sideband_efficiency_pct": 100.0,
            "phase_gain_cos_delta_phi": round(math.cos(math.radians(phase3_deg)), 4),
            "ref_60deg_gain": 0.5,
            "ref_60deg_loss_db": -6.02,
            "bandwidth_hz": 9000.0,
        },
        "wav_scales": {"mod_scale": round(mod3_scale, 6), "demod_scale": round(demod3_scale, 6)},
        "elapsed_s": round(time.perf_counter() - t_start, 3),
    })

    # --- Link 4: Narrowband FM (fc_vco = 25 kHz, fm_dev = 5000 Hz/V, noise = 0.01) ---
    t_start = time.perf_counter()
    fc_fm = 25_000.0
    fm_dev = 5_000.0
    noise4_std = 0.01
    inst_phase4 = 2.0 * np.pi * np.cumsum(fc_fm + fm_dev * x_rf) / RF_SR
    tx4 = np.cos(inst_phase4)
    rx4 = tx4 + rng.normal(0.0, noise4_std, size=n_rf)
    # Analytic quadrature discriminator after RF bandpass (10..40 kHz)
    rx4_bp = bandpass_480k(rx4, 10_000.0, 40_000.0, order=4)
    z4 = hilbert(rx4_bp) * np.exp(-1j * 2.0 * np.pi * fc_fm * t_rf)
    dphi4 = np.angle(z4[1:] * np.conj(z4[:-1]))
    demod4_rf = np.concatenate([[0.0], dphi4]) * RF_SR / (2.0 * np.pi * fm_dev)
    demod4_24k = lowpass_24k(resample_poly(demod4_rf, 1, OSR_RF)[:n_24k], 4500.0)
    mod4_wav, mod4_scale = norm_for_wav(rx4)
    demod4_wav, demod4_scale = norm_for_wav(demod4_24k)
    sf.write(mod_dir / "link4_fm_vco_zcd_mod.wav", mod4_wav, RF_SR, subtype="PCM_16")
    sf.write(demod_dir / "link4_fm_vco_zcd_demod.wav", demod4_wav, AUDIO_SR, subtype="PCM_16")
    fm_msg_bw = 4500.0
    beta4 = fm_dev / fm_msg_bw
    carson4 = 2.0 * (fm_dev + fm_msg_bw)
    records.append({
        "link": "link4_fm_vco_zcd",
        "equation_mod": "s(t) = cos(2*pi*int(25e3 + 5000*x(tau))dt) + n(t)",
        "equation_demod": "y(t) = LPF_4.5k((f_s/(2*pi*df)) * angle(z[n]*conj(z[n-1])))",
        "fc_hz": fc_fm,
        "rf_sr": RF_SR,
        "audio_sr": AUDIO_SR,
        "params": {"fm_dev_hz": fm_dev, "noise_std": noise4_std},
        "theory": {
            "modulation_index_beta": round(beta4, 4),
            "carson_bandwidth_hz": round(carson4, 1),
            "constant_envelope_peak": 1.0,
        },
        "wav_scales": {"mod_scale": round(mod4_scale, 6), "demod_scale": round(demod4_scale, 6)},
        "elapsed_s": round(time.perf_counter() - t_start, 3),
    })

    # Shared digital bitstream for Link 5 & Link 6: 24k -> 6k 8-bit mu-law (48 kbps, 10 samples/bit @ 480 kHz)
    x_6k = np.clip(resample_poly(x_24k, 1, OSR_DIG), -1.0, 1.0).astype(np.float32)
    _, tx_bits = ulaw_quantize_8bit(x_6k)
    n_bits = len(tx_bits)
    bit_rate = DIGITAL_SR * 8  # 48,000 bps

    # --- Link 5: Binary FSK Speech (f0 = 48 kHz, f1 = 96 kHz, 48 kbps, noise = 0.25) ---
    t_start = time.perf_counter()
    f0_fsk = 48_000.0
    f1_fsk = 96_000.0
    noise5_std = 0.25
    t_sym = np.arange(SPS_DIG, dtype=np.float64) / RF_SR
    tone0_c = np.cos(2.0 * np.pi * f0_fsk * t_sym)
    tone0_s = np.sin(2.0 * np.pi * f0_fsk * t_sym)
    tone1_c = np.cos(2.0 * np.pi * f1_fsk * t_sym)
    tone1_s = np.sin(2.0 * np.pi * f1_fsk * t_sym)
    tx5_blocks = np.where(tx_bits[:, None] == 1, tone1_c[None, :], tone0_c[None, :])
    tx5 = tx5_blocks.reshape(-1)
    rx5 = tx5 + rng.normal(0.0, noise5_std, size=len(tx5))
    rx5_blocks = rx5.reshape(n_bits, SPS_DIG)
    e0 = (rx5_blocks @ tone0_c) ** 2 + (rx5_blocks @ tone0_s) ** 2
    e1 = (rx5_blocks @ tone1_c) ** 2 + (rx5_blocks @ tone1_s) ** 2
    rx5_bits = (e1 > e0).astype(np.uint8)
    ber5 = float(np.mean(rx5_bits != tx_bits))
    y5_6k = ulaw_dequantize_8bit(rx5_bits)
    demod5_24k = lowpass_24k(resample_poly(y5_6k, OSR_DIG, 1)[:n_24k], 3000.0)
    mod5_wav, mod5_scale = norm_for_wav(rx5)
    demod5_wav, demod5_scale = norm_for_wav(demod5_24k)
    sf.write(mod_dir / "link5_fsk_bfsk_mod.wav", mod5_wav, RF_SR, subtype="PCM_16")
    sf.write(demod_dir / "link5_fsk_bfsk_demod.wav", demod5_wav, AUDIO_SR, subtype="PCM_16")
    eb_n0_5 = (0.5 * SPS_DIG) / (noise5_std ** 2)  # E_b / (N_0/2) -> E_b/N_0 = (E_sym)/(2*sigma^2) = (0.5*10)/(2*sigma^2)
    eb_n0_5_true = (0.5 * SPS_DIG) / (2.0 * noise5_std ** 2)
    ber5_theory = 0.5 * math.exp(-0.5 * eb_n0_5_true)
    records.append({
        "link": "link5_fsk_bfsk",
        "equation_mod": "s(t) = cos(2*pi*(48k + 48k*b_k)*t) + n(t), b_k in {0,1}, R_b = 48 kbps",
        "equation_demod": "E_1 > E_0 quadrature matched filter -> 8-bit mu-law decode -> LPF_3.0k",
        "f0_hz": f0_fsk,
        "f1_hz": f1_fsk,
        "rf_sr": RF_SR,
        "audio_sr": AUDIO_SR,
        "params": {"bit_rate_bps": bit_rate, "sps": SPS_DIG, "noise_std": noise5_std},
        "theory": {
            "modulation_index_mf": round((f1_fsk - f0_fsk) / bit_rate, 4),
            "eb_n0_db": round(10.0 * math.log10(eb_n0_5_true), 2),
            "theoretical_noncoherent_ber": round(ber5_theory, 6),
            "observed_ber": round(ber5, 6),
            "bit_errors": int(np.sum(rx5_bits != tx_bits)),
            "total_bits": n_bits,
        },
        "wav_scales": {"mod_scale": round(mod5_scale, 6), "demod_scale": round(demod5_scale, 6)},
        "elapsed_s": round(time.perf_counter() - t_start, 3),
    })

    # --- Link 6: Coherent BPSK Cliff Speech (fc = 96 kHz, 48 kbps, phase = 45 deg, noise = 0.65) ---
    t_start = time.perf_counter()
    fc_psk = 96_000.0
    phase6_deg = 45.0
    noise6_std = 0.65
    polar_bits = np.where(tx_bits == 1, 1.0, -1.0)
    carrier_sym = np.cos(2.0 * np.pi * fc_psk * t_sym)
    tx6 = (polar_bits[:, None] * carrier_sym[None, :]).reshape(-1)
    rx6 = tx6 + rng.normal(0.0, noise6_std, size=len(tx6))
    lo_sym = 2.0 * np.cos(2.0 * np.pi * fc_psk * t_sym + math.radians(phase6_deg))
    rx6_blocks = rx6.reshape(n_bits, SPS_DIG)
    metric6 = np.sum(rx6_blocks * lo_sym[None, :], axis=1)
    rx6_bits = (metric6 > 0.0).astype(np.uint8)
    ber6 = float(np.mean(rx6_bits != tx_bits))
    y6_6k = ulaw_dequantize_8bit(rx6_bits)
    demod6_24k = lowpass_24k(resample_poly(y6_6k, OSR_DIG, 1)[:n_24k], 3000.0)
    mod6_wav, mod6_scale = norm_for_wav(rx6)
    demod6_wav, demod6_scale = norm_for_wav(demod6_24k)
    sf.write(mod_dir / "link6_psk_bpsk_cliff_mod.wav", mod6_wav, RF_SR, subtype="PCM_16")
    sf.write(demod_dir / "link6_psk_bpsk_cliff_demod.wav", demod6_wav, AUDIO_SR, subtype="PCM_16")
    eb_n0_6_true = (0.5 * SPS_DIG) / (2.0 * noise6_std ** 2)
    eff_eb_n0_6 = eb_n0_6_true * (math.cos(math.radians(phase6_deg)) ** 2)
    ber6_theory = 0.5 * float(erfc(math.sqrt(eff_eb_n0_6)))
    records.append({
        "link": "link6_psk_bpsk_cliff",
        "equation_mod": "s(t) = a_k * cos(2*pi*96e3*t) + n(t), a_k in {-1,+1}, R_b = 48 kbps",
        "equation_demod": "sum(s(t)*2*cos(2*pi*96e3*t + 45 deg)) > 0 -> 8-bit mu-law decode -> LPF_3.0k",
        "fc_hz": fc_psk,
        "rf_sr": RF_SR,
        "audio_sr": AUDIO_SR,
        "params": {"bit_rate_bps": bit_rate, "sps": SPS_DIG, "phase_deg": phase6_deg, "noise_std": noise6_std},
        "theory": {
            "eb_n0_db": round(10.0 * math.log10(eb_n0_6_true), 2),
            "phase_penalty_cos2_db": round(10.0 * math.log10(math.cos(math.radians(phase6_deg)) ** 2), 2),
            "theoretical_ber": round(ber6_theory, 6),
            "observed_ber": round(ber6, 6),
            "bit_errors": int(np.sum(rx6_bits != tx_bits)),
            "total_bits": n_bits,
        },
        "wav_scales": {"mod_scale": round(mod6_scale, 6), "demod_scale": round(demod6_scale, 6)},
        "elapsed_s": round(time.perf_counter() - t_start, 3),
    })

    out_payload = {
        "pipeline": "mathematical_theoretical",
        "stimulus": str(STIMULUS_NORM.relative_to(REPO_ROOT)),
        "duration_sec": round(n_24k / AUDIO_SR, 3),
        "total_elapsed_s": round(time.perf_counter() - t0_all, 3),
        "links": records,
    }
    RESULTS_JSON.write_text(json.dumps(out_payload, indent=2) + "\n", encoding="utf-8")
    print(f"Completed mathematical 6-link pipeline in {out_payload['total_elapsed_s']:.2f}s:")
    for r in records:
        extra = f" | BER={r['theory']['observed_ber']*100:.3f}%" if "observed_ber" in r["theory"] else ""
        print(f"  - {r['link']}: {r['elapsed_s']:.2f}s{extra}")


if __name__ == "__main__":
    main()
