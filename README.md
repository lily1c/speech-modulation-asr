# Speech Recovery Across Modulation Links

An experimental project on how communications links affect recovered speech and automatic speech recognition (ASR). It combines an Emona ETT-101/C trainer, oscilloscope measurements, a fixed speech-to-text model, and reproducible analysis of the results.

**Status:** project setup and Week 1 tooling. Hardware measurements, real transcripts, and experimental results have not yet been collected or verified in this repository.

The latest [project proposal](docs/proposals/Speech_Recovery_Modulation_Proposal-v4.pdf) contains the full research plan.

## Research question

How do modulation method, link settings, and recording bandwidth affect speech recovery, transcription accuracy, and selected prosodic cues? The planned comparison includes analog AM, DSB-SC, SSB, and FM, with digital FSK and QPSK where an end-to-end speech link is feasible. ASK is a possible additional condition.

Analog and digital systems use different paths. Digital speech must be encoded into bits before modulation and decoded back into audio before transcription. Any software-only simulation will be identified separately from a trainer measurement. The outcome of the comparison is an experimental question, not an assumed result.

## Start here

1. Read the [Week 1 toolkit](scripts/README.md) to prepare a corpus, verify playback and capture, and evaluate a baseline.
2. Review the [experiment plan](docs/experiment_plan.md) and [hardware notes](docs/hardware_notes.md) before connecting the trainer or oscilloscope.
3. Record actual setup details with the [run template](experiments/run_template.md).
4. Use the analysis example below to verify word-error-rate calculations with **synthetic** transcripts.

The v4 proposal uses 50 LibriSpeech test-clean utterances and 15 Google FLEURS en_us utterances. The exact clips and speaker-selection rules still need to be selected and documented. Original speech, audio captures, API credentials, and generated results are not included in this public repository by default. See [data/README.md](data/README.md).

## Initial simulation software

We will start with **PicoScope 7 T&M in Demo mode** to explore simulated oscilloscope signals and practise measurements on the MacBook. Its demo provides virtual scope inputs; it does not model the complete Emona modulation and speech-recovery chain. Python-based modulation simulations may be added separately later. The trainer connection and compatibility are not yet verified. See [simulation notes](simulation/README.md).

## Project layout

```text
docs/          Research design, measurements, and trainer notes
scripts/       Week 1 corpus, recording, capture, and transcription tools
scripts/weeks4_5/  Offline bandwidth and speech-analysis toolkit
src/           Transcript evaluation utility
tests/         Automated tests using synthetic inputs
examples/      Clearly labeled synthetic examples
experiments/   Templates for recording lab conditions and outcomes
data/          Instructions for local data storage; recordings are ignored
results/       Instructions for generated outputs; results are ignored
simulation/    Space for separately identified future simulations
```

## Test the analysis code

Python 3.10 or newer is required. The WER scorer uses only the Python standard library and does not run a speech model or send audio to a service.

```bash
python3 -m unittest discover -s tests
python3 src/speech_eval.py examples/transcripts_example.csv
```

The example values are synthetic. The scorer reports substitutions, deletions, insertions, and pooled word error rate by condition. The [Week 1 toolkit](scripts/README.md) describes its own optional dependencies and any network or API use. The [Weeks 4–5 toolkit](scripts/weeks4_5/README.md) contains the supplied offline-analysis scripts and its own setup notes.

## Six-week framework

- **Week 1:** prepare and verify the corpus, audio interface, capture path, and transcription baseline.
- **Week 2:** build and document AM and DSB-SC/SSB paths.
- **Week 3:** investigate FM and digital FSK/QPSK paths, subject to equipment and timing.
- **Weeks 4–5:** evaluate the completed conditions using WER, relevant signal measurements, STOI, and prosodic features where possible.
- **Week 6:** prepare the demonstration, presentation, and report using actual results.

Practical lab access may require collecting a small pilot earlier. See the [six-week work plan](docs/six_week_plan.md) and [experiment plan](docs/experiment_plan.md) for the detailed sequence and proposed tests.

## References

- [LibriSpeech corpus and license](https://www.openslr.org/12)
- [Speech Robust Bench, ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/605e02ae04cba1ebf6a08206299e76b9-Abstract-Conference.html)
- [Emona ETT-101/C equipment and options](https://www.emona-tims.com/emona-product/compact-experimenter/)
