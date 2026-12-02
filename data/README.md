# Local and Reference Data

`data/master/clean/` (65 clean 24 kHz mono WAVs) and `data/master/master_manifest.json` are included in the repository so anyone can inspect and rerun the pre-flight simulation and analysis pipeline. Personal voice recordings, raw corpus downloads (`data/public_corpus/`), concatenated playback WAVs (`data/master/master_corpus.wav`), and physical lab captures (`recordings/`) remain excluded by `.gitignore`.

## Dataset Attribution (65 Public Utterances)

- **50 utterances from [LibriSpeech `test-clean`](https://www.openslr.org/12)** (`openslr/librispeech_asr`, **CC BY 4.0**), capped per speaker ID and resampled from 16 kHz to 24 kHz mono.
- **15 utterances from [Google FLEURS `en_us`](https://huggingface.co/datasets/google/fleurs)** (**CC BY 4.0**), resampled from 16 kHz to 24 kHz mono.

Exact clip IDs, dataset IDs, speaker IDs, source sample rates, dataset URLs, and licenses for every utterance are recorded in `data/master/master_manifest.json` and `experiments/master_manifest_v4.json`.

Do not assume that downloading or resampling a file adds frequency content above the bandwidth of the original recording (16 kHz source rate $\rightarrow$ 8 kHz Nyquist ceiling). Check the source, capture, and model sample rates when designing bandwidth comparisons, and obtain permission before sharing anyone's personal voice recordings.
