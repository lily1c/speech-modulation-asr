# GNU Radio Companion Emona Trainer Flowgraphs (Links 1–6)

Six interactive **GNU Radio Companion (`3.10.12.0`)** flowgraphs replicating each **Emona ETT-101/C** link visually with wired blocks, live parameter sliders, virtual oscilloscope (`QT GUI Time Sink`), spectrum analyzer (`QT GUI Frequency Sink`), and speaker playback (`Audio Sink` for speech Links 1–4).

## Flowgraphs

| File | Emona Exp | What It Demonstrates | Live Sliders |
|---|---|---|---|
| [`link1_am_normal.grc`](link1_am_normal.grc) | Exp 4 & 6 | `100 kHz` Normal AM (`m = 0.70`, `VDC = 1.0`) + half-wave diode rectifier & `4.5 kHz` LPF | `Speech Gain (m)`, `Carrier DC Offset (VDC)`, `Channel Noise` |
| [`link2_am_overmod.grc`](link2_am_overmod.grc) | Exp 4 & 6 | Overmodulated AM (`VDC = 0.0`, `m = 1.35`) showing carrier pinch-off & diode clipping | `Speech Gain (m)`, `Carrier DC Offset (VDC)`, `Channel Noise` |
| [`link3_dsbsc_coherent.grc`](link3_dsbsc_coherent.grc) | Exp 5 & 7 | `100 kHz` Coherent DSB-SC product detector with adjustable LO phase error | `LO Phase Error (deg)`, `Channel Noise` |
| [`link4_fm_vco_zcd.grc`](link4_fm_vco_zcd.grc) | Exp 10 | FM `VCO` $\rightarrow$ Comparator limiter $\rightarrow$ `12.5 µs` ZCD pulse generator $\rightarrow$ `4.5 kHz` LPF | `VCO Deviation (Hz/V)`, `VCO Rest Freq (Hz)`, `Channel Noise` |
| [`link5_fsk_bfsk.grc`](link5_fsk_bfsk.grc) | Exp 16 | `2 kbps` 31-bit PRBS $\rightarrow$ VCO FSK (`8/15 kHz`) $\rightarrow$ Tuneable LPF (ASK) $\rightarrow$ Rectifier + LPF $\rightarrow$ Comparator | `Channel Noise`, `Tuneable LPF Cutoff (Hz)`, `Comparator Threshold (VDC)` |
| [`link6_psk_bpsk_cliff.grc`](link6_psk_bpsk_cliff.grc) | Exp 17 | Bipolar `2 kbps` PRBS $\times$ `24 kHz` BPSK + Noise Cliff $\rightarrow$ BPF $\rightarrow$ Coherent Detector $\rightarrow$ Comparator | `RX Phase Shifter (deg)`, `Channel Noise (Cliff Test)` |

## How to Open & Run

Run any of the 6 flowgraphs in GNU Radio Companion from the repository root (or any Terminal directory using the full path):

```bash
# Link 1: Normal AM (Exp 4 & 6)
gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link1_am_normal.grc

# Link 2: Overmodulated AM / Pinch-Off (Exp 4 & 6)
gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link2_am_overmod.grc

# Link 3: Coherent DSB-SC (Exp 5 & 7)
gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link3_dsbsc_coherent.grc

# Link 4: FM VCO + ZCD One-Shot (Exp 10)
gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link4_fm_vco_zcd.grc

# Link 5: Binary FSK (Exp 16)
gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link5_fsk_bfsk.grc

# Link 6: BPSK Noise Cliff (Exp 17)
gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link6_psk_bpsk_cliff.grc

# Or launch all 6 flowgraphs at once as tabs:
gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link*.grc
```

Press the **Execute (`▶`)** button in the GNU Radio Companion toolbar to launch the live virtual oscilloscope, spectrum plot, sliders, and speech audio output.
