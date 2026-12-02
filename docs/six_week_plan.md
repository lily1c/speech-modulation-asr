# Six-week work plan

This is the project's proposed sequence. Items remain open until actual work is completed. The first two lab visits can be used for a smaller feasibility pilot if access is limited; the full study may require additional sessions.

## Week 1 — Corpus, audio capture, and baseline

- [ ] Select 50 LibriSpeech `test-clean` utterances across multiple speakers and record their IDs and selection criteria.
- [ ] Select 15 Google FLEURS en_us utterances and verify their reference transcripts.
- [ ] Build a 24 kHz mono master track and a manifest with clip boundaries. Its duration depends on the selected clips and pauses; approximately seven minutes is a planning estimate.
- [ ] Verify playback and recording devices and the loopback path; use a distinct synchronization signal and inspect alignment.
- [ ] Transcribe the clean corpus using one fixed model and settings, then calculate baseline WER.
- [ ] At the lab, identify the trainer, oscilloscope, audio interface, and actual input/output limits. Measure the calibration signal; do not assume a proposed 2 Vpp setting is safe for an unknown input.

## Week 2 — Analog amplitude links

- [ ] Build and document AM at normal and overmodulated settings.
- [ ] Build and document DSB-SC (and check coherent vs. 60° phase offset) with the available receiver and filters.
- [ ] Capture the recovered audio and representative scope traces, recording the settings for each condition.

The proposed four roughly seven-minute runs are recording time estimates, not a guarantee of total lab time; setup, calibration, retries, and file checks take additional time.

## Week 3 — FM and digital links

- [ ] Build an FM path and document the actual deviation, bandwidth, receiver, and noise settings.
- [ ] Investigate FSK and BPSK/QPSK with the available trainer blocks and add-on boards.
- [ ] For an end-to-end digital speech link, verify the speech codec or PCM settings, bit rate, clocks, framing, bit recovery, and decoding.
- [ ] If the full physical path is unavailable, document the hardware demonstration separately from any software BER injection or waveform simulation.

Low-bitrate codecs or a software BER experiment are possible alternatives, but neither is assumed to be working until implemented and validated. An assumed 30–45 minutes of recording does not include setup and troubleshooting.

## Weeks 4–5 — Bandwidth and analysis

- [ ] Evaluate applicable bandwidth conditions, fixed-model transcription, WER, SNR, STOI, and pitch or energy retention using paired clean and recovered audio.
- [ ] Generate spectra, spectrograms, and comparison plots from actual saved measurements.
- [ ] Record sample rates, filtering, resampling, model settings, alignment method, and unavailable metrics.

The v4 proposal’s 3.4, 7, and 11.5 kHz bandwidths must be checked against each source, capture system, and model. LibriSpeech is 16 kHz audio, so upsampling does not create speech content above its original Nyquist frequency. At 24 kHz sampling, an 11.5 kHz cutoff leaves only a 0.5 kHz transition to Nyquist. A model that operates on 16 kHz audio cannot retain an 11.5 kHz audio band; the two 16 kHz source datasets cannot provide genuine content above 8 kHz either. Omit or label unavailable comparisons rather than claim restored high-frequency content.

## Week 6 — Demonstration and report

- [ ] Prepare playback of representative clean and recovered clips and their transcripts.
- [ ] Produce the final report and presentation from verified results.
- [ ] Check whether the instructor expects a live hardware demonstration.

See the [experiment plan](experiment_plan.md) for controls, metrics, and reproducibility, and the [hardware notes](hardware_notes.md) for bench checks.
