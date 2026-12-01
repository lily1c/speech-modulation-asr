# ETT-101/C and oscilloscope notes

These notes describe a **proposed** bench workflow. No connections, measurements, or speech recordings are claimed as completed. Use the laboratory's actual ETT-101/C and oscilloscope manuals and seek instructor assistance for any uncertain connection.

## Equipment to identify before patching

- Emona ETT-101 or ETT-101C trainer, revision, functional blocks, patch leads, and experiment manual.
- Tektronix mixed-signal oscilloscope, its model, probes, probe attenuation, and available waveform-export format.
- Computer, USB lead, repeatable speech playback source, and a suitable way to capture recovered speech.
- Any installed expansion boards. Emona lists the optional **ETT-101-20** board for a complete QPSK I/Q modulation and demodulation experiment. Do not assume this board, or any particular QPSK receive chain, is present.

The ETT-101C's USB connection is described by Emona as an interface for PC-based measurement instruments. **Do not assume it is a normal computer audio input or that it streams arbitrarily long audio.** Check whether the installed software can export a sufficiently long time-domain waveform at a known sample rate. A compatible audio interface is another possible capture route once its connection and ratings have been verified.

## Levels and grounding

1. Before connecting equipment, identify each signal source and input, its specified range, coupling, connector, and ground reference. Use the manuals for the exact trainer, scope, probe, and audio interface. Do not guess patch points or safe voltage limits.
2. Check the scope probe's attenuation and the scope channel setting match. Verify input ratings and the intended reference point. Follow the scope manual's grounding instructions: probe ground clips can be earth referenced. Never defeat protective grounding.
3. With an appropriate scope connection, inspect the trainer's input and recovered output before connecting to an audio interface. Check signal level, DC offset, clipping, and noise. Set the trainer and capture gains so the source and destination remain within their documented ranges. Confirm any needed attenuation, isolation, and AC coupling using the actual hardware documentation.
4. Do not connect a trainer signal directly to a computer microphone or line input until compatibility is established. If the interface, grounding, or levels are uncertain, pause and ask the instructor or lab technician.
5. Preserve the full recovered waveform when possible. A screen image or FFT plot documents a signal but is not a substitute for a time-domain audio recording. Record the capture rate and duration; check for clipping, missed samples, and whether anti-alias filtering is appropriate before any resampling.

## Practical signal paths

For the analog paths, start from the laboratory's documented experiment, not an assumed pinout:

```
repeatable speech → AM / DSB-SC / SSB / FM transmitter
                  → channel → appropriate receiver and filter
                  → verified capture → speech-recognition model
```

A digital keyed carrier does not directly contain audio samples ready for transcription. A complete digital speech path requires:

```
speech → sampling and PCM or codec encoding → ASK / FSK / QPSK
       → channel → demodulation and bit / frame recovery
       → PCM or codec decoding → reconstructed speech → ASR
```

Check sample rate, bit depth or codec, bit rate, synchronization, framing, receiver capability, and available capture equipment together. A successful keyed waveform or a bit-error demonstration alone is **not** a completed speech link. If the digital end-to-end path is unavailable, log what the trainer actually produced and identify any software channel or BER-injection result separately as simulation.

The clean baseline should use the same source utterances and a documented capture path. If the available setup uses a speaker and microphone, keep their position and playback settings fixed and record the acoustic path; the physical path adds variation beyond modulation. Keep input and output recordings with their real settings so the source of each result can be traced.

## Short bench pilot

- **Session 1:** Inventory the trainer and boards; verify scope, signal levels, playback, and capture; save a clean baseline. Reproduce the documented AM setup and save a short recovered-speech trial and scope trace if the link works.
- **Session 2:** Compare an additional available analog setup, then investigate digital blocks and QPSK availability. Record which conditions are hardware measurements, which are simulations, and which are not yet feasible. Expand to further modes only after the first capture and transcription chain works.

These sessions are an initial feasibility check; the proposed six-week project plan remains the overall schedule. Preserve an unchanged source clip and its exact transcript for each paired comparison. Do not record measurement values until they have been observed.

For each run, record at least: date; source clip ID; analog or digital mode; hardware or simulation; patch/manual reference; input and output gains; carrier, bandwidth, and other relevant settings; noise setting; scope/capture device and sample rate; resulting file names; and problems encountered. If reporting SNR, specify the measurement point, bandwidth, and how signal and noise powers were determined. Digital BER, receiver-output SNR, and ASR word error rate measure different things and should not be treated as interchangeable.

## Manufacturer references

- [Emona ETT-101/C options and experiment capabilities](https://emona-tims.com/emona-product/compact-experimenter/)
- [Emona sample ETT-101 experiment manual](https://www.emona-tims.com/wp-content/uploads/2015/07/Emona-ETT101-SAMPLE-LabManual-rev1.pdf)
- [Tektronix probe grounding and terminal ratings](https://www.tek.com/en/documents/whitepaper/abcs-probes-primer)

