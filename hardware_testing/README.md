# Practical Hardware Testing (`Emona ETT-101/C + Tektronix 2 Series MSO`)

This folder holds the structured lab logs, oscilloscope calculations, tabular measurement records, and hardware-vs-simulation comparisons across all **6 planned Emona ETT-101/C links**:

## Contents
- [`am_links_1_2_lab_log.md`](am_links_1_2_lab_log.md) — Complete wiring, knob/switch settings, Tektronix oscilloscope readings, step-by-step calculations, and summary tables for **Link 1 (`hw_am_normal`)** and **Link 2 (`hw_am_overmod`)**.
- [`hardware_measurements_table.csv`](hardware_measurements_table.csv) — Machine-readable measurement table spanning **Links 1–6** (bench scope captures for Links 1–2, full RF-to-ASR CSV capture for Link 3, FM ZCD diagnostics for Link 4, and 2,083.3 bps PRBS captures for Links 5–6).
- [`hardware_vs_simulation_comparison.md`](hardware_vs_simulation_comparison.md) — Side-by-side comparison of physical hardware observations across **Links 1–6** against the pre-flight software simulations in `../simulation/`.

## Related Folders & Outputs
- [`../results/hw_dsbsc_locked/wer_results.json`](../results/hw_dsbsc_locked/wer_results.json) — Verified `faster-whisper-small.en` evaluation on the 5 recovered Link 3 utterances (`1.79%` WER, `0.32%` CER).
- [`../hardware_evidence/`](../hardware_evidence/) — Folder structure reserved for optional board-wiring photos and oscilloscope screenshots.
- [`../experiments/bench_run_log.csv`](../experiments/bench_run_log.csv) — Master bench run log CSV.
