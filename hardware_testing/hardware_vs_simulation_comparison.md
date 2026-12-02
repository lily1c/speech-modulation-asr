# Hardware Bench Observations vs. Software Simulation (Links 1 & 2)

This comparison contrasts the **measured Emona ETT-101/C + Tektronix oscilloscope behavior** for **Link 1 (`hw_am_normal`)** and **Link 2 (`hw_am_overmod`)** against the pre-flight software simulations in [`../simulation/analysis_outputs/final_comparison_table.csv`](../simulation/analysis_outputs/final_comparison_table.csv).

> **Note on ASR/Acoustic Metrics:** Physical bench captures for Links 1 & 2 are currently `30 s` (`0:00–0:30`) video/audio takes awaiting audio extraction and `faster-whisper` evaluation, so hardware WER/CER/STOI/F0 numbers are **pending** and are not inferred here.

---

## Side-by-Side Comparison

| Dimension | Software Simulation (`sim_am_normal`, `sim_am_overmod`) | Physical Emona Hardware (`hw_am_normal`, `hw_am_overmod`) | Key Divergence / Insight |
|---|---|---|---|
| **Normal AM Depth ($m$)** | Fixed `m = 0.70` across 65 utterances | Measured `m = 0.47` (`P = 7.20 Vpp`, `Q = 2.60 Vpp`; cal. check `m = 0.64`) | Real speech has high crest factor (peaks vs. average syllables), so avoiding pinch-off on loud peaks naturally keeps average speech $m \approx 0.47$ (`η ≈ 9.95%` efficiency). |
| **Normal AM Recovery** | Idealized `\|1 + 0.7·x\| − mean` + `22 dB` AWGN + `4.2 kHz` LPF (`7.13%` WER, `STOI 0.9714`) | Smooth, unclipped `1.000 Vpp` baseband on Ch. 1 (`DIODE & RC LPF OUT`) | Confirms clean envelope recovery on hardware when $Q > 0$, matching the linear regime assumed in `sim_am_normal`. |
| **Overmodulated AM ($m > 1$)** | Fixed `m = 1.35` + `20 dB` AWGN (`7.01%` WER, `STOI 0.9626`) | `VDC = 0 V`, `Q = 0.00 V`, `P = 1.52 Vpp` bursts separated by flat `0 V` gaps; Ch. 1 `1.50 Vpp` with flat-bottom diode clipping | **Major physical insight:** In simulation, per-clip peak normalization (`y / max|y|`) + `m = 1.35` only clipped occasional peaks (leaving WER virtually unchanged at `7.01%`). On the Emona hardware with `VDC = 0 V`, the carrier pinches completely shut between syllables and the diode forward drop + half-wave rectification visibly flattens negative speech excursions—predicting stronger real-world consonant/vowel distortion than the normalized software model showed. |
| **Amplitude Scaling** | Post-simulation normalization rescales every clip to `0.85` peak | Raw `Vpp` reflects real carrier vs. sideband gain (`7.20 Vpp` normal vs. `1.52 Vpp` zero-DC bursts) | Hardware preserves the true RF voltage drop when carrier DC is removed, which normalized software WAVs mask. |

## Next Steps to Complete Quantitative Hardware vs. Simulation Comparison
1. Upload the 3 hardware photos (`board wiring`, `Link 1 scope`, `Link 2 scope`) so we archive them in `hardware_evidence/hw_am_normal/` and `hardware_evidence/hw_am_overmod/`.
2. Complete Links 3–6 on the trainer and log their scope numbers in `hardware_measurements_table.csv`.
3. Once you extract/export the recorded audio WAVs (or run the full corpus captures), run `4_evaluate_local_whisper.py` and `6_analyze_metrics_and_plots.py` to fill in the hardware WER, STOI, and F0 RMSE columns alongside the simulated table.
