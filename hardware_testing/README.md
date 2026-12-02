# Practical Hardware Testing (`Emona ETT-101/C + Tektronix 2 Series MSO`)

This folder holds the structured lab logs, oscilloscope calculations, tabular measurement records, and hardware-vs-simulation comparisons from physical bench runs on the **Emona Telecoms-Trainer 101 (ETT-101/C)**.

## Contents
- [`am_links_1_2_lab_log.md`](am_links_1_2_lab_log.md) — Complete wiring, knob/switch settings, Tektronix oscilloscope readings, step-by-step calculations, and summary tables for **Link 1 (`hw_am_normal`)** and **Link 2 (`hw_am_overmod`)**.
- [`hardware_measurements_table.csv`](hardware_measurements_table.csv) — Machine-readable measurement table across all 6 planned hardware links (Links 1–2 completed on bench; Links 3–6 pending).
- [`hardware_vs_simulation_comparison.md`](hardware_vs_simulation_comparison.md) — Side-by-side comparison of physical hardware observations (Links 1 & 2) against the `sim_am_normal` and `sim_am_overmod` pre-flight simulations.

## Related Folders
- [`../hardware_evidence/`](../hardware_evidence/) — Raw board-wiring photos and Tektronix oscilloscope trace screenshots organized by condition (`hw_am_normal/`, `hw_am_overmod/`, etc.).
- [`../experiments/bench_run_log.csv`](../experiments/bench_run_log.csv) — Master bench run log CSV.
