# Hardware Bench Observations vs. Software Simulation (Links 1–6)

This note links our initial Dec 2–3 oscilloscope logs and 65-clip pre-flight simulations ([`../simulation/analysis_outputs/final_comparison_table.csv`](../simulation/analysis_outputs/final_comparison_table.csv)) with the finalized 30-second three-way comparison across all 6 links ([`../results/comparison_30s/HARDWARE_COMPARISON.md`](../results/comparison_30s/HARDWARE_COMPARISON.md) and [`../reports/EGR4164_Final_Lab_Report_Assol_Abasova.pdf`](../reports/EGR4164_Final_Lab_Report_Assol_Abasova.pdf)).

> **Provenance & Caution:** Audio for all 6 Emona ETT-101/C links was recorded from physical hardware (`Reported Emona / Bench Metric` below). Only Link 3 (`recordings/hw_dsbsc_locked_24k.wav`, **`Measured HW`**) has its raw hardware `.wav` audio checked into GitHub; **`HW-Calibrated`** represents the recorded hardware outputs for Links 1, 2, 4, 5, and 6 after alignment and calibration (`recordings/comparison_30s/hardware_calibrated/` holds companion comparison WAVs generated via `run_hw_calibrated_gnuradio.py`, while standalone raw bench audio files remain off-repo). Reported wired-hardware WER values used a different, undocumented reference-word count from the 45-word comparison, so comparisons should be interpreted cautiously.

---

## Side-by-Side Summary (Links 1–6)

| Link | Pre-Flight Sim (`65` clips) | Initial MSO24 CSV / Scope Check | Direct Wired Emona Speech Benchmark (`0:00–0:30`) | Key Engineering Insight |
|---|---|---|---|---|
| **Link 1: Normal AM** (`Exps. 4 & 6`) | `7.13%` WER, `STOI = 0.9714` (`m = 0.70`) | `P = 7.20 Vpp`, `Q = 2.60 Vpp`, `m = 0.47` (`η = 9.95%`; cal `0.64`) | **Wired Emona:** `10.00%` WER (`+3.33 pp` vs. GNU Radio `6.67%`); `HW-Calibrated` WAV: `8.89%` WER, `0.8166` STOI, `4.20 dB` SNR | High speech crest factor forces lower practical AM depth (`m = 0.47`), gently raising consonant confusions while preserving sentences. |
| **Link 2: Overmod AM** (`Exps. 4 & 6`) | `7.01%` WER, `STOI = 0.9626` (masked by clip norm.) | `VDC = 0 V`, `Q = 0.00 V`, `P = 1.52 Vpp` diode clipping | **Direct Emona:** `100.00%` WER, `0.6100` STOI, `-2.50 dB` SNR, `2.70 Hz` F0 (`HW-Calibrated`: `100.00%`, `0.6068`) | Fixing `480 kHz` DC offset exposes the real pinch-off & `|m(t)|` diode fold failure missed in pre-flight software. |
| **Link 3: Coherent DSB-SC** (`Exps. 5 & 7`) | `7.69%` WER (`Δφ = 60°`), `STOI = 0.9552` | `Δφ = 0°`, `39.76 s` @ `25 kS/s`, `7.960 Vpp` (`hw_dsbsc_phase60_raw.csv`) | **Direct `.wav` in git (`hw_dsbsc_locked_24k.wav`):** `1.79%` 5-clip / **`2.22%` 30 s WER**, `0.8465` STOI, `-2.04 dB` SNR | Real RF-to-ASR capture succeeds cleanly; analog filter group delay lowers sample SNR (`-2.04 dB`) without hurting STOI or Whisper. |
| **Link 4: Narrowband FM** (`Exp. 10`) | `6.22%` WER (`Δf = 3.5 kHz`), `STOI = 0.9864` | `2.59 kHz` ZCD pulse diagnostic (`hw_fm_nbfm_raw.csv`) | **Wired Emona:** `8.33%` WER, `0.9600` STOI, `7.40 dB` SNR, `2.20 Hz` F0 (`HW-Calibrated`: `6.67%`, `0.9589`, `7.45 dB`) | Constant-envelope ZCD yields top analog STOI and pitch preservation once comparator threshold & VCO deviation are centered. |
| **Link 5: Binary FSK** (`Exp. 16`) | `31.90%` WER (offline PCM), `STOI = 0.6482` | `2,083.3 bps` PRBS CSV: `5.20 Vpp`, `0.34%` mismatch (`7/2077`) | **Wired Emona (-6 dB):** `0.410%` BER, `12.22%` WER, `0.7540` STOI, `0.95 dB` SNR, `1.90 Hz` F0 (`HW-Calibrated`: `0.410%` BER, `11.11%`) | Live G.711-style `6 kHz` μ-law (`48 kbit/s`) stays intelligible near `0.41%` BER with minor verb-tense slips. |
| **Link 6: BPSK Cliff** (`Exp. 17`) | `35.29%` WER (`1.5%` QPSK bits), `STOI = 0.6935` | `2,083.3 bps` PRBS CSV: `7.40 Vpp`, `7.37%` mismatch (`153/2077`, 24 spikes) | **Wired Emona Cliff:** `2.480%` BER, `55.56%` WER, `0.6550` STOI, `-0.12 dB` SNR, `F0 = N/A` (`HW-Calibrated`: `2.481%` BER, `42.22%`) | Phase stress (`Δφ = 45°`) + noise pushes uncoded μ-law MSBs over the cliff, causing impulse pops and ASR collapse. |

---

## Reproducibility Files
- **30 s Three-Way Summary & WAV Links:** [`../results/comparison_30s/HARDWARE_COMPARISON.md`](../results/comparison_30s/HARDWARE_COMPARISON.md)
- **Full 5-Clip Raw Link 3 JSON:** [`../results/hw_dsbsc_locked/wer_results.json`](../results/hw_dsbsc_locked/wer_results.json)
- **Links 1 & 2 Detailed Bench Log:** [`am_links_1_2_lab_log.md`](am_links_1_2_lab_log.md)
- **Oscilloscope & Bench Table CSV:** [`hardware_measurements_table.csv`](hardware_measurements_table.csv)
