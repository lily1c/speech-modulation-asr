# Hardware Bench Observations vs. Software Simulation (Links 1–6)

This comparison contrasts the **measured Emona ETT-101/C + Tektronix 2 Series MSO hardware captures** across all 6 links against the pre-flight software simulations in [`../simulation/analysis_outputs/final_comparison_table.csv`](../simulation/analysis_outputs/final_comparison_table.csv).

---

## Side-by-Side Summary (Links 1–6)

| Link | Software Simulation (`65` clips) | Physical Emona Hardware (`ETT-101/C + MSO24`) | Key Divergence / Engineering Insight |
|---|---|---|---|
| **Link 1: Normal AM** (`Exp 4 & 6`) | Fixed `m = 0.70`, `7.13%` WER, `STOI = 0.9714` (`sim_am_normal`) | Measured `m = 0.47` (`P = 7.20 Vpp`, `Q = 2.60 Vpp`, `η = 9.95%`; cal `m = 0.64`), clean `1.000 Vpp` envelope (`hw_am_normal`) | Real speech high crest factor forces lower average depth (`m ≈ 0.47`) to avoid peak pinch-off while confirming clean envelope recovery. |
| **Link 2: Overmod AM** (`Exp 4 & 6`) | Fixed `m = 1.35`, `7.01%` WER, `STOI = 0.9626` (`sim_am_overmod`) | `VDC = 0 V`, `Q = 0.00 V`, `P = 1.52 Vpp` bursts with `0 V` carrier gaps; `1.500 Vpp` diode bottom-clipped output (`hw_am_overmod`) | Per-clip peak normalization masked overmodulation in software; physical hardware exposes carrier shutoff and diode forward-drop clipping. |
| **Link 3: Coherent DSB-SC** (`Exp 5 & 7`) | `Δφ = 60°` offset, `7.69%` WER, `STOI = 0.9552`, `F0 RMSE = 1.63 Hz` (`sim_dsbsc_phase60`) | Phase-locked (`Δφ = 0°`) `39.76 s` CSV (`25 kS/s`, `7.960 Vpp`), `5` clips recovered: **`1.79%` WER** (`4/5` clips `0.00%`), `0.32%` CER, **`STOI = 0.8492`**, `F0 RMSE = 39.75 Hz`, `E_corr = 0.9115` (`hw_dsbsc_locked`) | End-to-end physical RF-to-ASR recovery succeeded cleanly over Tektronix CSV capture; analog passband group delay shifted phase (`-2.15 dB` RMS diff) without hurting Whisper comprehension. |
| **Link 4: Narrowband FM** (`Exp 10`) | Ideal VCO+LPF `6.22%` WER, `STOI = 0.9864`, `F0 RMSE = 1.12 Hz` (`sim_fm_nbfm`) | Two CSV diagnostics (`38.96 s`, `40.00 s`): `0.019 Vrms` noise floor and `2.59 kHz` Twin Pulse ZCD square wave (`3.960 Vpp`); speech unrecovered on bench | Exposed sensitivity of physical ETT-101 VCO frequency deviation (`RANGE LO/HI`), comparator threshold bias, and LPF placement vs. ideal mathematical discriminator. |
| **Link 5: Binary FSK** (`Exp 16`) | PCM-over-BFSK speech `31.90%` WER, `STOI = 0.6482` (`sim_fsk_bfsk`) | `10.00 s` MSO24 CSV (`25 kS/s`) of `2,083.3 bps` 31-bit PRBS: `5.20 Vpp` (`p0.5–99.5`), `1.335 Vrms`, `1 s` period correlation **`0.9787`**, **`0.34%`** repeat mismatch (`7/2077` bits) | Confirms clean rail-to-rail digital demodulation above the hardware SNR threshold using Emona's LPF/Rectifier/Comparator chain. |
| **Link 6: PSK Cliff** (`Exp 17`) | QPSK `1.5%` BER cliff `35.29%` WER, `STOI = 0.6935` (`sim_qpsk_cliff`) | `10.00 s` MSO24 CSV (`25 kS/s`) of `2,083.3 bps` 31-bit PRBS under channel stress: `7.40 Vpp` (`24` `±inf` saturation spikes), `1.625 Vrms`, `1 s` period correlation **`0.8438`**, **`7.37%`** repeat mismatch (`153/2077` bits) | Demonstrates **>20× higher bit error rate** (`7.37%` vs. `0.34%` in Link 5) and eye degradation when coherent phase detection faces hardware channel noise. |

---

## Reproducibility Notes
- **Evaluated Audio & Transcripts:** `hw_dsbsc_locked` (`5` LibriSpeech `test-clean` clips sliced via `-0.6012` sync chirp) is archived in [`../results/hw_dsbsc_locked/wer_results.json`](../results/hw_dsbsc_locked/wer_results.json).
- **Links 1 & 2 Detailed Lab Log:** See [`am_links_1_2_lab_log.md`](am_links_1_2_lab_log.md) for wiring, scope formulas, and calibration measurements.
- **Links 4, 5, and 6 Failed/Digital CSV Diagnostics:** Recorded transparently in [`hardware_measurements_table.csv`](hardware_measurements_table.csv) and plotted in `../simulation/analysis_outputs/fig4_hardware_scope_traces.png`.
