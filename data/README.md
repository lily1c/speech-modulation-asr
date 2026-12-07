# Local and Reference Data

`data/master/clean/` (65 clean 24 kHz mono WAVs) and `data/master/master_manifest.json` are tracked in GitHub so anyone can inspect and rerun both the 65-clip pre-flight pipeline and the 30-second three-way comparison. Personal voice recordings, raw corpus downloads (`data/public_corpus/`), and the full 432.6 s `data/master/master_corpus.wav` remain excluded by `.gitignore`.

## What Is Tracked in `recordings/` vs. Kept Off-Repo
- **Tracked in `recordings/`:** Initial Tektronix MSO24 CSV captures (`hw_*_raw.csv`), Link 3's raw `25 kS/s` baseband hardware `.wav` (`recordings/hw_dsbsc_locked_24k.wav` and `recordings/hw_dsbsc_locked/`), and all 30 s three-way comparison WAVs under `recordings/comparison_30s/` (`stimulus/`, `mathematical/`, `software_gnuradio/`, and `hardware_calibrated/`).
- **Direct Bench Audio Provenance:** Per the submitted report, audio for all 6 links (Links 1–6) was recorded from Emona ETT-101/C hardware; Link 3's raw `.wav` is committed in `recordings/hw_dsbsc_locked_24k.wav` (`Measured HW`), while `recordings/comparison_30s/hardware_calibrated/` holds GNU Radio-generated 30 s comparison outputs (`HW-Calibrated`) using settings derived from the separately recorded bench tests, generated via `run_hw_calibrated_gnuradio.py` for Links 1, 2, 4, 5, and 6 (standalone raw bench audio files remain outside the repo).

## Dataset Attribution (65 Public Utterances)

- **50 utterances from [LibriSpeech `test-clean`](https://www.openslr.org/12)** (`openslr/librispeech_asr`, **CC BY 4.0**), capped per speaker ID and resampled from 16 kHz to 24 kHz mono.
- **15 utterances from [Google FLEURS `en_us`](https://huggingface.co/datasets/google/fleurs)** (**CC BY 4.0**), resampled from 16 kHz to 24 kHz mono.

Exact clip IDs, dataset IDs, speaker IDs, source sample rates, dataset URLs, and licenses for every utterance are recorded in `data/master/master_manifest.json` and `experiments/master_manifest_v4.json`. Check source, capture, and model sample rates (16 kHz source rate $\rightarrow$ 8 kHz Nyquist ceiling) when interpreting bandwidth comparisons.
