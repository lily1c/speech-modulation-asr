# Emona ETT-101/C Hardware Evidence

This directory stores physical lab evidence for the finalized **6 modulation conditions**, organized by condition and Emona lab experiment for traceability in the final report and presentation (`presentation/Speech_Modulation_ASR_Final_Deck.pptx`).

## Evidence Index

| Condition Folder | Emona Manual Reference | Trainer Wiring Photos | Scope Traces | Status |
|---|---|---|---|---|
| [`hw_am_normal/`](hw_am_normal/) | Exp. 4 & Exp. 6 (Normal AM, $m \approx 0.70$) | Pending | Pending | Ready for wiring |
| [`hw_am_overmod/`](hw_am_overmod/) | Exp. 4 & Exp. 6 (Overmodulated AM, $m > 1.1$) | Pending | Pending | Ready for wiring |
| [`hw_dsbsc_phase60/`](hw_dsbsc_phase60/) | Exp. 5 & Exp. 7 (DSB-SC, $\Delta\phi = 60^\circ$) | Pending | Pending | Ready for wiring |
| [`hw_fm_nbfm/`](hw_fm_nbfm/) | Exp. 10 (NBFM, VCO + 12 $\mu$s ZCD) | Pending | Pending | Ready for wiring |
| [`hw_fsk_bfsk/`](hw_fsk_bfsk/) | Exp. 16 (BFSK Modulation & Demodulation) | Pending | Pending | Ready for wiring |
| [`hw_psk_cliff/`](hw_psk_cliff/) | Exp. 17 (BPSK / QPSK & Channel Noise) | Pending | Pending | Ready for wiring |

## Naming Convention
- Trainer board photos: `<condition>_board_01.jpg` (or `.png`)
- Oscilloscope captures: `<condition>_scope_<signal>.png` (e.g., `hw_am_normal_scope_envelope.png`, `hw_am_normal_scope_recovered.png`)
- Matching bench measurements go in [`../experiments/bench_run_log.csv`](../experiments/bench_run_log.csv).
