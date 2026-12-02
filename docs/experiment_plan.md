# Experiment plan

Status: **proposed**. No trainer measurements, corpus selections, transcripts, or results are represented as completed.

## Research question

How do modulation method and channel conditions affect recovered speech, downstream automatic speech recognition (ASR), and selected speech cues? The finalized test set covers **six conditions**: four analog paths (Normal AM, Overmodulated AM, DSB-SC with 60° phase offset, and Narrowband FM) and two digital paths (FSK and BPSK/QPSK where end-to-end speech links are feasible, paired with the software BFSK and bit-error cliff simulations). SSB and ASK were dropped from the active scope.

The project uses a fixed pretrained ASR model. It does not propose training a semantic communications model. Whether analog and digital systems show different degradation patterns is a question to investigate, not a predetermined result.

## Input corpus and controls

The proposal targets 50 utterances from several speakers in the [LibriSpeech test-clean set](https://www.openslr.org/12), plus 15 utterances from [Google FLEURS en_us](https://huggingface.co/datasets/google/fleurs) with verified reference transcripts. FLEURS is a read-speech corpus; do not describe it as spontaneous conversation. Choose and document the exact utterance and speaker IDs, dataset splits, selection criteria, sampling rates, and any resampling; confirm that any claimed balance matches the actual selection. Use the same selected utterances for each condition. LibriSpeech is distributed under CC BY 4.0; follow its license and attribution requirements.

Keep source audio, reference transcripts, and personal recordings separate from public code. Review consent and redistribution permissions before publishing any recording or transcript. This repository should not contain corpus downloads or private speech by default.

Use the following controls:

1. **Clean baseline:** process the original clean utterances with the same fixed ASR model and decoding settings.
2. **Capture-chain control, if available:** record a bypass path using the same playback, input interface, and capture settings used for the trainer. This helps distinguish capture-chain distortion from link distortion.
3. **PCM or codec-only control for digital links, if available:** encode and decode the audio without a modulated channel to isolate losses due to the source codec or quantization.

Keep copies of original and captured waveforms. Note any resampling, filtering, trimming, gain adjustments, or automatic gain control. Apply a documented, consistent preprocessing procedure; resampling to a higher rate cannot restore frequencies already removed. Verify levels and avoid clipping.

## Signal paths

**Analog hardware:** source audio → AM / DSB-SC / FM modulator → channel → matching demodulator and reconstruction filter → captured recovered audio → fixed ASR model.

**Digital hardware, only if an end-to-end link is feasible:** source audio → PCM or a specified codec → bitstream → FSK / BPSK (or QPSK) modulation → channel → demodulation, bit and frame recovery → corresponding PCM or codec decoder → recovered audio → fixed ASR model.

A demodulated digital bitstream is not itself audio. Verify framing, clocking, symbol rates, and the codec before claiming digital speech has been transmitted and recovered. Do not assume that the ETT-101/C USB measurement connection is a sound-card input or that every QPSK accessory is present; see [hardware notes](hardware_notes.md).

If digital hardware does not support a complete speech path, record the separate hardware modulation experiment and/or a software experiment. Label their origins explicitly. Injecting bit errors into encoded speech is a **bit-corruption simulation**; by itself it does not model an actual FSK or QPSK waveform or prove a modulation-specific result. Do not present simulation as a physical trainer measurement.

## Conditions and comparison

Record the actual mode, source input, carrier and message settings, receiver method, source level, capture configuration, and measured bandwidth for each run. Include clean, nominal operating, and selected stressed conditions as resources allow. Original proposal examples include AM normal versus overmodulation, DSB-SC/SSB coherent reception, and FM deviation settings. Treat these as targets to verify on the actual trainer, not guarantees of what has been achieved.

Vary one factor at a time where practical, preserve repeatable settings, and record when conditions differ. Analog and digital links may have different occupied bandwidth, power, coding, synchronization, and source-compression costs, so comparisons should state those differences rather than claim a universal winner.

For signal-to-noise ratio, document **where it was measured**, whether it is an input/channel/output audio measurement, the measurement bandwidth, the signal and noise power definitions, and the calculation method. Do not equate audio-output SNR with RF channel SNR or with digital bit error rate. For BER, specify the counted bit sequence, total bits, synchronization assumptions, and whether errors were measured or synthetically injected. A small number of bit errors is not evidence of zero error probability.

The initial two lab days are best used for a small end-to-end pilot: check the equipment and capture chain, obtain a clean reference and an AM result, then attempt another supported analog path and assess the digital setup. Preserve the six-week project framework below. The proposal's full corpus and all conditions are subsequent targets, dependent on equipment and access. Six modes × 65 utterances already means 390 utterance-condition evaluations before additional parameter settings and repeats; one recorded batch can contain multiple utterances.

## Evaluation

- **WER:** normalize reference and hypothesis text consistently and document the rules. Report substitutions, deletions, insertions, reference word count, and pooled WER = (S + D + I) / N for each condition; retain per-utterance outcomes. WER may exceed 100% if there are many insertions.
- **STOI:** retain paired clean and recovered audio, estimate and compensate for capture delay, verify compatible sample rates and overlapping durations, and record the implementation and parameters. STOI is an objective intelligibility predictor, not a listener study or a measure of transcript accuracy. See the [original STOI study](https://sps.ewi.tudelft.nl/pubs/Taal2011_1.pdf).
- **Prosodic cues:** compare aligned pitch (F0), amplitude envelope, and pause timing only where each is measurable. Record unvoiced or failed pitch estimates and possible alignment or time-scale errors. These measurements do not establish emotion preservation or full voice reconstruction.
- **Signals:** retain representative time traces and spectra, including instrument settings, measured bandwidth, and calibration notes.
- **Reproducibility:** record the ASR model name/version, decoding settings, any prompts and preprocessing, dataset IDs, sample rates, tools and versions, repeats, and whether each condition was physical or simulated.

Do not invent measurements, transcripts, plots, or results. Clearly mark unavailable metrics and unsuccessful runs.

## Six-week framework from the proposal

- **Week 1:** Verify the audio interface or supported waveform export, speech model/API access, evaluation tooling, and trainer modules.
- **Week 2:** Build and calibrate AM and DSB-SC/SSB paths and capture representative traces.
- **Week 3:** Investigate FM and digital FSK/QPSK paths, subject to board availability, framing, and timing; include ASK if feasible.
- **Weeks 4–5:** Run the selected utterances across completed conditions and compute the available WER, SNR, STOI, and prosody measurements.
- **Week 6:** Prepare the hardware demonstration, slides, and report based on actual results.

The detailed sequence can be adapted to actual lab access without presenting unperformed tests as completed.

## Suggested run log fields

Use one row per identifiable utterance-condition trial, or document a batch recording plus its segmentation map.

```csv
run_id,source_id,speaker_id,condition,origin,trial,source_rate_hz,output_rate_hz,bitrate_bps,codec,carrier_hz,modulation_settings,channel_noise_setting,snr_db,snr_location,snr_bandwidth_hz,ber,error_count,bit_count,asr_model,asr_version,decode_settings,source_file,recovered_file,scope_trace,notes
```

Record unknown fields as blank or explicitly unavailable, not as zero.

## Sources

- Panayotov et al., [LibriSpeech corpus and license](https://www.openslr.org/12).
- Shah et al., [Speech Robust Bench](https://proceedings.iclr.cc/paper_files/paper/2025/hash/605e02ae04cba1ebf6a08206299e76b9-Abstract-Conference.html), ICLR 2025.
- Taal et al., [An Algorithm for Intelligibility Prediction of Time–Frequency Weighted Noisy Speech](https://sps.ewi.tudelft.nl/pubs/Taal2011_1.pdf), IEEE, 2011.
- Emona TIMS, [ETT-101/C product and accessory descriptions](https://emona-tims.com/emona-product/compact-experimenter/).

