# Speech Recovery Across Modulation Links

An experimental project on how communications links affect recovered speech, prosodic structure, and automatic speech recognition (ASR). It combines mathematical pre-flight simulations, physical **Emona ETT-101/C** + **Tektronix MSO24** oscilloscope hardware measurements, interactive **GNU Radio Companion** flowgraphs, a fixed local speech-to-text model (`faster-whisper-small.en`), and reproducible analysis across all **6 finalized modulation conditions**.

**Status:** Complete end-to-end results are checked into this repository across four layers:
1. **Software pre-flight modulation simulation:** `65` CC BY 4.0 clean clips × `6` simulated conditions (`390` WAVs), `7` `faster-whisper-small.en` transcript files, and summary CSVs/figures (`fig1`–`fig3`, plus `fig7` bandwidth sweep).
2. **Physical Emona ETT-101/C + Tektronix MSO24 hardware bench testing:** Verified Links 1–6 bench measurements ([hardware_testing/hardware_measurements_table.csv](hardware_testing/hardware_measurements_table.csv)), simulation comparison ([hardware_testing/hardware_vs_simulation_comparison.md](hardware_testing/hardware_vs_simulation_comparison.md)), `hw_dsbsc_locked` end-to-end RF-to-ASR evaluation (`1.79% WER`, `STOI = 0.8492`), and hardware plots (`fig4`–`fig6`, `hw_trace_link*.png`).
3. **Interactive GNU Radio flowgraphs:** All 6 Emona links implemented in GNU Radio Companion (`3.10.12.0`) under [`gnuradio/`](gnuradio/README.md).
4. **Final Presentation & Follow-On Neural Receiver:** 35-slide deck with speaker notes in [`presentation/Speech_Modulation_ASR_Final_Deck.pptx`](presentation/Speech_Modulation_ASR_Final_Deck.pptx), Colab training notebook [`RF.ipynb`](RF.ipynb), and the follow-on physics-informed neural demodulator repository [`lily1c/rf-neural-receiver`](https://github.com/lily1c/rf-neural-receiver).

The original [project proposal](docs/proposals/Speech_Recovery_Modulation_Proposal-v4.pdf) describes the initial semester plan; the active condition scope has been finalized to the **6 modulation conditions** below.

## Research question

How do modulation method, link settings, physical hardware nonlinearities, and recording bandwidth affect recovered speech, transcription accuracy, and prosodic cues across the finalized **6-condition test set**?

- **Analog (4 conditions):** Normal AM ($m \approx 0.70$ sim; $m \approx 0.47$ measured speech), Overmodulated AM ($m > 1.1$ / $V_{\text{DC}} = 0\text{ V}$ carrier pinch-off), Coherent DSB-SC (phase offset $\Delta\phi = 60^\circ$ sim; $\Delta\phi = 0^\circ$ physical capture), and Narrowband FM ($\Delta f = 3.5\text{ kHz}$ / VCO + ZCD).
- **Digital (2 conditions):** Binary FSK (`sim_fsk_bfsk` in software; Emona Exp. 16 `2,083.3 bps` PRBS on bench, `0.34%` mismatch) and PSK/Digital Cliff (`sim_qpsk_cliff` `1.5%` BER in software; Emona Exp. 17 coherent phase cliff on bench, `7.37%` mismatch).

*(Unimplemented proposal candidates such as SSB and ASK were dropped from the active test scope.)*

Analog and digital systems use different paths. Digital speech must be encoded into bits before modulation and decoded back into audio before transcription. All software-only simulations in `simulation/` remain explicitly separated from physical Emona trainer measurements in `hardware_testing/`.

## What is checked in

- **Clean 65-utterance reference corpus (`data/master/clean/`, `data/master/master_manifest.json`, `experiments/master_manifest_v4.json`):** 50 LibriSpeech `test-clean` + 15 Google FLEURS `en_us` 24 kHz mono WAVs (all **CC BY 4.0**, with per-clip IDs, speaker IDs, source URLs, and portable repo-relative paths).
- **Pre-flight software modulation simulations (`simulation/simulate_emona_links.py`, `simulation/outputs/`):** 390 simulated WAVs across 6 conditions (`sim_am_normal`, `sim_am_overmod`, `sim_dsbsc_phase60`, `sim_fm_nbfm`, `sim_fsk_bfsk`, and `sim_qpsk_cliff`). See [simulation notes](simulation/README.md) for what each condition models and its caveats.
- **Physical hardware logs, scope comparison & evidence (`hardware_testing/`, `hardware_evidence/`):** Bench logs for Links 1–6 ([am_links_1_2_lab_log.md](hardware_testing/am_links_1_2_lab_log.md)), Tektronix `MSO24` quantitative measurements (`hardware_measurements_table.csv`), hardware-vs-simulation analysis (`hardware_vs_simulation_comparison.md`), and indexed oscilloscope/bench evidence folders under `hardware_evidence/`. Large raw oscilloscope CSV/WAV captures stay in local gitignored `recordings/` while summarized metrics, plots, and `results/hw_dsbsc_locked/` transcripts are committed.
- **Offline ASR transcripts (`results/`):** `8` `wer_results.json` directories (`clean_digital`, the `6` `sim_*` conditions, and physical `hw_dsbsc_locked`) evaluated with `faster-whisper-small.en` (`cpu`, `int8`, `temperature=0.0`).
- **Metrics & figures (`simulation/analysis_outputs/`):** `final_comparison_table.csv`, `bandwidth_sweep_summary.csv`, `fig1`–`fig7` (`fig1`–`fig3` simulation ASR/STOI/F0/PSD, `fig4`–`fig6` hardware scope traces, HW-vs-sim comparison, and Link 3 prosody, `fig7` bandwidth sweep), plus `hw_trace_link3.png`, `hw_trace_link4.png`, and `hw_trace_link5_6.png`.
- **GNU Radio flowgraphs (`gnuradio/`):** Six interactive GNU Radio Companion (`3.10.12.0`) `.grc` flowgraphs (`link1_am_normal.grc` through `link6_psk_bpsk_cliff.grc`) with live parameter sliders, virtual oscilloscope, spectrum analyzer, and audio sinks. See [`gnuradio/README.md`](gnuradio/README.md).
- **Final presentation (`presentation/`) & Colab notebook (`RF.ipynb`):** 35-slide deck ([`Speech_Modulation_ASR_Final_Deck.pptx`](presentation/Speech_Modulation_ASR_Final_Deck.pptx), `make_deck.py`, `generate_slide_plots.py`, and `assets/`) plus the Google Colab training launcher [`RF.ipynb`](RF.ipynb) for [`lily1c/rf-neural-receiver`](https://github.com/lily1c/rf-neural-receiver).
- **Offline Emona bench guide (`docs/emona_bench_wiring_guide.md`, `experiments/bench_run_log.csv`):** Step-by-step wiring, safety checks, standalone playback/capture options, and bench measurement log.

## Follow-on neural receiver repository

To extend this 6-link testbed beyond classical DSP demodulation, see the companion repository **[`lily1c/rf-neural-receiver`](https://github.com/lily1c/rf-neural-receiver)**:
- Synthesizes complex baseband `(I, Q)` pairs across all 6 modulation links (`96 kHz` RF $\leftrightarrow$ `24 kHz` speech) on speaker-disjoint splits of this repository's 65-clip corpus (`46` train / `7` val / `12` test).
- Trains a dual-head dilated 1D Temporal Convolutional Network (`RFNeuralRx`, trained on Google Colab T4 GPU and exported to ONNX) for **blind modulation classification** (`83.3%` held-out test accuracy) and **waveform recovery** (reaching `0.9054` STOI on uncalibrated phase-rotated DSB-SC vs. `0.8505` for fixed-phase classical DSP).

## Reproduce the pre-flight simulation, bandwidth sweep, & analysis

From the repository root (with `.venv` active and dependencies from `scripts/weeks4_5/requirements_analysis.txt` plus `faster-whisper` and `jiwer` installed):

```bash
# 1. Regenerate the 390 simulated WAVs from data/master/master_manifest.json (24 kHz mono)
python3 simulation/simulate_emona_links.py

# 2. (Optional) Re-run local faster-whisper transcription for a condition
python3 scripts/4_evaluate_local_whisper.py \
  --manifest data/master/master_manifest.json \
  --mode capture \
  --capture-dir simulation/outputs/sim_fsk_bfsk \
  --condition sim_fsk_bfsk \
  --output-dir results/sim_fsk_bfsk

# 3. Recompute WER/CER/STOI/F0/PSD metrics and regenerate CSV + figures
python3 scripts/weeks4_5/6_analyze_metrics_and_plots.py \
  --rec-base simulation/outputs \
  --results-dir results \
  --out-dir simulation/analysis_outputs

# 4. Run the recording bandwidth & sample-rate sweep (fig7)
python3 scripts/weeks4_5/5_bandwidth_sweep.py
```

Open any GNU Radio flowgraph locally in radioconda:
```bash
gnuradio-companion gnuradio/link4_fm_vco_zcd.grc
```

## Hardware & Week 1 start here

1. Read the [Emona bench wiring & recording guide](docs/emona_bench_wiring_guide.md) and [hardware notes](docs/hardware_notes.md) before connecting the Emona ETT-101/C trainer or oscilloscope.
2. Read the [Week 1 toolkit](scripts/README.md) for audio playback/capture alignment tools when importing recordings back into the repo.
3. Inspect verified bench measurements in [hardware_testing/hardware_vs_simulation_comparison.md](hardware_testing/hardware_vs_simulation_comparison.md) and [experiments/bench_run_log.csv](experiments/bench_run_log.csv).
4. Use **PicoScope 7 T&M in Demo mode** when practicing oscilloscope measurements without hardware connected. See [simulation notes](simulation/README.md).

## Project layout

```text
docs/                         Research design, bench wiring guide, and trainer notes
gnuradio/                     6 interactive GNU Radio Companion (.grc) flowgraphs (Links 1–6)
hardware_testing/             Physical Emona + MSO24 lab logs, CSVs, and HW-vs-sim comparison
hardware_evidence/            Indexed Emona lab folders and scope/wiring evidence (Links 1–6)
presentation/                 Final 35-slide deck (.pptx), speaker notes, plot scripts & assets
scripts/                      Week 1 corpus, FSK text modem, capture, and transcription tools
scripts/weeks4_5/             Offline bandwidth sweep and speech-analysis/plotting toolkit
src/                          Standard-library transcript evaluation utility (WER/CER)
tests/                        Automated unit tests using synthetic inputs
examples/                     Clearly labeled synthetic examples
experiments/                  Run templates, bench log CSV, and portable v4 corpus manifest
data/master/clean/            65 CC BY 4.0 clean 24 kHz reference WAVs + master_manifest.json
results/                      8 faster-whisper wer_results.json dirs (clean, 6 sim, hw_dsbsc_locked)
simulation/outputs/           390 software-simulated WAVs across 6 conditions
simulation/analysis_outputs/  Comparison CSVs and Figures 1–7 + hardware trace plots
recordings/                   Local raw oscilloscope CSVs/WAVs (ignored by git)
RF.ipynb                      Google Colab launcher notebook saved from neural training sprint
```

## Test the analysis code

Python 3.10 or newer is recommended for the offline unit tests (`3.9+` supported for analysis scripts). The WER scorer uses only the Python standard library and does not run a speech model or send audio to a service.

```bash
python3 -m unittest discover -s tests
python3 src/speech_eval.py examples/transcripts_example.csv
```

The `examples/transcripts_example.csv` values are synthetic. The [Week 1 toolkit](scripts/README.md) describes optional dependencies and any network or API use. The [Weeks 4–5 toolkit](scripts/weeks4_5/README.md) documents the offline analysis scripts and bandwidth sweep.

## Six-week framework

- **Week 1:** prepare and verify the corpus, audio interface, capture path, and transcription baseline.
- **Week 2:** build and document AM (normal & overmodulated) and DSB-SC paths.
- **Week 3:** investigate FM and digital FSK/PSK paths, subject to equipment and timing.
- **Weeks 4–5:** evaluate the completed conditions using WER, relevant signal measurements, STOI, and prosodic features where possible.
- **Week 6:** prepare the demonstration, presentation, and report using actual results.

Practical lab access may require collecting a small pilot earlier. See the [six-week work plan](docs/six_week_plan.md) and [experiment plan](docs/experiment_plan.md) for the detailed sequence and tests.

## References

- [LibriSpeech corpus and license (CC BY 4.0)](https://www.openslr.org/12)
- [Google FLEURS en_us dataset (CC BY 4.0)](https://huggingface.co/datasets/google/fleurs)
- [Speech Robust Bench, ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/605e02ae04cba1ebf6a08206299e76b9-Abstract-Conference.html)
- [Emona ETT-101/C equipment and options](https://www.emona-tims.com/emona-product/compact-experimenter/)
- [Follow-on RF Neural Receiver benchmark (`rf-neural-receiver`)](https://github.com/lily1c/rf-neural-receiver)
