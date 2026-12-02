# Emona ETT-101/C Offline Bench Wiring & Recording Guide

Use this guide when testing the finalized **6 modulation conditions** on the lab's **Emona ETT-101 / ETT-101C** trainer **without your personal laptop physically wired to the board**.

> **Safety & Grounding First:** Before patching, verify the actual lab manual pinouts, probe attenuation (`1×` vs. `10×`), and ground reference with your instructor/lab technician. Probe ground clips can be earth-referenced—never defeat protective grounding, and always inspect signal levels on the oscilloscope before feeding any external recorder or lab PC audio input.

---

## 1. Feeding Speech In & Capturing Audio Separately (No Laptop Attached)

### Playing the Speech Stimulus into the Trainer
1. Copy `data/master/master_corpus.wav` (or individual clips from `data/master/clean/*.wav`) onto a **lab PC**, **phone/tablet**, or **standalone WAV player** (set volume so `BUFFER OUT` measures **~2.0 Vpp** with no flat-top clipping on the scope).
2. Connect the playback device's **3.5 mm headphone/line output** (via a 3.5 mm-to-BNC/2 mm banana patch adapter) to **`BUFFER IN`** on the Emona trainer.
   - Start with `BUFFER` gain low, play the 2-second `1 kHz` calibration tone at the start of `master_corpus.wav`, and watch `BUFFER OUT` on Scope Channel 1 until peak-to-peak amplitude is clean (~2.0 Vpp, within Emona's linear input range).
3. **Important for `master_corpus.wav`:** Do **not** clip the start or end sync chirps—let the entire track play from start to finish so `scripts/3_play_and_record_harness.py` can align and slice all 65 clips automatically later.

### Capturing Demodulated Speech & Scope Data Separately
Pick whichever capture path is available at your bench:
- **Option 1 — Lab Desktop PC Line-In / USB Audio Interface (Best):** Route the trainer's final **`TUNEABLE LPF OUT`** (through an attenuator/pad or `BUFFER` if level exceeds line-in rating) into the lab PC's Line-In / USB audio interface. Record **mono uncompressed PCM16 WAV at 24,000 Hz** (e.g., via Audacity or QuickTime/WavePad exported as 24 kHz mono WAV). Transfer the WAV to your laptop via USB drive/cloud.
- **Option 2 — Handheld Digital Audio Recorder (Zoom/Tascam/etc.):** Connect `TUNEABLE LPF OUT` (verify line-level attenuation first!) to the recorder's **Line-In** (avoid sensitive Mic-In unless padded down), record WAV at 24 kHz (or 48 kHz mono and downsample later), and copy the WAV to your laptop.
- **Option 3 — Oscilloscope Long-Waveform Export + Photos (Backup):** If audio line capture isn't possible for a condition (especially digital FSK/BPSK), save **scope screenshots** (carrier, envelope, recovered baseband) and export **CSV/WAV time-domain waveforms** to a USB thumb drive if your Tektronix scope supports deep-memory export.

---

## 2. Bench Wiring by Condition (Finalized 6-Condition Scope)

### Condition 1: `hw_am_normal` — Normal AM (`m ≈ 0.70`, Emona Exps. 4 & 6)
- **Modulator (Exp. 4):**
  1. `Speech Source` → `BUFFER IN`; `BUFFER OUT` → **`ADDER` Input A**.
  2. `VARIABLE DCV` → **`ADDER` Input B** (adjust DC offset + `BUFFER` gain).
  3. `ADDER OUT` → **`MULTIPLIER` Input X** (DC-coupled).
  4. `Master Signals 100 kHz SINE` → **`MULTIPLIER` Input Y**.
  5. Monitor `MULTIPLIER OUT` on **Scope Ch. 1** and tune until the envelope peaks $P$ and troughs $Q$ satisfy:
     $$m = \frac{P - Q}{P + Q} \approx 0.70$$
- **Demodulator (Exp. 6):**
  1. `MULTIPLIER OUT` (AM RF signal) → **`RECTIFIER` IN** (Diode / Utilities Rectifier).
  2. `RECTIFIER OUT` → **`RC LPF`** (or directly to **`TUNEABLE LPF`**, cutoff ~`4.2–4.5 kHz`) → **Scope Ch. 2** & **Audio Capture**.

### Condition 2: `hw_am_overmod` — Overmodulated AM (`m > 1.1`, Emona Exps. 4 & 6)
- **Same wiring as Condition 1.**
- **Adjustment:** Decrease `VARIABLE DCV` (and/or increase `BUFFER` speech gain) while watching `MULTIPLIER OUT` on Scope Ch. 1 until the envelope **pinches off at zero** (phase inversion on peaks, $m > 1.1$, target ~$1.35$).
- Capture both the **pinched-off RF scope trace** and the **recovered `TUNEABLE LPF OUT` audio**.

### Condition 3: `hw_dsbsc_phase60` — DSB-SC with Phase Offset (Emona Exps. 5 & 7)
- **Modulator (Exp. 5):**
  1. `BUFFER OUT` (zero DC offset!) → **`MULTIPLIER #1` Input X** (DC-coupled).
  2. `Master Signals 100 kHz SINE` → **`MULTIPLIER #1` Input Y**.
  3. Monitor `MULTIPLIER #1 OUT` on **Scope Ch. 1** (verify classic "figure-8" DSB-SC zero-crossing phase reversals).
- **Coherent Demodulator + Phase Offset (Exp. 7):**
  1. Split `Master Signals 100 kHz SINE` → **`PHASE SHIFTER` IN**.
  2. `PHASE SHIFTER OUT` → **`MULTIPLIER #2` Input Y** (local oscillator).
  3. `MULTIPLIER #1 OUT` → **`MULTIPLIER #2` Input X**.
  4. `MULTIPLIER #2 OUT` → **`TUNEABLE LPF`** (~`4.2–4.5 kHz`) → **Scope Ch. 2** & **Audio Capture**.
  5. **Control check:** Adjust `PHASE SHIFTER` for **maximum recovered audio (`Δφ = 0°`)** first, then rotate `PHASE SHIFTER` to **`Δφ ≈ 60°`** (half-amplitude `cos(60°) = 0.5`) and record that condition.

### Condition 4: `hw_fm_nbfm` — Narrowband FM (VCO + Zero-Crossing Detector, Emona Exp. 10)
- **Modulator:**
  1. `BUFFER OUT` → **`VCO` IN** (set Range to `LO` or per Lab 10, adjust `GAIN` so deviation $\Delta f$ stays clean without VCO saturation).
  2. Monitor `VCO SINE OUT` on **Scope Ch. 1** (constant envelope amplitude).
- **Demodulator (Exp. 10 Pulse-Counting ZCD):**
  1. `VCO SINE OUT` → **`UTILITIES COMPARATOR` IN** (hard-limits FM sine into square wave).
  2. `COMPARATOR OUT` → **`TWIN PULSE GENERATOR` CLK** (set pulse width ≈ `12 μs` per Lab 10).
  3. `TWIN PULSE Q1 OUT` → **`TUNEABLE LPF`** (~`4.5 kHz`) → **Scope Ch. 2** & **Audio Capture**.
  4. *(Optional channel noise test: route `VCO SINE OUT` + `NOISE GENERATOR` through `ADDER` before `COMPARATOR` and log noise setting).*

### Condition 5: `hw_fsk_bfsk` — Binary FSK (Emona Exp. 16)
> **Note:** As documented in `docs/hardware_notes.md`, the ETT-101/C uses a `2 kHz` / `8 kHz` digital clock (`SEQUENCE GENERATOR`) rather than a built-in live 64 kbps speech codec. Unless you have an external PCM encoder/decoder, test **Exp. 16** using the trainer's `SEQUENCE GENERATOR` (or low-bitrate test bitstream) and record **scope traces, BER/eye behavior, and module settings** separately from analog speech WAVs.
- **Modulator (Exp. 16):**
  1. `SEQUENCE GENERATOR` (`DATA` out; `SYNC` → Scope Ext Trigger) → **`VCO` IN** (or `SWITCH` toggling between two `Master Signals` frequencies $f_{\text{mark}}, f_{\text{space}}$).
- **Channel & Demodulator:**
  1. Optional channel noise: `FSK OUT` + `NOISE GENERATOR` → **`ADDER`**.
  2. `ADDER OUT` → selective **`TUNEABLE LPF`** (passes one tone) → **`RECTIFIER`** → **`RC LPF`** (envelope detector) → **`COMPARATOR`** → recovered bitstream on **Scope Ch. 2**.

### Condition 6: `hw_psk_cliff` — BPSK / QPSK & Channel Noise Threshold (Emona Exp. 17)
> **Note:** Full QPSK requires the optional **`ETT-101-20`** expansion board. On the base ETT-101/C board, run **Exp. 17 (BPSK)** as the hardware digital PSK link.
- **Modulator (Exp. 17):**
  1. `SEQUENCE GENERATOR` (`DATA` conditioned to bipolar $\pm\text{V}$ via `ADDER`/offset) → **`MULTIPLIER #1` Input X**.
  2. `Master Signals 100 kHz SINE` → **`MULTIPLIER #1` Input Y** (`SYNC` → Scope Trigger).
- **Noisy Channel & Coherent Demodulator:**
  1. `MULTIPLIER #1 OUT` + `NOISE GENERATOR` (`-20 dB`, `-6 dB`, `0 dB`) → **`ADDER` (Channel)**.
  2. `ADDER OUT` → **`BPF`** (or front-end filter) → **`MULTIPLIER #2` Input X** (with coherent `100 kHz SINE` on Input Y) → **`TUNEABLE LPF`** → **`COMPARATOR`** → recovered bits on **Scope Ch. 2**.

---

## 3. What to Record at the Bench (`experiments/bench_run_log.csv`)

For every condition you run on the Emona board, fill out one row in `experiments/bench_run_log.csv` (and save scope photos on your phone/USB with matching filenames):

1. **Condition & Origin:** e.g., `hw_am_normal`, `hardware_emona_ett101c`, Emona Exp. number, date.
2. **Input Calibration:** Playback source (`phone` / `lab_pc`), `BUFFER OUT` peak-to-peak voltage (`Vpp_in`), check that calibration tone did not clip.
3. **Link Settings:**
   - AM: carrier freq (`100 kHz`), `P`, `Q`, computed modulation index `m = (P - Q)/(P + Q)`.
   - DSB-SC: carrier freq (`100 kHz`), `PHASE SHIFTER` angle (`0°` or `60°`).
   - FM: `VCO` center freq & range (`LO`/`HI`), `TWIN PULSE` width (`12 μs`), LPF cutoff (`4.5 kHz`).
   - FSK / BPSK: clock rate (`2 kHz`/`8 kHz`), tone frequencies or carrier, `NOISE GENERATOR` setting (`off`, `-20 dB`, `-6 dB`, `0 dB`), whether `ETT-101-20` board was present.
4. **Output & Capture Details:** Recovered `Vpp_out`, capture device, sample rate (`24000 Hz` mono WAV), saved WAV filename, scope photo filenames, and any distortion/glitches observed.

---

## 4. Importing Bench Recordings Back on Your Laptop

Once you bring your recorded WAVs back to your laptop:

```bash
# 1. Align and slice each captured 7-minute WAV using the coded start/end sync cues:
python3 scripts/3_play_and_record_harness.py \
  --manifest data/master/master_manifest.json \
  --condition hw_am_normal \
  --capture-wav /path/to/your_captured_hw_am_normal.wav

# 2. Transcribe with the same fixed model (faster-whisper-small.en):
python3 scripts/4_evaluate_local_whisper.py \
  --manifest data/master/master_manifest.json \
  --mode capture \
  --capture-dir recordings/hw_am_normal \
  --condition hw_am_normal \
  --output-dir results/hw_am_normal

# 3. Compute hardware WER, CER, STOI, F0 RMSE, and PSD plots:
python3 scripts/weeks4_5/6_analyze_metrics_and_plots.py \
  --rec-base recordings \
  --results-dir results \
  --out-dir analysis_outputs_hw
```
