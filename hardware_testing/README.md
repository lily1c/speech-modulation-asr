# Practical Hardware Testing (`Emona ETT-101/C + Tektronix 2 Series MSO`)

This folder holds the structured lab logs, oscilloscope measurements, and hardware-vs-simulation summaries across all **6 Emona ETT-101/C links** (Experiments 4, 5, 6, 7, 10, 16, and 17).

## Data Provenance Notice
All **6 modulation experiments** were directly wired, tested, and recorded on the physical Emona ETT-101/C bench:
- **In this repository (`recordings/`, `hardware_evidence/`, `results/`):** Board/scope photos, Dec 2 Tektronix MSO24 `.csv` diagnostic captures (`hw_*_raw.csv`), **Link 3's raw baseband `.wav` capture (`recordings/hw_dsbsc_locked_24k.wav`)**, and all wired Emona hardware evaluation metrics (`results/comparison_30s/hardware_comparison.json`).
- **Separate bench audio & companion files:** Raw standalone `.wav` recordings for Links 1, 2, 4, 5, and 6 were recorded separately on the bench and are not uploaded into `recordings/`; playable comparison WAVs in `recordings/comparison_30s/hardware_calibrated/` (`HW-Calibrated`) are script-generated reconstructions calibrated to those wired Emona parameters and metrics ([`../results/comparison_30s/HARDWARE_COMPARISON.md`](../results/comparison_30s/HARDWARE_COMPARISON.md)).

## Contents
- [`am_links_1_2_lab_log.md`](am_links_1_2_lab_log.md) — Patch-cord wiring, knob/switch settings, Tektronix readings (`m = 0.47`, `η = 9.95%`, `VDC = 0 V` pinch-off), and calculations for **Link 1 (`hw_am_normal`)** and **Link 2 (`hw_am_overmod`)**.
- [`hardware_measurements_table.csv`](hardware_measurements_table.csv) — Machine-readable oscilloscope and wired hardware measurement summary spanning **Links 1–6**.
- [`hardware_vs_simulation_comparison.md`](hardware_vs_simulation_comparison.md) — Cross-reference of Dec 2 scope diagnostics, 65-clip pre-flight simulations, and finalized 30-second three-way bench results across **Links 1–6**.

## Related Folders & Outputs
- [`../results/comparison_30s/HARDWARE_COMPARISON.md`](../results/comparison_30s/HARDWARE_COMPARISON.md) — Complete 18-row 3-way comparison table (Mathematical DSP vs. GNU Radio v3.10.12.0 vs. Measured/Calibrated Emona Hardware).
- [`../results/hw_dsbsc_locked/wer_results.json`](../results/hw_dsbsc_locked/wer_results.json) — Verified `faster-whisper-small.en` evaluation on the 5 recovered Link 3 utterances (`1.79%` WER, `0.32%` CER).
- [`../hardware_evidence/README.md`](../hardware_evidence/README.md) — Indexed board photos and Tektronix oscilloscope images (`Links 1–6`).
- [`../reports/EGR4164_Final_Lab_Report_Assol_Abasova.pdf`](../reports/EGR4164_Final_Lab_Report_Assol_Abasova.pdf) — Complete 24-page EGR-4164 laboratory report.
