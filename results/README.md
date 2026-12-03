# Results

This folder stores the verified `faster-whisper-small.en` transcript/WER/CER result files:
- [`clean_digital/wer_results.json`](clean_digital/wer_results.json) — 65-utterance clean CC BY 4.0 reference baseline (`7.13%` WER, `3.77%` CER).
- `sim_*/wer_results.json` — All 6 pre-flight DSP simulation conditions (`sim_am_normal`, `sim_am_overmod`, `sim_dsbsc_phase60`, `sim_fm_nbfm`, `sim_fsk_bfsk`, `sim_qpsk_cliff`, 65 clips each).
- [`hw_dsbsc_locked/wer_results.json`](hw_dsbsc_locked/wer_results.json) — Physical Emona ETT-101/C Link 3 DSB-SC (`Δφ = 0°`) hardware capture recovered from Tektronix MSO24 CSV across 5 LibriSpeech utterances (`1.79%` WER, `0.32%` CER).

For failed or diagnostic-only hardware captures (e.g., Link 4 FM ZCD pulse diagnostics, Link 5 FSK PRBS, and Link 6 BPSK noise cliff), raw telemetry and failure notes are recorded transparently in [`../hardware_testing/`](../hardware_testing/).
