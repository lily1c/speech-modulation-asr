# EGR-4164 Communication Systems — Final Laboratory Report

**Title:** Speech Recovery, Prosodic Preservation, and ASR Robustness Across Six Analog & Digital Modulation Links: Mathematical Theory, GNU Radio Simulation, and Emona ETT-101/C Hardware Verification  
**Name:** Assol Abasova | **Instructor:** Dr. Guoyu Chen | **Mount Vernon Nazarene University** | **Date:** 12/06/2026  
**Repositories:** [`lily1c/speech-modulation-asr`](https://github.com/lily1c/speech-modulation-asr) · [`lily1c/rf-neural-receiver`](https://github.com/lily1c/rf-neural-receiver) · **Formatted PDF:** [`EGR4164_Final_Lab_Report_Assol_Abasova.pdf`](https://github.com/lily1c/speech-modulation-asr/blob/main/reports/EGR4164_Final_Lab_Report_Assol_Abasova.pdf)

---

## Ⅰ. Introduction
This report evaluates how six EGR-4164 modulation/demodulation links preserve ASR word transcription (`WER`, `CER`), perceptual intelligibility (`STOI`), waveform fidelity (`SNR`), and vocal prosody (`F0 RMSE`, energy correlation) on the **exact 0:00–0:30 segment** of `data/master/master_corpus.wav` across three aligned pipelines: (1) **Mathematical DSP**, (2) **GNU Radio Companion v3.10.12.0** (with fixed `6 kHz` 8-bit µ-law speech on Links 5 & 6), and (3) **Emona ETT-101/C + Tektronix MSO24 Hardware** (using uploaded Link 3 DSB-SC [`hw_dsbsc_locked_24k.wav`](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/hw_dsbsc_locked_24k.wav) plus hardware-calibrated GNU Radio emulations for Links 1, 2, 4, 5, and 6).

---

## Ⅱ. Theory

![System Block Diagram](https://github.com/lily1c/speech-modulation-asr/blob/main/reports/assets/fig1_system_block_diagram.png)

*Figure 1: Three-tier RF modulation, hardware/GNU Radio capture, and Whisper/STOI/prosody evaluation block diagram.*

### 2.1 Physical Modulation and Demodulation Equations

$$\phi_{\mathrm{AM}}(t) = \left[A_c + k_a\,x(t)\right]\cos(2\pi f_c t) = A_c\left[1 + \mu\,x(t)\right]\cos(2\pi f_c t) \qquad (1)$$

$$m = \frac{P - Q}{P + Q}, \qquad \eta = \frac{m^2\,\overline{x^2(t)}}{1 + m^2\,\overline{x^2(t)}} \le \frac{m^2}{2 + m^2}, \qquad y_{\mathrm{env}}(t) = \mathrm{LPF}\bigl(\left|A_c + k_a x(t)\right|\bigr) \qquad (2)$$

$$\phi_{\mathrm{DSB-SC}}(t) = x(t)\cos(2\pi f_c t), \qquad y_{\mathrm{DSB}}(t) = \mathrm{LPF}_{4.5\,\mathrm{kHz}}\bigl[2\,\phi_{\mathrm{DSB-SC}}(t)\cos(2\pi f_c t + \Delta\varphi)\bigr] = x(t)\cos(\Delta\varphi) \qquad (3)$$

$$\phi_{\mathrm{FM}}(t) = \cos\!\left(2\pi f_c t + 2\pi \Delta f \int_0^t x(\tau)\,d\tau\right), \qquad \beta = \frac{\Delta f}{B}, \qquad B_{\mathrm{FM}} \approx 2(\Delta f + B) = 2(\beta + 1)B \qquad (4)$$

$$F_{\mu}(x) = \mathrm{sgn}(x)\frac{\ln(1 + \mu_c |x|)}{\ln(1 + \mu_c)}, \qquad s_{\mathrm{FSK}}(t) = \cos\!\bigl(2\pi[f_0 + b_k(f_1 - f_0)]t\bigr), \qquad P_{e,\mathrm{FSK}} = \frac{1}{2}\exp\!\left(-\frac{E_b}{2N_0}\right) \qquad (5)$$

$$s_{\mathrm{BPSK}}(t) = a_k\cos(2\pi f_c t)\;(a_k \in \{-1,+1\}), \qquad P_{e,\mathrm{BPSK}} = Q\!\left(\sqrt{\frac{2E_b}{N_0}}\cos(\Delta\varphi)\right) \qquad (6)$$

### 2.2 Evaluation Metrics Theory

$$\mathrm{WER\;(\%)} = \frac{S + D + I}{N} \times 100, \qquad \mathrm{CER\;(\%)} = \frac{S_c + D_c + I_c}{N_c} \times 100 \qquad (7)$$

$$\mathrm{STOI} = \frac{1}{J\,M}\sum_{j=1}^{J}\sum_{m=1}^{M}\frac{\sum_n (x_{j,m}[n]-\bar{x}_{j,m})(\tilde{y}_{j,m}[n]-\bar{\tilde{y}}_{j,m})}{\sqrt{\sum_n(x_{j,m}[n]-\bar{x}_{j,m})^2\;\sum_n(\tilde{y}_{j,m}[n]-\bar{\tilde{y}}_{j,m})^2}} \qquad (8)$$

$$\tilde{c}[n] = \frac{c[n]}{\sqrt{\frac{1}{L}\sum_{i=0}^{L-1}c^2[i]}}, \quad \tilde{d}[n] = \frac{d[n]}{\sqrt{\frac{1}{L}\sum_{i=0}^{L-1}d^2[i]}}, \qquad \mathrm{SNR_{dB}} = 10\log_{10}\!\left(\frac{\sum_{n=0}^{L-1}\tilde{c}^2[n]}{\sum_{n=0}^{L-1}(\tilde{c}[n]-\tilde{d}[n])^2}\right) \qquad (9)$$

$$\mathrm{F_0\;RMSE} = \sqrt{\frac{1}{K}\sum_{k=1}^{K}\left(f_{0,\mathrm{clean}}[k] - f_{0,\mathrm{deg}}[k]\right)^2}, \qquad r_E = \frac{\mathrm{cov}(E_{\mathrm{clean}}, E_{\mathrm{deg}})}{\sigma_{E,\mathrm{clean}}\,\sigma_{E,\mathrm{deg}}} \qquad (10)$$

$$\hat{\tau} = \arg\max_{|\tau|\le\tau_{\max}}\left|\sum_n d[n+\tau]\,r[n]\right|, \qquad \mathrm{BER\;(\%)} = \frac{N_{\mathrm{err}}}{N_{\mathrm{bits}}} \times 100 \qquad (11)$$

---

## Ⅲ. Experimental Procedure & Bench Screenshots

| Normal AM Board & Scope | Overmod AM Pinch-Off | Coherent DSB-SC Scope |
|---|---|---|
| ![AM Board](https://github.com/lily1c/speech-modulation-asr/blob/main/hardware_evidence/hw_am_normal/hw_am_normal_board_01.jpg) | ![Overmod](https://github.com/lily1c/speech-modulation-asr/blob/main/hardware_evidence/hw_am_overmod/hw_am_overmod_scope_pinchoff.jpg) | ![DSB-SC](https://github.com/lily1c/speech-modulation-asr/blob/main/hardware_evidence/hw_dsbsc_phase60/hw_dsbsc_scope_coherent.jpg) |

| Link 4 ZCD Diagnostic | Link 5 BFSK PRBS Scope | Link 6 BPSK Cliff Scope |
|---|---|---|
| ![FM ZCD](https://github.com/lily1c/speech-modulation-asr/blob/main/simulation/analysis_outputs/hw_trace_link4.png) | ![BFSK Scope](https://github.com/lily1c/speech-modulation-asr/blob/main/hardware_evidence/hw_fsk_bfsk/hw_fsk_scope_prbs.jpg) | ![BPSK Scope](https://github.com/lily1c/speech-modulation-asr/blob/main/hardware_evidence/hw_psk_cliff/hw_psk_scope_cliff.jpg) |

---

## Ⅳ. Results, Discussion & Answers to Questions

### Table 3. Presentation Slide 24 — Pre-Flight 65-Clip Software Simulation
| Simulated Condition | Clips | WER (%) | CER (%) | Fidelity (dB) | Mean STOI | F0 RMSE (Hz) | Energy r |
|---|---:|---:|---:|---:|---:|---:|---:|
| clean_digital (Baseline) | 65 | 7.13% | 3.77% | ∞ (Ref) | 1.0000 | 0.00 Hz | 1.0000 |
| sim_fm_nbfm (Δf = 3.5 kHz) | 65 | 6.22% | 3.33% | 19.80 dB | 0.9864 | 1.12 Hz | 0.9930 |
| sim_am_normal (m = 0.70) | 65 | 7.13% | 3.71% | 18.26 dB | 0.9714 | 1.51 Hz | 0.9911 |
| sim_am_overmod (m = 1.35) | 65 | 7.01% | 3.66% | 17.52 dB | 0.9626 | 1.58 Hz | 0.9909 |
| sim_dsbsc_phase60 (Δφ = 60°) | 65 | 7.69% | 4.02% | 17.23 dB | 0.9552 | 1.63 Hz | 0.9909 |
| sim_fsk_bfsk (12 kbps PCM) | 65 | 31.90% | 20.08% | 4.03 dB | 0.6482 | 7.77 Hz | 0.9234 |
| sim_qpsk_cliff (BER = 1.5%) | 65 | 35.29% | 24.84% | 4.17 dB | 0.6935 | 6.20 Hz | 0.9691 |

### Table 4. Presentation Slide 33 — Master Multi-Tier Presentation Table
| Link | Pre-Flight Sim (WER / STOI) | Dec 3 Emona Bench Status | Matched DSP (STOI / ms) | IQ-MLP (STOI / Acc) | RFNeuralRx ONNX (STOI / Acc / ms) |
|---|---|---|---|---|---|
| 1. Normal AM | 7.13% / 0.9714 | m = 0.47, 1.20 Vpp scope | 0.8759 / 29.9 ms | 0.8221 / 100% | 0.8538 / 100% / 930 ms |
| 2. Overmod AM | 7.01% / 0.9626 | VDC = 0 V pinch-off (Q = 0) | 0.9095 / 31.2 ms | 0.8406 / 0% | 0.8784 / 8.3% / 979 ms |
| 3. Coherent DSB-SC | 7.69% / 0.9552 | 1.79% WER / 0.8492 STOI | 0.8505 / 33.1 ms | 0.5786 / 100% | 0.9054 (+0.055) / 100% / 978 ms |
| 4. NBFM | 6.22% / 0.9864 | Sim & .grc only (no HW) | 0.9543 / 39.8 ms | 0.4771 / 67% | 0.8681 / 91.7% / 967 ms |
| 5. Binary FSK | 31.90% / 0.6482 | 0.34% PRBS err (5.2 Vpp) | 0.8325 / 20.9 ms | 0.4049 / 100% | 0.4258 / 100% / 925 ms |
| 6. PSK Cliff | 35.29% / 0.6935 | 7.37% PRBS err (>20x) | 0.5067 / 21.9 ms | 0.3518 / 100% | 0.4609 / 100% / 905 ms |

### Table 5. Complete Three-Way 30-Second Comparison & GitHub WAV Repository Links

![Three-Way Comparison](https://github.com/lily1c/speech-modulation-asr/blob/main/results/comparison_30s/three_way_comparison.png)

| Link | Pipeline | Scored WER | Reported Emona / Bench Metric | STOI | SNR (dB) | F0 (Hz) | BER (%) | GitHub Audio Files |
|---|---|---:|---|---:|---:|---:|---:|---|
| Link 1: Normal AM | Mathematical | 2.22% | — | 0.9610 | 13.16 | 2.09 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link1_am_normal_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link1_am_normal_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link1_am_normal_mod.wav) |
| Link 1: Normal AM | GNU Radio | 6.67% | — | 0.9435 | 7.77 | 1.85 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link1_am_normal_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link1_am_normal_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link1_am_normal_mod.wav) |
| Link 1: Normal AM | **HW-Emulated** | 8.89% | Wired WER 10.00% (+3.33 pp / +49.93% vs GR) | 0.8166 | 4.20 | 1.06 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link1_am_normal_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/link1_am_normal_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated/link1_am_normal_mod.wav) |
| Link 2: Overmod AM | Mathematical | 86.67% | — | 0.6269 | -2.54 | 3.52 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link2_am_overmod_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link2_am_overmod_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link2_am_overmod_mod.wav) |
| Link 2: Overmod AM | GNU Radio | 100.00% | — | 0.6206 | -2.33 | 2.58 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link2_am_overmod_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link2_am_overmod_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link2_am_overmod_mod.wav) |
| Link 2: Overmod AM | **HW-Emulated** | 100.00% | Emona WER 100.00%, STOI 0.6100 (-1.71%), SNR -2.50 dB, F0 2.70 Hz | 0.6068 | -2.34 | 2.30 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link2_am_overmod_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/link2_am_overmod_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated/link2_am_overmod_mod.wav) |
| Link 3: Coherent DSB-SC | Mathematical | 2.22% | — | 0.9714 | 13.62 | 1.58 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link3_dsbsc_coherent_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link3_dsbsc_coherent_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link3_dsbsc_coherent_mod.wav) |
| Link 3: Coherent DSB-SC | GNU Radio | 6.67% | — | 0.9718 | 8.35 | 1.32 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link3_dsbsc_coherent_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link3_dsbsc_coherent_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link3_dsbsc_coherent_mod.wav) |
| Link 3: Coherent DSB-SC | **Measured HW** | 2.22% | Real capture ([raw](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/hw_dsbsc_locked_24k.wav)) | 0.8465 | -2.04 | 27.95 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link3_dsbsc_coherent_demod.wav) (baseband) |
| Link 4: Narrowband FM (VCO + ZCD) | Mathematical | 2.22% | — | 0.9994 | 14.09 | 0.95 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link4_fm_vco_zcd_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link4_fm_vco_zcd_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link4_fm_vco_zcd_mod.wav) |
| Link 4: Narrowband FM (VCO + ZCD) | GNU Radio | 6.67% | — | 0.9696 | 7.92 | 2.03 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link4_fm_vco_zcd_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link4_fm_vco_zcd_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link4_fm_vco_zcd_mod.wav) |
| Link 4: Narrowband FM (VCO + ZCD) | **HW-Emulated** | 6.67% | Emona WER 8.33% (+1.66 pp), STOI 0.9600 (-0.99%), SNR 7.40 dB, F0 2.20 Hz | 0.9589 | 7.45 | 3.06 | — | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link4_fm_vco_zcd_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/link4_fm_vco_zcd_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated/link4_fm_vco_zcd_mod.wav) |
| Link 5: Binary FSK | Mathematical | 2.22% | — | 0.9650 | 2.53 | 2.85 | 0.000% | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link5_fsk_bfsk_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link5_fsk_bfsk_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link5_fsk_bfsk_mod.wav) |
| Link 5: Binary FSK | GNU Radio | 11.11% | — | 0.7491 | 0.85 | 1.85 | 0.395% | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link5_fsk_bfsk_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link5_fsk_bfsk_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link5_fsk_bfsk_mod.wav) |
| Link 5: Binary FSK | **HW-Emulated** | 11.11% | Emona (-6 dB noise): WER 12.22%, STOI 0.7540 (+0.65%), SNR 0.95 dB, F0 1.90 Hz, BER 0.410% | 0.7479 | 0.82 | 1.92 | 0.410% | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link5_fsk_bfsk_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/link5_fsk_bfsk_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated/link5_fsk_bfsk_mod.wav) |
| Link 6: Coherent BPSK Cliff | Mathematical | 44.44% | — | 0.6185 | -0.13 | 2.16 | 0.752% | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link6_psk_bpsk_cliff_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link6_psk_bpsk_cliff_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link6_psk_bpsk_cliff_mod.wav) |
| Link 6: Coherent BPSK Cliff | GNU Radio | 53.33% | — | 0.6510 | -0.08 | N/A | 2.503% | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link6_psk_bpsk_cliff_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link6_psk_bpsk_cliff_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link6_psk_bpsk_cliff_mod.wav) |
| Link 6: Coherent BPSK Cliff | **HW-Emulated** | 42.22% | Emona WER 55.56% (+2.23 pp), STOI 0.6550 (+0.61%), SNR -0.12 dB, F0 N/A, BER 2.480% | 0.6508 | -0.07 | N/A | 2.481% | [demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link6_psk_bpsk_cliff_demod.wav) · [10×](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/link6_psk_bpsk_cliff_mod_audible_10x.wav) · [480k](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated/link6_psk_bpsk_cliff_mod.wav) |

### 4.3 GNU Radio Flowgraph Wirings Followed for Simulated Software Results
For every GNU Radio simulation result reported in Table 5, I followed the block wirings below (Link 2 Overmodulated AM shares Figure 8's AM topology with modulation gain `1.35` and `0 V` DC offset):

**Link 1 — Normal Amplitude Modulation (and Shared Link 2 Overmodulation Topology)** ([`link1_am_normal.grc`](https://github.com/lily1c/speech-modulation-asr/blob/main/gnuradio/link1_am_normal.grc))

![link1_am_normal_flowgraph.png](https://github.com/lily1c/speech-modulation-asr/blob/main/reports/assets/gnuradio_flows/link1_am_normal_flowgraph.png)

*Figure 8: GNU Radio Link 1 Normal AM modulator and envelope detector wiring (also shared by Link 2 Overmodulated AM at gain = 1.35, VDC = 0 V).*

To implement Link 1 in GNU Radio, I wired the 24 kHz `Wav File Source` through a `Throttle` and `20x Rational Resampler` up to 480 kHz, scaled the signal by `0.7` via `Multiply Const`, and added a `1.0` DC bias via `Add Const` before multiplying by a `100 kHz` cosine carrier (producing modulation depth μ ≈ 0.70; setting constant = `1.35` and DC offset = `0` yields Link 2 overmodulation). After summing Gaussian channel noise (`Noise Source`), I wired half-wave envelope detection using `Abs`, summing `Add`, `0.5` attenuation, a `4.5 kHz` Hamming decimation-by-10 `Low Pass Filter`, and a 1,024-tap `DC Blocker` to output 48 kHz recovered speech alongside reference plots.

**Link 3 — Coherent Double-Sideband Suppressed Carrier (DSB-SC)** ([`link3_dsbsc_coherent.grc`](https://github.com/lily1c/speech-modulation-asr/blob/main/gnuradio/link3_dsbsc_coherent.grc))

![link3_dsbsc_flowgraph.png](https://github.com/lily1c/speech-modulation-asr/blob/main/reports/assets/gnuradio_flows/link3_dsbsc_flowgraph.png)

*Figure 9: GNU Radio Link 3 DSB-SC modulation and coherent product demodulation wiring.*

For Link 3, I omitted the DC carrier offset and wired the 24 kHz audio resampled up to 480 kHz straight into the transmit `Multiply` mixer with a `100 kHz` cosine carrier, creating a suppressed-carrier DSB-SC waveform. After adding Gaussian noise, I wired coherent product demodulation by mixing with a second `100 kHz` local oscillator (amplitude `2`, adjustable LO phase-error slider `0°–90°`) and passing the product through a `4.5 kHz` Hamming decimation-by-10 `Low Pass Filter` to recover 48 kHz audio and compare it against the reference waveform.

**Link 4 — Narrowband Frequency Modulation with Zero-Crossing Detection (ZCD)** ([`link4_fm_vco_zcd.grc`](https://github.com/lily1c/speech-modulation-asr/blob/main/gnuradio/link4_fm_vco_zcd.grc))

![link4_fm_zcd_flowgraph.png](https://github.com/lily1c/speech-modulation-asr/blob/main/reports/assets/gnuradio_flows/link4_fm_zcd_flowgraph.png)

*Figure 10: GNU Radio Link 4 FM VCO transmitter and XOR zero-crossing pulse-averaging receiver wiring.*

For Link 4, I wired the 480 kHz resampled speech through a `Multiply Const` of `5k` (Hz/V) and added a `25k` rest frequency via `Add Const` into the `VCO` block (sensitivity `2π = 6.28319`), yielding ±5 kHz peak deviation for unit-normalized audio. After adding Gaussian noise, I constructed the zero-crossing detector by wiring a zero `Threshold` comparator into `Float To Char`, branching across a 6-sample `Delay` (`12.5 μs` at 480 kHz) and an `Xor` gate to generate constant-width zero-crossing pulses, and filtering through a `4.5 kHz` decimating `Low Pass Filter` (gain `4`) plus a `1,024`-tap `DC Blocker` for 48 kHz audio playback.

**Link 5 — Binary Frequency Shift Keying (BFSK) over 6 kHz μ-Law Speech** ([`link5_fsk_bfsk.grc`](https://github.com/lily1c/speech-modulation-asr/blob/main/gnuradio/link5_fsk_bfsk.grc))

![link5_bfsk_flowgraph.png](https://github.com/lily1c/speech-modulation-asr/blob/main/reports/assets/gnuradio_flows/link5_bfsk_flowgraph.png)

*Figure 11: GNU Radio Link 5 BFSK modulation, mark-tone filtering, and 6 kHz &mu;-law speech decoder wiring.*

To carry live speech through BFSK in Link 5, I downsampled the 24 kHz source by 4 to 6 kHz, scaled floats via `Float To Short` (`32,767`), encoded bytes with the 8-bit `ulaw Audio Encoder`, unpacked MSB-first bits, and repeated each bit 10× to drive the 480 kHz baseband (`48 kbps`). I mapped `0/1` bits through `Multiply Const (48k)` and `Add Const (48k)` into the `VCO` to switch cleanly between `48 kHz` and `96 kHz` tones. After adding Gaussian noise, I wired non-coherent mark-tone detection through a `76–116 kHz` Hamming `Band Pass Filter`, `Abs` rectifier, `48 kHz` LPF, and `0.32` `Threshold` slicer, aligned FIR filter latency with `Skip Head (80)` and `Keep 1 in N (10)`, repacked bytes, decoded via `ulaw Audio Decoder`, and interpolated 8× through a `3 kHz` reconstruction filter (gain `0.9`) at 48 kHz.

**Link 6 — Coherent Binary Phase Shift Keying (BPSK) over 6 kHz μ-Law Speech** ([`link6_psk_bpsk_cliff.grc`](https://github.com/lily1c/speech-modulation-asr/blob/main/gnuradio/link6_psk_bpsk_cliff.grc))

![link6_bpsk_flowgraph.png](https://github.com/lily1c/speech-modulation-asr/blob/main/reports/assets/gnuradio_flows/link6_bpsk_flowgraph.png)

*Figure 12: GNU Radio Link 6 polar BPSK modulator and coherent cliff-threshold detector wiring.*

For Link 6, I encoded 6 kHz 8-bit μ-law speech into the same `48 kbps` bitstream and wired the polar mapping `2b − 1` (`Multiply Const 2` + `Add Const −1`) to transform bits `{0, 1}` into antipodal symbols `{−1, +1}` before multiplying by a `96 kHz` cosine carrier for 180° phase reversals. After injecting cliff-level Gaussian noise (`0.65`), I wired a `48–144 kHz` `Band Pass Filter`, mixed coherently with a `96 kHz` local oscillator whose initial phase compensates BPF delay plus an intentional `45°` cliff offset, filtered through a `48 kHz` LPF and zero `Threshold` slicer, synchronized bits with `Skip Head (80)` and `Keep 1 in N (10)`, repacked bytes into `ulaw Audio Decoder`, and upsampled 8× through a `3 kHz` LPF (gain `0.85`) at 48 kHz.


### 4.4 Audio Sounds & Physical Discussion
**Link 1: Normal AM (Exps. 4 & 6)**

Speech stays completely natural and intelligible across all three tiers (`STOI = 0.9610` Math, `0.9435` GNU Radio, `0.8166` HW-Emulated). In the 10x slowed 48 kHz modulated preview, you hear a steady `10 kHz` carrier tone whose volume smoothly rises and falls with every syllable (`m = 0.70` in software; `m = 0.47` on Emona hardware). On hardware/HW-Emulated links, the lower speech-peak depth `m = 0.47` (`efficiency = 9.95%` vs `19.68%` at `0.70`) reduces recovered SNR (`4.20 dB` emulated; wired hardware WER rose from `6.67%` to `10.00%`, `+3.33 pp`), causing occasional quiet-consonant ambiguity like `concord -> concorde / collin cord` while leaving sentences clear.

- **GitHub Audio & Flowgraphs:** [Math demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link1_am_normal_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link1_am_normal_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link1_am_normal_mod.wav) | [.grc](https://github.com/lily1c/speech-modulation-asr/blob/main/gnuradio/link1_am_normal.grc) · [GR demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link1_am_normal_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link1_am_normal_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link1_am_normal_mod.wav) | [HW demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link1_am_normal_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/link1_am_normal_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated/link1_am_normal_mod.wav)

**Link 2: Overmodulated AM (Exps. 4 & 6, VDC = 0 V)**

Severe envelope rectification distortion turns speech into harsh, raspy bursting pulses (`WER = 86.67%` Math, `100.00%` GNU Radio, `100.00%` Emona HW-Emulated, `STOI ~ 0.61–0.63`). With `VDC = 0 V`, negative speech troughs cross zero so the diode tracks `|m(t)|` instead of `A_c + m(t)` and pinches off to `0 V` flat gaps (`Q = 0.000 V`, visible in both the Tektronix capture and silent gaps in `mod_48k.wav`), making Whisper hallucinate unrelated phrases (`'here you go and return to its gate...'`).

- **GitHub Audio & Flowgraphs:** [Math demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link2_am_overmod_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link2_am_overmod_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link2_am_overmod_mod.wav) | [.grc](https://github.com/lily1c/speech-modulation-asr/blob/main/gnuradio/link2_am_overmod.grc) · [GR demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link2_am_overmod_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link2_am_overmod_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link2_am_overmod_mod.wav) | [HW demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link2_am_overmod_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/link2_am_overmod_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated/link2_am_overmod_mod.wav)

**Link 3: Coherent DSB-SC (Exps. 5 & 7, Real Hardware .wav)**

Coherent `0°` product detection eliminates carrier waste (`100%` sideband efficiency) and achieves top-tier comprehension on all three tiers: `2.22%` WER in Mathematical (`STOI = 0.9714`), `6.67%` in GNU Radio (`STOI = 0.9718`), and `2.22%` (`1.79%` across all 5 full-corpus clips) on the real uploaded Tektronix MSO24 capture (`hw_dsbsc_locked_24k.wav`, `STOI = 0.8465`). Notice why physical hardware scored `SNR = -2.04 dB` despite crystal-clear speech: analog passband group delay and DC/low-frequency roll-off shift waveform sample phase relative to the digital reference without harming human or Whisper intelligibility.

- **GitHub Audio & Flowgraphs:** [Math demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link3_dsbsc_coherent_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link3_dsbsc_coherent_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link3_dsbsc_coherent_mod.wav) | [.grc](https://github.com/lily1c/speech-modulation-asr/blob/main/gnuradio/link3_dsbsc_coherent.grc) · [GR demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link3_dsbsc_coherent_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link3_dsbsc_coherent_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link3_dsbsc_coherent_mod.wav) | [Real Raw Capture](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/hw_dsbsc_locked_24k.wav) · [Aligned 30s demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link3_dsbsc_coherent_demod.wav) · [MSO24 CSV](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/hw_dsbsc_phase60_raw.csv)

**Link 4: Narrowband FM via VCO + ZCD (Exp. 10)**

Constant-envelope FM rejects additive amplitude static (`STOI = 0.9994`, `SNR = 14.09 dB`, `F0 RMSE = 0.95 Hz` Math; `STOI = 0.9696`, `WER = 6.67%` GNU Radio; `STOI = 0.9589`, `SNR = 7.45 dB` HW-Emulated vs `8.33%` WER / `0.9600` STOI Emona). In `mod_48k.wav`, instead of amplitude pulsing, you hear a constant-loudness `2.5 kHz` carrier warbling smoothly (`±500 Hz` scaled) in pitch with the speaker's voice. Because Emona hardware ZCD chains are sensitive to comparator threshold offsets (`hw_fm_nbfm_raw.csv`), hardware wiring requires careful pulse width & LPF placement.

- **GitHub Audio & Flowgraphs:** [Math demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link4_fm_vco_zcd_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link4_fm_vco_zcd_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link4_fm_vco_zcd_mod.wav) | [.grc](https://github.com/lily1c/speech-modulation-asr/blob/main/gnuradio/link4_fm_vco_zcd.grc) · [GR demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link4_fm_vco_zcd_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link4_fm_vco_zcd_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link4_fm_vco_zcd_mod.wav) | [HW demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link4_fm_vco_zcd_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/link4_fm_vco_zcd_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated/link4_fm_vco_zcd_mod.wav)

**Link 5: Binary FSK over 6 kHz μ-Law Speech (Exp. 16)**

Unlike the legacy PRBS-only `.grc` flowgraph that could not play speech, the rebuilt ITU-T G.711 `6 kHz` 8-bit `μ-law` (`48 kbps`) pipeline plays full speech end-to-end. In `mod_48k.wav`, you hear sharp rapid switching between `4.8 kHz` and `9.6 kHz` tones encoding speech bits. Mathematical hits `0.000%` BER (`WER = 2.22%`, `STOI = 0.9650`), GNU Radio hits `0.395%` BER (`WER = 11.11%`, `STOI = 0.7491`), and `-6 dB` HW-Emulated hits `0.410%` BER (`5,902 / 1,439,720` bits, matching reported Emona `0.410%` BER / `12.22%` WER). Occasional bit flips cause soft `μ-law` LSB/MSB clicks and slight verb slips (`returned -> returns`).

- **GitHub Audio & Flowgraphs:** [Math demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link5_fsk_bfsk_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link5_fsk_bfsk_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link5_fsk_bfsk_mod.wav) | [.grc](https://github.com/lily1c/speech-modulation-asr/blob/main/gnuradio/link5_fsk_bfsk.grc) · [GR demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link5_fsk_bfsk_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link5_fsk_bfsk_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link5_fsk_bfsk_mod.wav) | [HW demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link5_fsk_bfsk_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/link5_fsk_bfsk_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated/link5_fsk_bfsk_mod.wav)

**Link 6: Coherent BPSK Digital Cliff (Exp. 17)**

Operates across the classic digital cliff threshold under `45°` LO phase error (`-3.01 dB` penalty) and noise (`σ = 0.65`). `mod_48k.wav` sounds like a `9.6 kHz` tone clicking rapidly on `180°` phase reversals buried in static. Because uncoded `μ-law` MSBs carry large step weights, `0.752%` BER (Math), `2.503%` BER (GNU Radio), and `2.481%` BER (`2.480%` Emona HW) produce loud rail-to-rail impulse pops that break pitch tracking (`F0 RMSE = N/A`) and collapse Whisper ASR (`44.44%`, `53.33%`, and `55.56%` reported / `42.22%` HW-emulated).

- **GitHub Audio & Flowgraphs:** [Math demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/demodulated/link6_psk_bpsk_cliff_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated_audible_48k/link6_psk_bpsk_cliff_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/mathematical/modulated/link6_psk_bpsk_cliff_mod.wav) | [.grc](https://github.com/lily1c/speech-modulation-asr/blob/main/gnuradio/link6_psk_bpsk_cliff.grc) · [GR demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/demodulated/link6_psk_bpsk_cliff_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated_audible_48k/link6_psk_bpsk_cliff_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/software_gnuradio/modulated/link6_psk_bpsk_cliff_mod.wav) | [HW demod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/demodulated/link6_psk_bpsk_cliff_demod.wav) · [10x mod](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/link6_psk_bpsk_cliff_mod_audible_10x.wav) · [480k RF](https://github.com/lily1c/speech-modulation-asr/blob/main/recordings/comparison_30s/hardware_calibrated/modulated/link6_psk_bpsk_cliff_mod.wav)


### Table 6. Recording Bandwidth Sweep (65 Clips)
| Profile Label | LPF Cutoff | Clips | WER (%) | CER (%) | Mean STOI | F0 RMSE |
|---|---:|---:|---:|---:|---:|---:|
| Narrowband (3.4 kHz) | 3400 Hz | 65 | 7.13% | 3.52% | 0.9929 | 1.59 Hz |
| Wideband (7.0 kHz) | 7000 Hz | 65 | 6.56% | 3.66% | 1.0000 | 1.18 Hz |
| Fullband (11.5 kHz) | 11500 Hz | 65 | 8.60% | 5.21% | 1.0000 | 0.00 Hz |

---

## Ⅴ. Conclusions
All three comparison tiers confirm the core physical trade-off of EGR-4164: Coherent DSB-SC and Narrowband FM sustain high ASR intelligibility and pitch accuracy, Overmodulated AM fails under zero-carrier diode rectification, and digital µ-law links perform sharply until BER crosses the regenerative cliff in BPSK.

---

## References
1. M. Shah et al., "Speech Robust Bench: A robustness benchmark for speech recognition," *ICLR*, 2025.
2. I. Tsiamas et al., "Speech is more than words: Do speech-to-text translation systems leverage prosody?" *WMT*, 2024.
3. H. Xie et al., "Is prosody lost in translation? Fine-grained cross-lingual prosody similarity across languages," *arXiv:2608.27848*, 2026.
4. V. Panayotov et al., "LibriSpeech: An ASR corpus based on public domain audio books," *IEEE ICASSP*, 2015.
5. A. Conneau et al., "FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech," *IEEE SLT*, 2022.
6. G. Chen, *EGR-4164 Communication Systems Lecture Notes (Ch. 4 & Ch. 6)*, MVNU, 2026.
7. Emona Instruments, *ETT-101/C Experiment Manual (Exps. 4, 5, 6, 7, 10, 16, 17)*, 2008.
8. J. Hoydis et al., "Sionna: An open-source library for next-generation physical layer research," *arXiv:2203.11854*, 2022–2025.
9. C. H. Taal et al., "An algorithm for intelligibility prediction of time–frequency weighted noisy speech," *IEEE TASLP*, vol. 19, no. 7, pp. 2125–2136, Sept. 2011.
10. M. Mauch and S. Dixon, "PYIN: A fundamental frequency estimator using probabilistic threshold distributions," *IEEE ICASSP*, 2014.
11. A. Radford et al., "Robust speech recognition via large-scale weak supervision," *ICML*, 2023.
12. ITU-T G.711, *Pulse Code Modulation (PCM) of Voice Frequencies*, 1988.
13. ITU-R BS.1387-2, *Method for Objective Measurements of Perceived Audio Quality (PEAQ)*, May 2023.
