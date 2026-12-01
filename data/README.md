# Local data

The repository does not include downloaded datasets, personal voice recordings, or recorded lab signals. Store those materials under this directory or `recordings/` on your own computer; the `.gitignore` excludes them from Git by default.

The proposed public-dataset source is [LibriSpeech test-clean](https://www.openslr.org/12). Follow its CC BY 4.0 license and attribution terms, and record the exact utterance IDs, speaker IDs, selection rules, and source sample rate. The proposed set also includes 15 personal recordings and accurate reference transcripts.

Do not assume that downloading or resampling a file adds frequency content above the bandwidth of the original recording. Check the source, capture, and model sample rates when designing bandwidth comparisons. Obtain permission before sharing anyone's voice recordings or transcripts.
