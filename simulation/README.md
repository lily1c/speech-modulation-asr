# Pre-Flight DSP Modulation Simulation

This directory contains a software-only mathematical simulation of the **Emona Telecoms-Trainer 101** modulation links (`simulate_emona_links.py`) used to verify the end-to-end ASR, acoustic, and prosodic analysis pipeline prior to physical hardware data collection.

> **Important Note:** All audio, CSV metrics, and figures inside `simulation/analysis_outputs/` are **synthetic software simulations**, strictly separated from real physical Emona ETT-101/C hardware measurements.

## Simulated Pre-Flight Summary (`faster-whisper-small.en`, 65 utterances)
- **Clean Digital Baseline:** `7.13% WER` | `3.77% CER`
- **FM (NBFM, Δf = 3.5 kHz):** `6.22% WER` | `STOI: 0.9864` | `F0 RMSE: 1.12 Hz`
- **AM Normal (m = 0.70):** `7.13% WER` | `STOI: 0.9714` | `F0 RMSE: 1.51 Hz`
- **AM Overmodulated (m = 1.35):** `7.01% WER` | `STOI: 0.9626` | `F0 RMSE: 1.58 Hz`
- **DSB-SC (Phase Offset Δφ = 60°):** `7.69% WER` | `STOI: 0.9552` | `F0 RMSE: 1.63 Hz`
- **QPSK Cliff Threshold (BER = 1.5%):** `35.29% WER` | `STOI: 0.6935` | `F0 RMSE: 6.20 Hz`
