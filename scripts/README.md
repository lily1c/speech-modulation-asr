# Week 1 speech transmission toolkit

These scripts adapt the supplied Week 1 toolkits to prepare a 65-utterance
LibriSpeech and FLEURS corpus, capture a loopback or trainer path, and score
transcripts. Personal speech recording is an optional alternative. **No recording, playback, network request, model download, or API
call occurs when a module is imported or when tests are run.** The sample and
test inputs are synthetic, not experimental results.

## Install

From the repository root, create an environment and install dependencies:

~~~sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r scripts/requirements-week1.txt
~~~

Record and playback require a working audio device, PortAudio, and the
sounddevice package. Reading LibriSpeech FLAC needs soundfile; changing sample
rates needs scipy and numpy. Transcription needs the OpenAI package. The basic
WAV helpers and offline unit tests use the Python standard library. Record the
installed versions and model ID with experiment results if reproducibility is
important.

**Network and privacy:** downloading LibriSpeech is a separate, explicit
action. Running script 4 uploads selected audio clips to OpenAI and may incur
API charges. Set an API key in your environment locally; do not put it in
source files or commit recordings, transcripts, personal paths, or results to
a public repository. Review OpenAI's current
[file-transcription documentation](https://developers.openai.com/api/docs/guides/speech-to-text)
before choosing an available model. No API or microphone is accessed below
unless you explicitly run the corresponding command.

## 1 Record personal clips

The current v4 proposal uses 50 LibriSpeech plus 15 FLEURS recordings rather
than personal recordings. To prepare that public-dataset corpus, use the
automatic path below. Personal recording remains an optional alternative.

### Automatic public corpus for the v4 proposal

Run this explicit network operation from the repository root after installing
the dependencies above:

~~~sh
python scripts/0_prepare_public_corpus.py --output-dir data/public_corpus
python scripts/2_build_master_corpus.py \
  --expected-personal 0 --expected-librispeech 0 \
  --public-manifest data/public_corpus/public_manifest.json \
  --expected-public 65 --output-dir data/master
~~~

The first command streams 50 LibriSpeech test-clean and 15 Google FLEURS
en_us test utterances and stores the selected audio locally. It does not use
dataset-provided executable Python scripts. Selection records published IDs,
original filenames, source rates, and source URLs. It caps clips per known
LibriSpeech speaker but does not establish demographic balance. FLEURS is
read speech, not conversational speech. Both datasets are CC BY 4.0; follow
the source license and attribution terms. Select pinned versions with
**--libri-revision** and **--fleurs-revision** for a reproducible snapshot;
otherwise the manifest explicitly records **main (unpinned)**. A new output
directory is required, and an interrupted download can leave partial files.

For a quick network pilot instead of the full corpus:

~~~sh
python scripts/0_prepare_public_corpus.py --librispeech-count 2 --fleurs-count 2 --output-dir data/public_pilot
python scripts/2_build_master_corpus.py --expected-personal 0 --expected-librispeech 0 \
  --public-manifest data/public_pilot/public_manifest.json --expected-public 4 --output-dir data/master-pilot
~~~

The downloader's remote data service, decoding dependencies, and dataset
versions have not been tested live in this environment. Report any failure and
do not assume that the full 65-clip corpus exists until the commands succeed.

### Optional personal recordings

List input/output devices without recording:

~~~sh
python scripts/1_record_personal_clips.py --list-devices
~~~

Record the 15 sentence prompts in a quiet space:

~~~sh
python scripts/1_record_personal_clips.py --output-dir data/personal_raw
~~~

For a small pilot, add **--count 2**. Use **--input-device DEVICE** to select a
device. Press Enter before each take. The tool saves a manifest after every
successful clip; an interrupted session is visibly incomplete. It refuses to
overwrite an existing manifest or clip: choose a new output directory or
carefully move prior files yourself. Digital full-scale samples are rejected;
lower the input gain and record the take again. The tool **never normalizes
individual clips**, and turning down a previously clipped recording cannot
recover the lost signal.

## 2 Build the master corpus

Download and extract the official [LibriSpeech test-clean dataset](https://www.openslr.org/12)
separately, and note its CC BY 4.0 license. The program reads local
transcript files and corresponding FLAC files; it does not download data.

~~~sh
python scripts/2_build_master_corpus.py \
  --personal-manifest data/personal_raw/personal_manifest.json \
  --librispeech-root /path/to/LibriSpeech/test-clean \
  --output-dir data/master
~~~

Defaults expect exactly 15 personal clips and select 50 eligible LibriSpeech
clips of 3–7 seconds. Selection is deterministic and round-robin by speaker
ID; it **does not establish demographic balance**. Record the selected IDs and
licensing in the manifest. For a two-person-clip pilot with no LibriSpeech:

~~~sh
python scripts/2_build_master_corpus.py \
  --personal-manifest data/personal_raw/personal_manifest.json \
  --expected-personal 2 --expected-librispeech 0 \
  --output-dir data/master-pilot
~~~

The tool resamples when needed with scipy's anti-aliased polyphase filter,
checks for full-scale values (including filter overshoot), and keeps the
original gain. It writes one clean processed WAV per utterance, the master WAV,
and a manifest that points to the actual individual clean files. It inserts
short distinctive coded chirps at the start and end for alignment. It also
includes a separate 2-second 1 kHz tone to help inspect the signal level. The
tone is not used for alignment; its digital amplitude does not specify the
voltage at the trainer and should be measured using the appropriate equipment.

## 3 Capture or align a trial

Before connecting a computer to the trainer, use the lab documentation and
your instructor to verify grounding, input voltage limits, interface type,
and output level. The ETT USB instrument port is not assumed to be a
computer audio interface. A digital signal path also needs bit recovery and a
PCM or codec decoder before it can produce recovered speech.

~~~sh
python scripts/3_play_and_record_harness.py --list-devices
python scripts/3_play_and_record_harness.py \
  --manifest data/master/master_manifest.json \
  --condition loopback --input-device INPUT --output-device OUTPUT
~~~

Omit device flags to use the operating-system defaults. Playback includes
three seconds of zero-valued tail to retain a delayed end marker. To process
an existing WAV instead of accessing devices:

~~~sh
python scripts/3_play_and_record_harness.py \
  --manifest data/master/master_manifest.json --condition am_trial \
  --capture-wav /path/to/actual-captured-audio.wav
~~~

The capture must be mono uncompressed PCM16 WAV at the manifest's sample
rate. The script checks for digital clipping, detects both sync cues by
correlation (including an inverted path), reports delay and estimated drift,
and refuses missing/partial clips. Excess drift, weak or altered cues, or
truncated tails stop processing; no clock drift correction is performed.
A passing digital clipping check does not prove an analog stage did not
clip. Review the oscilloscope as well. The method assumes the channel passes
the 300–1500 Hz coded cue; heavy filtering or phase distortion can make
alignment fail and require a different validated approach.

## 4 Transcribe and evaluate

The clean baseline uses the actual individual clean WAV paths from the
manifest; capture mode uses the saved, complete capture manifest. Before any
upload, every expected clip must exist, match its expected length and sample
rate, and pass the digital clipping check. Files are not silently skipped.

**The following commands opt in to uploading audio and can incur charges.**
Choose an available exact model, keep it and all settings fixed across
conditions, and set OPENAI_API_KEY in your local environment.

~~~sh
python scripts/4_evaluate_baseline_wer.py \
  --manifest data/master/master_manifest.json \
  --mode clean --condition clean --model gpt-transcribe --language en \
  --temperature 0 --output-dir results/clean

python scripts/4_evaluate_baseline_wer.py \
  --manifest data/master/master_manifest.json \
  --mode capture --capture-dir recordings/loopback \
  --condition loopback --model gpt-transcribe --language en \
  --temperature 0 --output-dir results/loopback
~~~

The chosen output directory must not already exist. The tool saves actual
transcripts and pooled WER/CER only after all API requests succeed. If a request
fails, no partial results are labeled complete; earlier calls may still have
incurred charges. Temperature zero is a setting to record, not a guarantee of
identical future model outputs. These scripts do not calculate STOI or prosody
and do not implement a modulation simulator.

For offline scoring of transcripts that already exist, use the
standard-library tool described in the repository README:

~~~sh
python3 src/speech_eval.py examples/transcripts_example.csv
~~~

## Run offline checks

~~~sh
python3 -m unittest discover -s tests -v
~~~

The tests generate short synthetic WAV data and mock the transcription client.
They do not validate physical trainer wiring, real audio devices, LibriSpeech
decoding, installed package versions, internet access, or a live API model.

