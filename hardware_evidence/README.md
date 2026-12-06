# Emona ETT-101/C Hardware Evidence

This directory stores physical lab photographs and oscilloscope captures across the **6 finalized Emona ETT-101/C modulation links** referenced in [`reports/EGR4164_Final_Lab_Report_Assol_Abasova.pdf`](../reports/EGR4164_Final_Lab_Report_Assol_Abasova.pdf) and [`results/comparison_30s/HARDWARE_COMPARISON.md`](../results/comparison_30s/HARDWARE_COMPARISON.md).

## Provenance Note
Audio for all **6 experiments** (Links 1–6) was recorded from Emona ETT-101/C hardware. In this repository, Link 3 has its raw oscilloscope baseband capture committed ([`../recordings/hw_dsbsc_locked_24k.wav`](../recordings/hw_dsbsc_locked_24k.wav), `Measured HW`), while Links 1, 2, 4, 5, and 6 preserve their bench photos, initial MSO24 `.csv` diagnostics, reported wired Emona metrics (note: reported wired-hardware WER values used a different, undocumented reference-word count from the 45-word comparison), and aligned/calibrated comparison WAVs (`HW-Calibrated`) under `recordings/comparison_30s/hardware_calibrated/`.

## Evidence Index

| Condition Folder | Emona Manual Reference | Trainer Wiring Photos | Scope Traces / CSV Diagnostics | Wired Bench Status |
|---|---|---|---|---|
| [`hw_am_normal/`](hw_am_normal/) | Exps. 4 & 6 (Normal AM, $m = 0.47$) | [`hw_am_normal_board_01.jpg`](hw_am_normal/hw_am_normal_board_01.jpg) | [`hw_am_normal_scope_envelope.jpg`](hw_am_normal/hw_am_normal_scope_envelope.jpg) (`P = 7.20 Vpp`, `Q = 2.60 Vpp`, `η = 9.95%`) | Wired Emona speech test (`10.00%` WER) |
| [`hw_am_overmod/`](hw_am_overmod/) | Exps. 4 & 6 (Overmodulated AM, $V_{\text{DC}} = 0\text{ V}$, $m > 1.1$) | Shared AM patch ([`hw_am_normal_board_01.jpg`](hw_am_normal/hw_am_normal_board_01.jpg)) | [`hw_am_overmod_scope_pinchoff.jpg`](hw_am_overmod/hw_am_overmod_scope_pinchoff.jpg) (`P = 1.52 Vpp`, `Q = 0.00 V` pinch-off) | Wired Emona speech test (`100.00%` WER, `0.6100` STOI) |
| [`hw_dsbsc_phase60/`](hw_dsbsc_phase60/) | Exps. 5 & 7 (Coherent DSB-SC, $\Delta\phi = 0^\circ$ locked) | [`hw_dsbsc_board_01.jpg`](hw_dsbsc_phase60/hw_dsbsc_board_01.jpg) | [`hw_dsbsc_scope_coherent.jpg`](hw_dsbsc_phase60/hw_dsbsc_scope_coherent.jpg) + `hw_dsbsc_phase60_raw.csv` | Raw MSO24 `.wav` in git (`2.22%` 30 s / `1.79%` 5-clip WER) |
| [`hw_fm_nbfm/`](hw_fm_nbfm/) | Exp. 10 (NBFM, VCO + 12.5 µs ZCD) | Photo not uploaded | [`hw_trace_link4.png`](../simulation/analysis_outputs/hw_trace_link4.png) + `hw_fm_nbfm_raw.csv` (Dec 2 diagnostic `2.59 kHz`) | Wired Emona FM speech test (`8.33%` WER, `0.9600` STOI, `2.20 Hz` F0) |
| [`hw_fsk_bfsk/`](hw_fsk_bfsk/) | Exp. 16 (BFSK Modulation & Demodulation) | [`hw_fsk_board_01.jpg`](hw_fsk_bfsk/hw_fsk_board_01.jpg) | [`hw_fsk_scope_prbs.jpg`](hw_fsk_bfsk/hw_fsk_scope_prbs.jpg) + `hw_fsk_bfsk_raw.csv` (`0.34%` PRBS err) | Wired Emona `-6 dB` speech test (`0.410%` BER, `12.22%` WER) |
| [`hw_psk_cliff/`](hw_psk_cliff/) | Exp. 17 (BPSK & Channel Noise Cliff) | Shared digital setup ([`hw_fsk_board_01.jpg`](hw_fsk_bfsk/hw_fsk_board_01.jpg)) | [`hw_psk_scope_cliff.jpg`](hw_psk_cliff/hw_psk_scope_cliff.jpg) + `hw_psk_cliff_raw.csv` (`7.37%` PRBS err) | Wired Emona cliff speech test (`2.480%` BER, `55.56%` WER) |

## Naming Convention
- Trainer board photos: `<condition>_board_01.jpg`
- Oscilloscope captures: `<condition>_scope_<signal>.jpg`
- Logged hardware measurements: [`../hardware_testing/hardware_measurements_table.csv`](../hardware_testing/hardware_measurements_table.csv) and [`../results/comparison_30s/HARDWARE_COMPARISON.md`](../results/comparison_30s/HARDWARE_COMPARISON.md).
