# GNU Radio Companion Emona Trainer Flowgraphs (Links 1–6)

Six interactive **GNU Radio Companion (`3.10.12.0`)** flowgraphs replicating each **Emona ETT-101/C** link visually at **`480 kHz` intermediate RF** / **`48 kHz` audio playback** (resampling the `24 kHz` 30 s speech stimulus `master_0_30s_24k_norm.wav`) with live parameter sliders, virtual oscilloscope (`QT GUI Time Sink`), spectrum analyzer (`QT GUI Frequency Sink`), and live speech playback (`Audio Sink` across **all 6 links**).

## Flowgraphs

| File | Emona Exp | What It Implements | Live Sliders / Key Parameters |
|---|---|---|---|
| [`link1_am_normal.grc`](link1_am_normal.grc) | Exps. 4 & 6 | `100 kHz` Normal AM (`m = 0.70`, `VDC = 1.0`) + `Abs`/`Add` half-wave envelope rectifier, `4.5 kHz` Hamming LPF & `1,024`-tap `DC Blocker` | `Speech Gain (m)`, `Carrier DC Offset (VDC)`, `Channel Noise` (`0.02`) |
| [`link2_am_overmod.grc`](link2_am_overmod.grc) | Exps. 4 & 6 | Overmodulated AM (`VDC = 0.0`, speech gain `1.35`) showing carrier pinch-off (`Q = 0 V`), `180°` phase reversals & `\|m(t)\|` diode fold distortion | `Speech Gain (m)`, `Carrier DC Offset (VDC)`, `Channel Noise` (`0.02`) |
| [`link3_dsbsc_coherent.grc`](link3_dsbsc_coherent.grc) | Exps. 5 & 7 | `100 kHz` suppressed-carrier DSB-SC + coherent `100 kHz` LO product detector (`amplitude 2`) & `4.5 kHz` Hamming LPF | `LO Phase Error (deg)` (`0°–90°`), `Channel Noise` (`0.02`) |
| [`link4_fm_vco_zcd.grc`](link4_fm_vco_zcd.grc) | Exp. 10 | FM `VCO` (`25 kHz`, `±5 kHz` deviation) → zero `Threshold` limiter → 6-sample (`12.5 µs`) `Delay` + `Xor` ZCD pulse averaging → `4.5 kHz` LPF + `DC Blocker` | `VCO Deviation (Hz/V)` (`5k`), `VCO Rest Freq (Hz)` (`25k`), `Channel Noise` (`0.01`) |
| [`link5_fsk_bfsk.grc`](link5_fsk_bfsk.grc) | Exp. 16 | Live `24 kHz → 6 kHz` G.711-style 8-bit `μ-law` speech (`6,000 samples/s × 8 bits = 48 kbit/s`) → `VCO` BFSK (`48/96 kHz`) → `76–116 kHz` Hamming BPF → `Abs` + `48 kHz` LPF + `0.32` slicer → `Skip Head (80)` / `Keep 1 in N (10)` → `ulaw_decode_bs` → `Audio Sink` | `Noise` (`0.25`), `BFSK Tones` (`48/96 kHz`), `48 kbit/s` (`10 sps @ 480 kHz`) |
| [`link6_psk_bpsk_cliff.grc`](link6_psk_bpsk_cliff.grc) | Exp. 17 | Live `6 kHz` G.711-style 8-bit `μ-law` (`48 kbit/s`) → polar `2b − 1` × `96 kHz` BPSK → `48–144 kHz` BPF → group-delay-compensated coherent `96 kHz` LO (`rx_phase + Δφ`) → `48 kHz` LPF + `0` slicer → `Skip Head (80)` / `Keep 1 in N (10)` → `ulaw_decode_bs` → `Audio Sink` | `RX Phase Error` (`phase_deg = 45°`), `Channel Noise` (`0.65` cliff threshold) |

## How to Open & Run

Run interactively from the repository root in `radioconda`:

```bash
gnuradio-companion gnuradio/link1_am_normal.grc
# Or launch all 6 flowgraphs as tabs:
gnuradio-companion gnuradio/link*.grc
```

Press **Execute (`▶`)** in GNU Radio Companion for the live QT oscilloscope, spectrum analyzer, sliders, and `48 kHz` recovered speech output.

To run the six GNU Radio block chains headlessly on the `0:00–0:30` stimulus and log bit-error telemetry (`results/comparison_30s/gnuradio_telemetry.json`):

```bash
~/radioconda/bin/python scripts/compare_30s/run_gnuradio_6links.py
```

The headless Python runner constructs its own GNU Radio block chains; it does not execute the interactive `.grc` files. Before running a `.grc` file, update its WAV File Source to your local `recordings/comparison_30s/stimulus/master_0_30s_24k_norm.wav`. For zero-bias Link 2, `1.35` is a speech-gain setting; `(P-Q)/(P+Q)` yields 1 at `Q=0` and does not establish a larger modulation depth.
