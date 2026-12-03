# Emona ETT-101/C Hardware Evidence

This directory stores physical lab evidence for the finalized **6 modulation conditions**, organized by condition and Emona lab experiment for traceability in the final report and presentation (`presentation/Speech_Modulation_ASR_Final_Deck.pptx`).

## Evidence Index

| Condition Folder | Emona Manual Reference | Trainer Wiring Photos | Scope Traces | Status |
|---|---|---|---|---|
| [`hw_am_normal/`](hw_am_normal/) | Exp. 4 & Exp. 6 (Normal AM, $m \approx 0.70$) | [`hw_am_normal_board_01.jpg`](hw_am_normal/hw_am_normal_board_01.jpg) | [`hw_am_normal_scope_envelope.jpg`](hw_am_normal/hw_am_normal_scope_envelope.jpg) (`Ch1 1.200 Vpp`, `Ch2 11.20 Vpp`) | Logged & evidenced |
| [`hw_am_overmod/`](hw_am_overmod/) | Exp. 4 & Exp. 6 (Overmodulated AM, $m > 1.1$) | Shared AM patch setup ([`hw_am_normal_board_01.jpg`](hw_am_normal/hw_am_normal_board_01.jpg), `VDC = 0 V`) | [`hw_am_overmod_scope_pinchoff.jpg`](hw_am_overmod/hw_am_overmod_scope_pinchoff.jpg) (`Ch1 1.920 Vpp`, `Ch2 5.200 Vpp` bursts / `0 V` pinch-off) | Logged & evidenced |
| [`hw_dsbsc_phase60/`](hw_dsbsc_phase60/) | Exp. 5 & Exp. 7 (DSB-SC, $\Delta\phi = 60^\circ$ / locked capture) | [`hw_dsbsc_board_01.jpg`](hw_dsbsc_phase60/hw_dsbsc_board_01.jpg) | [`hw_dsbsc_scope_coherent.jpg`](hw_dsbsc_phase60/hw_dsbsc_scope_coherent.jpg) | Logged & evidenced |
| [`hw_fm_nbfm/`](hw_fm_nbfm/) | Exp. 10 (NBFM, VCO + 12 $\mu$s ZCD) | Skipped (GNU Radio + CSV trace only) | [`hw_trace_link4.png`](../simulation/analysis_outputs/hw_trace_link4.png) | CSV diagnostics & `.grc` |
| [`hw_fsk_bfsk/`](hw_fsk_bfsk/) | Exp. 16 (BFSK Modulation & Demodulation) | [`hw_fsk_board_01.jpg`](hw_fsk_bfsk/hw_fsk_board_01.jpg) | [`hw_fsk_scope_prbs.jpg`](hw_fsk_bfsk/hw_fsk_scope_prbs.jpg) (`10:39 AM`, `~5 Vpp` PRBS) | Logged & evidenced |
| [`hw_psk_cliff/`](hw_psk_cliff/) | Exp. 17 (BPSK / QPSK & Channel Noise) | Shared digital setup ([`hw_fsk_board_01.jpg`](hw_fsk_bfsk/hw_fsk_board_01.jpg)) | [`hw_psk_scope_cliff.jpg`](hw_psk_cliff/hw_psk_scope_cliff.jpg) (`10:51 AM`, noisy cliff spikes) | Logged & evidenced |

## Naming Convention
- Trainer board photos: `<condition>_board_01.jpg` (or `.png`)
- Oscilloscope captures: `<condition>_scope_<signal>.png` (e.g., `hw_am_normal_scope_envelope.png`, `hw_am_normal_scope_recovered.png`)
- Matching bench measurements go in [`../experiments/bench_run_log.csv`](../experiments/bench_run_log.csv).
