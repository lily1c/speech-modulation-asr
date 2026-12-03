# Emona ETT-101/C Hardware Lab Log: Links 1 & 2 (AM Modulation & Envelope Demodulation)

- **Equipment:** Emona Telecoms-Trainer 101 (`ETT-101/C`) + Tektronix 2 Series Mixed Signal Oscilloscope
- **Manual Reference:** Emona Experiment 4 (Amplitude Modulation, Fig. 5) & Experiment 6 (AM Demodulation, Fig. 4)
- **Stimulus Used:** `data/master/master_corpus.wav` (`0:00–0:30` segment, acoustic speech input via `SPEECH OUT`)
- **Capture Format:** `30 s` video/audio capture per link at identical mic distance and playback volume (videos to be uploaded later; note: if headphones silenced room audio in the initial takes, verify audio tracks first—if audio is present, extract `24 kHz` mono WAV via `afconvert` and slice the `5.64–27.84 s` utterances directly rather than `3_play_and_record_harness.py`, which requires the full 7.21-min track's end sync cue)

---

## 1. Shared Physical Patch-Cord Wiring (Link 1 & Link 2)

- **Module Switch Settings:** Top-Left `MULTIPLIER` → `X` toggle = **AC (down)**; `Y` toggle = **DC (up)**.
- **Patch-Cord Connections:**
  1. `SPEECH OUT` → `ADDER` Input `A`
  2. `VARIABLE DCV (VDC)` → `ADDER` Input `B`
  3. `ADDER (GA + gB)` → Top-Left `MULTIPLIER` Input `Y`
  4. `MASTER SIGNALS 100 kHz SINE` → Top-Left `MULTIPLIER` Input `X`
  5. Top-Left `MULTIPLIER kXY` → `UTILITIES DIODE & RC LPF (IN)`
- **Oscilloscope Connections & Scale Settings:**
  - **Channel 1 (Yellow — Demodulated Baseband Speech):** `UTILITIES DIODE & RC LPF (OUT)`, AC coupling, `1 V/div`
  - **Channel 2 (Blue — Modulated 100 kHz AM RF Carrier):** Top-Left `MULTIPLIER kXY`, AC coupling, `5 V/div` (Link 1) / `2 V/div` or `5 V/div` unclipped (Link 2)
  - **Horizontal Timebase:** `4 ms/div`

---

## 2. Knob Settings & Oscilloscope Calculations

### Link 1: Normal AM (`hw_am_normal`, Unclipped Envelope)
- **Knob Settings:**
  - `ADDER` Top Knob (`G`, Speech A Gain): ~2 o'clock (clockwise)
  - `ADDER` Bottom Knob (`g`, DC Carrier B Gain): ~12 o'clock
  - `VARIABLE DCV (VDC)`: Adjusted clockwise until a continuous, unpinched carrier envelope appeared on Ch. 2 ($Q > 0$).
- **Tektronix Readings & Math (Reference Photo: `image_5r3IvS.png`):**
  - **Ch. 2 Maximum Envelope ($P$):** `7.200 Vpp` (Tektronix `Meas 4` = `1.44` vertical divisions at `5 V/div`)
  - **Ch. 2 Minimum Waist ($Q$):** $\approx 0.52\text{ div} \times 5\text{ V/div} = \mathbf{2.600\text{ Vpp}}$
  - **Modulation Index ($m$):**
    $$m = \frac{P - Q}{P + Q} = \frac{7.200 - 2.600}{7.200 + 2.600} = \frac{4.600}{9.800} = 0.4694 \approx \mathbf{0.47}$$
  - **Carrier Power Efficiency ($\eta$):**
    $$\eta = \frac{m^2}{2 + m^2} = \frac{(0.47)^2}{2 + (0.47)^2} = \frac{0.2209}{2.2209} \approx \mathbf{9.95\%}$$
    *(~90.05% of RF power remains in the unmodulated carrier for non-coherent envelope recovery.)*
  - **Ch. 1 Recovered Speech Output:** `1.000 Vpp` (Tektronix `Meas 1`, smooth and unclipped).
  - *Earlier calibration verification (`image_nbf2E6.png`):* $P = 3.2\text{ div}, Q = 0.7\text{ div} \implies m = \frac{3.2 - 0.7}{3.2 + 0.7} \approx 0.64$, confirming stable linear AM across $0.47 \le m \le 0.64$.

### Link 2: Overmodulated AM (`hw_am_overmod`, Envelope Pinch-Off & Clipping)
- **Knob Settings (same patch cords):**
  - `VARIABLE DCV (VDC)`: Fully counter-clockwise (`0 V`)
  - `ADDER` Bottom Knob (`g`, DC Carrier Gain): Fully counter-clockwise
  - `ADDER` Top Knob (`G`, Speech A Gain): Fully clockwise ($m_p > A$)
- **Tektronix Readings & Math (Reference Photo: `image_GsV_3P.png`):**
  - **Ch. 2 Maximum Burst ($P$):** `1.520 Vpp` during active speech peaks
  - **Ch. 2 Minimum Waist ($Q$):** `0.000 Vpp` (carrier pinches completely shut to flat `0 V` gaps between bursts, producing $180^\circ$ phase reversals)
  - **Modulation Index ($m$):** Strictly **$m > 1.1$** (the pinch-off boundary gives $\frac{1.52 - 0}{1.52 + 0} = 1.00$, and sustained flat zero-volt intervals where $A + m(t) < 0$ confirm severe overmodulation)
  - **Ch. 1 Recovered Speech Output:** `1.500 Vpp` with visible flat-bottom rectification/clipping from the diode envelope detector tracking $|A + m(t)|$ instead of $A + m(t)$ (Emona Lab 6, p. 6-2).

---

## 3. Summary Measurement Table

| Link | Condition | Manual Exp. | Ch. 2 $P$ (Vpp) | Ch. 2 $Q$ (Vpp) | Mod. Index $m$ | Carrier Eff. $\eta$ | Ch. 1 Output (Vpp) | Envelope / Waveform Behavior | Capture |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| **Link 1** | `hw_am_normal` | Exps. 4 & 6 | `7.200 V` | `~2.600 V` | `0.47` *(cal. `0.64`)* | `9.95%` | `1.000 V` | Continuous carrier; smooth unclipped baseband | 30 s video/audio (`0:00–0:30`) |
| **Link 2** | `hw_am_overmod` | Exps. 4 & 6 | `1.520 V` | `0.000 V` | `> 1.1` (pinch-off) | N/A (clipped) | `1.500 V` | Carrier pinches to `0 V`; flat-bottom diode clipping | 30 s video/audio (`0:00–0:30`) |
| **Link 3** | `hw_dsbsc_phase60` | Exps. 5 & 7 | Pending | Pending | Pending | Pending | Pending | Pending bench run | Pending |
| **Link 4** | `hw_fm_nbfm` | Exp. 10 | Pending | Pending | Pending | Pending | Pending | Pending bench run | Pending |
| **Link 5** | `hw_fsk_bfsk` | Exp. 16 | Pending | Pending | Pending | Pending | Pending | Pending bench run | Pending |
| **Link 6** | `hw_psk_cliff` | Exp. 17 | Pending | Pending | Pending | Pending | Pending | Pending bench run | Pending |
