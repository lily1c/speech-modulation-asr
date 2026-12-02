# Pre-Flight DSP Modulation Simulation

This directory contains a software-only mathematical simulation (`simulate_emona_links.py`) used to verify the end-to-end ASR, acoustic, and prosodic analysis pipeline across the 65-clip corpus prior to physical Emona ETT-101/C hardware data collection.

> **Important Note:** All audio in `simulation/outputs/`, transcript JSONs in `results/`, and CSV/figures in `simulation/analysis_outputs/` are **synthetic software simulations**, strictly separated from physical Emona ETT-101/C hardware measurements.

## What `simulate_emona_links.py` actually models (and limitations)

Each input clip is read at 24 kHz mono, peak-normalized before simulation, processed by one of five baseband approximations, and peak-normalized to `0.85` after simulation:

| Condition | Implementation in `simulate_emona_links.py` | Interpretation caveats |
|---|---|---|
| `sim_am_normal` | Envelope recovery `\|1 + 0.7·x\| − mean`, AWGN (`snr_db=22.0`), 4.2 kHz LPF | Idealized baseband envelope-detector approximation (no RF carrier). |
| `sim_am_overmod` | Envelope recovery `\|1 + 1.35·x\| − mean`, AWGN (`snr_db=20.0`), 4.2 kHz LPF | Overmodulated envelope distortion approximation (`m = 1.35`). |
| `sim_dsbsc_phase60` | Scales speech by `cos(60°)`, adds AWGN (`snr_db=18.0`), 4.2 kHz LPF | Post-simulation peak normalization rescales output amplitude to `0.85`, so absolute phase attenuation is partially masked by SNR scaling. |
| `sim_fm_nbfm` | Phase integration + differentiation (`Δf = 3.5 kHz`), AWGN (`snr_db=28.0`), 4.5 kHz LPF | Noise is added *after* idealized FM recovery rather than modeling a noisy RF FM carrier/limiter/ZCD; higher assumed SNR (`28 dB`) than AM/DSB-SC. |
| `sim_qpsk_cliff` | 8-bit uniform PCM quantization, random bit flips (`ber=0.015`), 4.0 kHz LPF | Bit-error simulation only; it does **not** generate or demodulate QPSK symbols or sweep a channel SNR curve. |

There is currently **no SSB, ASK, or FSK** implementation in `simulate_emona_links.py`. Because each condition uses different assumed noise levels and per-clip peak normalization, treat these outputs as pipeline verification rather than a controlled physical comparison between modulation schemes.

## Reproduce the simulation, ASR, and analysis outputs

```bash
# 1. Generate 325 simulated WAVs in simulation/outputs/
python3 simulation/simulate_emona_links.py

# 2. (Optional) Re-run faster-whisper-small.en (CPU, int8) for clean + each condition
python3 scripts/4_evaluate_local_whisper.py \
  --manifest data/master/master_manifest.json --mode clean \
  --condition clean_digital --output-dir results/clean_digital

for cond in sim_am_normal sim_am_overmod sim_dsbsc_phase60 sim_fm_nbfm sim_qpsk_cliff; do
  python3 scripts/4_evaluate_local_whisper.py \
    --manifest data/master/master_manifest.json --mode capture \
    --capture-dir "simulation/outputs/${cond}" \
    --condition "${cond}" --output-dir "results/${cond}"
done

# 3. Compute metrics & regenerate simulation/analysis_outputs/
python3 scripts/weeks4_5/6_analyze_metrics_and_plots.py \
  --rec-base simulation/outputs \
  --results-dir results \
  --out-dir simulation/analysis_outputs
```

## Simulated Pre-Flight Summary (`faster-whisper-small.en`, 65 utterances)
- **Clean Digital Baseline:** `7.13% WER` | `3.77% CER`
- **FM (NBFM approximation, `Δf = 3.5 kHz`, `snr_db=28.0`):** `6.22% WER` | `STOI: 0.9864` | `F0 RMSE: 1.12 Hz`
- **AM Normal (`m = 0.70`, `snr_db=22.0`):** `7.13% WER` | `STOI: 0.9714` | `F0 RMSE: 1.51 Hz`
- **AM Overmodulated (`m = 1.35`, `snr_db=20.0`):** `7.01% WER` | `STOI: 0.9626` | `F0 RMSE: 1.58 Hz`
- **DSB-SC (`Δφ = 60°`, `snr_db=18.0`):** `7.69% WER` | `STOI: 0.9552` | `F0 RMSE: 1.63 Hz`
- **Bit-Error Simulation (`sim_qpsk_cliff`, `BER = 1.5%`):** `35.29% WER` | `STOI: 0.6935` | `F0 RMSE: 6.20 Hz`
