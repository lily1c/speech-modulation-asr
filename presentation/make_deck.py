import os
from slide_helpers import init_prs, add_title_slide, new_slide, card, slot, table

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANALYSES = os.path.join(ROOT, "simulation", "analysis_outputs")

def fig(name):
    return os.path.join(ANALYSES, name)

prs = init_prs()
add_title_slide(prs, "Speech Recovery, Prosodic Cue Preservation, and ASR Robustness Across Analog & Digital Modulation Links",
                "Assol Abasova  |  Division of Business and Technology, Mount Vernon Nazarene University\nEGR-4164 Communication Systems (Dr. Guoyu Chen)  •  Fall 2026")

s = new_slide(prs, 2, "Presentation Roadmap (32 Min Talk + 10 Min Live Demo)", "Connecting EGR-4164 theory & Emona 101 hardware to Speech AI", cite="Refs: EGR-4164 Lecture Notes, Emona Manual [7].")
card(s, 0.6, 1.4, 5.9, 2.5, "1. Motivation & Pipeline (Slides 3–8)", ["CommonThread motivation & RF speech robustness [1]–[3]", "Automated 65-utterance corpus (LibriSpeech + FLEURS)", "Two-point sync alignment & fixed faster-whisper ASR"])
card(s, 6.8, 1.4, 5.9, 2.5, "2. Modulation Theory & Circuits (Slides 9–18)", ["Why AM, DSB-SC/SSB, FM, and FSK/QPSK were chosen", "EGR-4164 Ch. 4 & Ch. 6 math + Emona Labs 4–17 [7]", "Graceful analog degradation vs. digital cliff collapse"])
card(s, 0.6, 4.2, 5.9, 2.5, "3. Simulation & Hardware Results (Slides 19–26)", ["390-clip pre-flight DSP simulation (WER, STOI, F0 RMSE)", "Emona ETT-101/C scope captures across Links 1–6", "Recording bandwidth sweep (3.4 kHz vs. 7 kHz vs. 11.5 kHz)"])
card(s, 6.8, 4.2, 5.9, 2.5, "4. Live Demo & Future Work (Slides 27–30)", ["10-minute live Emona-to-Whisper transcription demo", "Meta Muse Spark downstream translation & error correction", "GitHub + Hugging Face dataset release & IEEE paper"])

s = new_slide(prs, 3, "Background & Motivation: Why Physical Modulation Matters", "Bridging RF communications hardware with modern Automatic Speech Recognition", cite="Refs: [1] Shah et al., ICLR 2025; [2] Tsiamas et al., WMT 2024; [3] Xie et al., 2026.")
card(s, 0.6, 1.4, 5.9, 5.3, "From CommonThread to RF Robustness", ["CommonThread streamed 24 kHz audio for live ASR and Muse Spark translation.", "Real wireless links (aviation VHF AM, tactical NBFM, digital IoT) distort audio before ASR.", "Speech Robust Bench [1] uses synthetic noise, lacking real RF hardware circuits.", "Prosodic cues (pitch F0, energy, pauses) are fragile across noisy channels, [3]."])
card(s, 6.8, 1.4, 5.9, 5.3, "The Core Communications Trade-Off", ["Analog Links (AM, DSB-SC, SSB, FM): Degrade gracefully as SNR drops.", "Digital Links (FSK, BPSK/QPSK): Exhibit a sharp 'cliff effect' below SNR threshold.", "Goal: Quantify how modulation physics and demodulation affect both WER and vocal prosody."])

s = new_slide(prs, 4, "Research Questions & Testable Hypotheses", "Controlled single-variable physical-layer evaluation with a fixed ASR model", cite="Fixed ASR: faster-whisper-small.en (int8, temperature=0.0).")
table(s, 0.6, 1.5, 12.1, 5.1, [
    ["Dimension", "Physical Variable", "Hypothesis & Acoustic Mechanism"],
    ["RQ1: AM Depth", "Normal AM (m≈0.7) vs. Overmod (m>1.1)", "Overmodulation causes envelope pinch-off and phase reversals, clipping vowel peaks and spiking WER."],
    ["RQ2: Power & BW", "AM vs. Coherent DSB-SC (Δφ=0°,60°) & SSB", "DSB-SC saves >66% carrier power, but phase offset scales audio by cos(Δφ) and Δf>30 Hz shifts pitch."],
    ["RQ3: Noise Immunity", "Narrowband FM (VCO+ZCD) vs. AM", "Constant-envelope FM rejects amplitude static, preserving high-frequency consonants (s, f, th) and F0."],
    ["RQ4: Cliff Effect", "Analog links vs. Digital FSK / QPSK", "Analog links degrade smoothly with SNR, while QPSK collapses abruptly once BER corrupts speech frames."],
    ["RQ5: Bandwidth", "3.4 kHz vs. 7.0 kHz vs. 11.5 kHz", "Filtering below 3.5 kHz strips unvoiced consonant energy (4–10 kHz), increasing phonetic substitutions."]
])

s = new_slide(prs, 5, "End-to-End Experimental System Architecture", "Automated hardware-in-the-loop testbed separating RF capture from offline analysis", cite="Refs: [4] LibriSpeech; [5] Google FLEURS; [7] Emona ETT-101/C.")
card(s, 0.6, 1.5, 3.8, 5.1, "Stage 1: Standardized Corpus", ["65 utterances (24 kHz mono WAV).", "50 LibriSpeech test-clean clips (10 speakers) [4].", "15 Google FLEURS en_us clips [5].", "2s 1 kHz cal tone + coded sync cues."])
card(s, 4.75, 1.5, 3.8, 5.1, "Stage 2: Emona 101 Link", ["USB Audio ↔ Emona BUFFER (~2.0 Vpp).", "Patched per Labs 4, 5, 6, 7, 10, 16, 17 [7].", "Scope captures RF & baseband waveforms.", "Two-point sync corrects clock drift."])
card(s, 8.9, 1.5, 3.8, 5.1, "Stage 3: Fixed ASR & Metrics", ["Offline faster-whisper-small.en (temp=0.0).", "Word & Character Error Rate (WER, CER).", "STOI, RMS Fidelity (dB), F0 RMSE, Energy Corr."])

s = new_slide(prs, 6, "Reproducible Dataset & Sync Alignment Design", "Eliminating manual recording bias while guaranteeing frame-accurate slicing", cite="Repo: https://github.com/lily1c/speech-modulation-asr")
card(s, 0.6, 1.45, 5.9, 5.2, "Why LibriSpeech + Google FLEURS?", ["Replaces single-speaker bias with peer-reviewed benchmarks.", "50 LibriSpeech clips capped at ≤5/speaker across 10 speakers [4].", "15 FLEURS clips add natural conversational pitch & pauses [5].", "Pinned manifest (master_manifest_v4.json) committed to GitHub."])
card(s, 6.8, 1.45, 5.9, 5.2, "Coded Sync Markers & Drift Correction", ["Concatenating 65 clips into one ~7-min WAV replaces 400+ manual runs.", "Start & end sync cues measure round-trip latency and clock drift.", "Guarantees sub-millisecond alignment for sample-level STOI and F0."])

s = new_slide(prs, 7, "Multi-Layer Evaluation Metrics: Words, Acoustics & Prosody", "Measuring both ASR accuracy and paralinguistic cue survival", cite="Refs: [2] Tsiamas et al., 2024; [3] Xie et al., 2026.")
table(s, 0.6, 1.5, 12.1, 5.1, [
    ["Layer", "Metric", "Tool / Formula", "What It Reveals"],
    ["Transcription", "WER & CER", "jiwer + faster-whisper-small.en", "Word accuracy; exposes consonant substitutions (f/th/s)."],
    ["Signal Quality", "RMS Fidelity (dB)", "10·log10(Σ x² / Σ (x - x̂)²)", "Quantifies waveform clipping, phase loss, and noise."],
    ["Intelligibility", "STOI (0 to 1)", "pystoi", "Predicts human speech intelligibility across sub-bands."],
    ["Prosodic Pitch", "F0 RMSE (Hz)", "librosa.pyin pitch contour", "Tests whether carrier shift/clipping warps vocal pitch."],
    ["Dynamics", "Energy Correlation", "Pearson r (25 ms frames)", "Measures survival of loudness stress and pause timing."]
])

s = new_slide(prs, 8, "Mapping EGR-4164 Theory & Emona Labs to Our Study", "Every modulation link extends a core course lecture & lab manual experiment", cite="Refs: [6] Dr. Guoyu Chen EGR-4164 Notes; [7] Emona 101 Manual.")
table(s, 0.6, 1.5, 12.1, 5.1, [
    ["Scheme", "EGR-4164 Lecture Topic", "Emona 101 Lab", "Role in Speech ASR Study"],
    ["AM (DSB-FC)", "Ch. 4: Linear AM, Index μ, Efficiency η ≤ 33%", "Exp. 4 & Exp. 6", "Tests envelope detection, carrier waste & overmodulation (μ>1)."],
    ["DSB-SC & SSB", "Ch. 4: Suppressed Carrier, Phase/Freq Error", "Exp. 5 & Exp. 7", "Tests >66% power savings, cos(θ) loss & 'Donald Duck' Δf shift."],
    ["FM (NBFM)", "Ch. 4: Angle Mod, Carson's Rule, ZCD", "Exp. 10 (FM ZCD)", "Tests constant-envelope noise immunity & fricative retention."],
    ["FSK (BFSK)", "Ch. 6: Mark/Space fc1/fc0, MSK mf=0.5", "Exp. 16 (FSK)", "Bridges analog FM to digital keying via VCO + LPF + Comparator."],
    ["BPSK / QPSK", "Ch. 6: Polar ak=±1, Coherent PSK, Noise", "Exp. 17 (BPSK)", "Tests coherent phase keying & BER cliff under channel noise."]
])

s = new_slide(prs, 9, "Modulation Deep Dive 1A: Amplitude Modulation (AM / DSB-FC)", "EGR-4164 Lecture Ch. 4 Theory & Emona Lab 4 / Lab 6 Model", cite="Refs: [6] EGR-4164 Ch. 4; [7] Emona Lab 4 & Lab 6.")
card(s, 0.6, 1.45, 5.9, 5.2, "Mathematical Model & Power Efficiency [6]", ["φ_AM(t) = [A + m(t)]cos(ω_c t) = A[1 + μ·m_norm(t)]cos(ω_c t).", "Modulation index μ = m_p/A; scope formula m = (P−Q)/(P+Q) [7].", "Efficiency η = μ²/(2+μ²) ≤ 33.3% (speech <25%); >66% power wasted in carrier."])
card(s, 6.8, 1.45, 5.9, 5.2, "Envelope Detection & Overmodulation", ["Non-coherent Rectifier + RC LPF requires no carrier recovery.", "Constraint: 1/ω_c < RC < 1/(2πB) to reject 100 kHz ripple without slurring consonants.", "When μ > 1, envelope pinches off and inverts, severely distorting vowels."])

s = new_slide(prs, 10, "Modulation Deep Dive 1B: Emona 101 AM Hardware Setup", "Patch-cord architecture & bench results: Normal AM (m=0.47) vs. Overmod (m>1.1)", cite="Refs: [7] Emona Lab 4 Fig. 5 & Lab 6 Fig. 4.")
card(s, 0.6, 1.45, 5.8, 5.2, "Emona ETT-101/C Patch-Cord Chain [7]", ["USB Audio → BUFFER IN (calibrated to ~2.0 Vpp).", "BUFFER OUT (A) + VARIABLE DCV (B) → ADDER → MULTIPLIER Y (DC) × 100 kHz SINE (X).", "MULTIPLIER kXY → Rectifier → RC LPF → TUNEABLE LPF (4.5 kHz) → Ch. 1.", "Trials: Normal AM (VDC CW) vs. Overmodulated AM (VDC = 0 V CCW)."])
card(s, 6.7, 1.45, 6.0, 2.5, "Measured Scope Data (Links 1 & 2)", ["Link 1 (hw_am_normal): P = 7.20 Vpp, Q = 2.60 Vpp → m = 0.47, η = 9.95%; clean 1.000 Vpp recovered audio.", "Link 2 (hw_am_overmod): VDC = 0 V, P = 1.52 Vpp, Q = 0.00 V (m > 1.1) → 0 V carrier gaps, 1.500 Vpp clipped."])
card(s, 6.7, 4.15, 6.0, 2.5, "Key Insight: Physical Diode vs. Ideal Simulation", ["Software sim_am_overmod used peak-normalized m = 1.35 (leaving WER nearly flat at 7.01%).", "Physical Emona hardware with VDC = 0 V pinches the carrier shut between syllables and bottom-clips negative diode excursions."])

s = new_slide(prs, 11, "Modulation Deep Dive 2A: DSB-SC & Single-Sideband (SSB)", "Eliminating carrier power waste & halving bandwidth via coherent detection", cite="Refs: [6] EGR-4164 Ch. 4; [7] Emona Lab 5 & Lab 7.")
card(s, 0.6, 1.45, 5.9, 5.2, "DSB-SC & Coherent Product Detection [6]", ["φ_DSB-SC(t) = m(t)cos(ω_c t) (zero DC; 100% power in sidebands).", "Envelope detector fails due to 180° phase reversals at zero crossings.", "Product detector e(t) = m(t)cos(ω_c t)·2cos(ω_c t+θ) → LPF yields m(t)cos(θ).", "Phase offset attenuates by cos(θ); frequency drift Δf>30 Hz causes 'Donald Duck' speech."])
card(s, 6.8, 1.45, 5.9, 5.2, "Single-Sideband (SSB) Efficiency [6]", ["SSB transmits only USB or LSB: φ_SSB(t) = m(t)cos(ω_c t) ∓ m_h(t)sin(ω_c t).", "Halves RF bandwidth (BW = B Hz) using Hilbert transform or sharp BPF.", "Trade-off: Passband edge roll-off can attenuate vocal fundamental pitch F0 (<300 Hz)."])

s = new_slide(prs, 12, "Modulation Deep Dive 2B: Emona 101 DSB-SC Hardware Setup", "Coherent 'stolen' carrier recovery via Tektronix MSO24 CSV capture", cite="Refs: [7] Emona Lab 5 Fig. 4 & Lab 7 Fig. 10.")
card(s, 0.6, 1.45, 5.8, 5.2, "Emona ETT-101/C Patch-Cord Chain [7]", ["BUFFER OUT (zero DC) → MULTIPLIER #1 Y (DC) × 100 kHz SINE (X).", "100 kHz SINE → PHASE SHIFTER → MULTIPLIER #2 Y (coherent LO).", "MULTIPLIER #1 kXY → MULTIPLIER #2 X → TUNEABLE LPF (4.5 kHz) → MSO24 Ch. 1.", "Captured Link 3 (hw_dsbsc_locked, Δφ=0°): 25 kS/s CSV decoded back to 24 kHz WAV."])
card(s, 6.7, 1.45, 6.0, 2.5, "Measured Link 3 End-to-End ASR Results", ["39.76 s CSV (994,048 samples, sync corr = -0.6012, 7.96 Vpp recovered).", "Whisper-small.en (5 clips): 1.79% WER (4/5 clips at 0.00% WER), 0.32% CER.", "STOI = 0.8492 | Energy Corr = 0.9115 | F0 RMSE = 39.75 Hz."])
slot(s, 6.7, 4.15, 6.0, 2.5, "[hw_trace_link3.png]", fig("hw_trace_link3.png"))
s = new_slide(prs, 13, "Modulation Deep Dive 3A: Frequency Modulation (FM)", "Nonlinear angle modulation trading bandwidth for constant-envelope noise immunity", cite="Refs: [6] EGR-4164 Ch. 4 (4.5–4.10); [7] Emona Lab 10.")
card(s, 0.6, 1.45, 5.9, 5.2, "FM Equations & Carson's Rule [6]", ["φ_FM(t) = A cos[ω_c t + k_f ∫ m(α)dα]; instantaneous freq f_i(t) = f_c + (k_f/2π)m(t).", "Carson's Bandwidth: B_FM = 2(Δf + B) = 2B(β + 1), where β = Δf/B.", "Constant carrier amplitude A (P = A²/2) rejects additive amplitude static."])
card(s, 6.8, 1.45, 5.9, 5.2, "Zero-Crossing Detector (ZCD) Physics [7]", ["Comparator clips FM sine into square wave → Twin Pulse Generator (ZCD) fires 12 μs pulses.", "Pulse duty cycle scales linearly with instantaneous frequency.", "Baseband LPF recovers speech with high consonant clarity and low F0 pitch error."])
s = new_slide(prs, 14, "Modulation Deep Dive 3B: Emona 101 FM (VCO + ZCD) Setup", "Implementing Lab 10's Comparator + Twin Pulse Generator FM demodulator", cite="Refs: [7] Emona Lab 10 Fig. 7 & Fig. 8.")
card(s, 0.6, 1.45, 5.8, 5.2, "Emona ETT-101/C Patch-Cord Chain [7]", ["BUFFER OUT → VCO INPUT (Range LO/HI; GAIN sets sensitivity ΔHz/ΔV).", "VCO SINE OUT → UTILITIES COMPARATOR IN (hard limiter).", "COMPARATOR OUT → TWIN PULSE GENERATOR CLK (Width = 12 μs).", "TWIN PULSE Q1 → TUNEABLE LPF → Tektronix MSO24 Ch. 1 (25 kS/s CSV)."])
card(s, 6.7, 1.45, 6.0, 2.5, "Measured Link 4 Bench Diagnostics", ["Capture 1 (hw_fm_alt_raw.csv, 38.96 s): 0.019 Vrms floor (VCO/filter mismatch).", "Capture 2 (hw_fm_nbfm_raw.csv, 40.00 s): 2.59 kHz comparator pulse train (3.96 Vpp); speech unrecovered.", "Shows real VCO deviation + threshold sensitivity vs. ideal sim_fm_nbfm (6.22% WER)."])
slot(s, 6.7, 4.15, 6.0, 2.5, "[hw_trace_link4.png]", fig("hw_trace_link4.png"))
s = new_slide(prs, 15, "Modulation Deep Dive 4A: Digital Shift Keying (FSK & BPSK/QPSK)", "EGR-4164 Ch. 6 theory connecting analog carriers to digital bitstreams", cite="Refs: [6] EGR-4164 Ch. 6; [7] Emona Lab 16 & Lab 17.")
card(s, 0.6, 1.45, 5.9, 5.2, "Frequency-Shift Keying (FSK) [6]", ["Switches carrier between space f_c0 (bit 0) and mark f_c1 (bit 1).", "Viewed as two interleaved ASK signals; MSK sets m_f = Δf·T_b = 0.5.", "Lab 16 Demod: Selective LPF isolates one tone → Envelope Detector → Comparator [7]."])
card(s, 6.8, 1.45, 5.9, 5.2, "Phase-Shift Keying (BPSK / QPSK) [6]", ["Polar data a_k = ±1 switches carrier phase 0/π: φ_PSK(t) = ±A cos(ω_c t).", "BPSK is 'digital DSB-SC'; QPSK uses SINE & COS carriers (2 bits/symbol).", "Lab 17 Channel Noise (-20 dB, -6 dB, 0 dB) exposes the digital BER cliff [7]."])
s = new_slide(prs, 16, "Modulation Deep Dive 4B: Emona 101 Digital FSK / PSK Setup", "Hardware digital keying: Exp. 16 BFSK vs. Exp. 17 BPSK PRBS captures", cite="Refs: [7] Emona Lab 16 Fig. 8 & Lab 17 Fig. 10.")
card(s, 0.6, 1.45, 5.8, 5.2, "Emona ETT-101/C Digital & Channel Blocks [7]", ["SEQUENCE GENERATOR (2,083.3 bps 31-bit MLS PRBS) feeds RF modulator.", "Link 5 (Exp. 16 BFSK): VCO → Tuneable LPF → Rectifier → LPF → MSO24 CSV.", "Link 6 (Exp. 17 BPSK): 100 kHz SINE × Bits → Coherent Product Detector + Noise."])
card(s, 6.7, 1.45, 6.0, 2.5, "Measured Link 5 vs. Link 6 PRBS Telemetry", ["Link 5 (BFSK, 10.0 s CSV): 5.20 Vpp, r = 0.9787 (1s corr), only 0.34% mismatch (7/2,077 bits).", "Link 6 (BPSK + noise, 10.0 s CSV): 7.40 Vpp + 24 spikes, r = 0.8438, 7.37% mismatch (>20× errors)."])
slot(s, 6.7, 4.15, 6.0, 2.5, "[hw_trace_link5_6.png]", fig("hw_trace_link5_6.png"))
s = new_slide(prs, 17, "Theoretical Comparison Across All Modulation Schemes", "Synthesizing bandwidth, power efficiency, receiver type & ASR vulnerability", cite="Compiled from EGR-4164 Lecture Notes [6] & Emona Manual [7].")
table(s, 0.6, 1.5, 12.1, 5.1, [
["Scheme", "RF Bandwidth", "Power Efficiency", "Receiver Type", "Primary Speech / ASR Risk"],
["AM (DSB-FC)", "2B (~8–10 kHz)", "Low (η ≤ 33%)", "Envelope Detector", "Envelope clipping (μ>1); amplitude noise masks consonants."],
["DSB-SC", "2B (~8–10 kHz)", "High (100% sidebands)", "Coherent Product", "LO phase error cos(θ) loss; Δf drift pitch shift."],
["SSB", "B (~4–5 kHz)", "Highest (1 sideband)", "Coherent + Filter", "Passband roll-off attenuates fundamental F0 (<300 Hz)."],
["FM (NBFM)", "2(Δf + B)", "Constant Envelope", "Limiter + ZCD", "Threshold noise below capture SNR; over-deviation clipping."],
["FSK / QPSK", "≈ R_b (MSK/QPSK)", "High (Polar)", "Coherent + Comparator", "Digital 'cliff effect': abrupt ASR collapse at BER > ~1%."]
])
s = new_slide(prs, 18, "Core Hypothesis: Graceful Degradation vs. Digital Cliff Effect", "Why physical modulation choice dictates how foundation ASR models fail", cite="Connects physical communications theory [6] with Semantic Comms.")
card(s, 0.6, 1.45, 5.9, 5.2, "Analog Links: Graceful Degradation", ["Channel noise maps smoothly onto baseband audio amplitude.", "Whisper-small.en uses language context to infer partially masked phonemes.", "WER rises gradually with noise, preserving core sentence meaning."])
card(s, 6.8, 1.45, 5.9, 5.2, "Digital Links: The Threshold 'Cliff Effect'", ["Comparator slices noisy waveforms into discrete 0s and 1s.", "Above SNR threshold, BER ≈ 0 and speech matches clean baseline.", "Below threshold, bit flips corrupt speech frames—causing sudden ASR collapse."])
s = new_slide(prs, 19, "Pre-Flight Software Simulation Results (65 Utterances × 6 Links)", "Software-only DSP verification across all 6 modulation links", tag="PRE-FLIGHT SIMULATION", cite="Software simulation via simulation/simulate_emona_links.py.")
table(s, 0.6, 1.38, 12.1, 3.95, [
["Simulated Condition", "Clips", "WER (%)", "CER (%)", "Fidelity (dB)", "Mean STOI", "F0 RMSE (Hz)", "Energy Corr"],
["clean_digital (Baseline)", "65", "7.13%", "3.77%", "∞ (Ref)", "1.0000", "0.00 Hz", "1.0000"],
["sim_fm_nbfm (Δf = 3.5 kHz)", "65", "6.22%", "3.33%", "19.80 dB", "0.9864", "1.12 Hz", "0.9930"],
["sim_am_normal (m = 0.70)", "65", "7.13%", "3.71%", "18.26 dB", "0.9714", "1.51 Hz", "0.9911"],
["sim_am_overmod (m = 1.35)", "65", "7.01%", "3.66%", "17.52 dB", "0.9626", "1.58 Hz", "0.9909"],
["sim_dsbsc_phase60 (Δφ = 60°)", "65", "7.69%", "4.02%", "17.23 dB", "0.9552", "1.63 Hz", "0.9909"],
["sim_fsk_bfsk (12 kbps PCM)", "65", "31.90%", "20.08%", "4.03 dB", "0.6482", "7.77 Hz", "0.9234"],
["sim_qpsk_cliff (BER = 1.5%)", "65", "35.29%", "24.84%", "4.17 dB", "0.6935", "6.20 Hz", "0.9691"]
])
card(s, 0.6, 5.48, 12.1, 1.35, "Key Pre-Flight Takeaways", ["Analog links stayed resilient (6.22%–7.69% WER, STOI ≥ 0.955, F0 RMSE ≤ 1.63 Hz); FM scored lowest error.", "Digital FSK & QPSK cliffs triggered 4.5×–4.9× WER spikes (31.90%–35.29%), confirming threshold collapse."])
s = new_slide(prs, 20, "Pre-Flight Simulation: WER & STOI Intelligibility Comparison", "Contrasting graceful analog performance against digital cliff degradation", tag="PRE-FLIGHT SIMULATION", cite="Generated by scripts/weeks4_5/6_analyze_metrics_and_plots.py.")
slot(s, 0.8, 1.35, 11.7, 5.4, "[fig1_wer_and_stoi_comparison.png]", fig("fig1_wer_and_stoi_comparison.png"))
s = new_slide(prs, 21, "Pre-Flight Simulation: Prosodic Pitch (F0) & Energy Preservation", "Evaluating paralinguistic cue survival across simulated modulation links", tag="PRE-FLIGHT SIMULATION", cite="Extracted via librosa.pyin and 25 ms RMS energy contours.")
slot(s, 0.8, 1.35, 11.7, 5.4, "[fig2_prosody_f0_preservation.png]", fig("fig2_prosody_f0_preservation.png"))
s = new_slide(prs, 22, "Pre-Flight Simulation: Power Spectral Density (PSD) Comparison", "Frequency-domain comparison of speech formants and high-frequency fricatives", tag="PRE-FLIGHT SIMULATION", cite="Welch PSD comparing clean speech vs. demodulated outputs.")
slot(s, 0.8, 1.35, 11.7, 5.4, "[fig3_psd_spectral_comparison.png]", fig("fig3_psd_spectral_comparison.png"))
s = new_slide(prs, 23, "Emona ETT-101/C Physical Hardware Results (Links 1–6)", "Measured oscilloscope, ASR (Whisper), STOI, F0 & PRBS BER telemetry", tag="HARDWARE MEASUREMENTS", cite="Recorded on Emona ETT-101/C + Tektronix 2 Series MSO (25 kS/s CSV).")
table(s, 0.6, 1.4, 12.1, 4.05, [
["Emona Hardware Link", "Measured Scope / Channel", "WER / Bit Err", "CER", "Fidelity / Corr", "STOI", "Key Finding"],
["Link 1: hw_am_normal", "m = 0.47 (P=7.20, Q=2.60 Vpp)", "Audio pending", "—", "η = 9.95% eff.", "—", "Clean 1.000 Vpp envelope"],
["Link 2: hw_am_overmod", "m > 1.1 (VDC=0 V, Q=0 V)", "Audio pending", "—", "1.500 Vpp clip", "—", "0 V carrier gaps + diode clip"],
["Link 3: hw_dsbsc_locked", "Δφ=0°, 39.76s CSV (7.96 Vpp)", "1.79% WER (n=5)", "0.32%", "r_E = 0.9115", "0.8492", "4/5 clips 0.00% WER on Whisper"],
["Link 4: hw_fm_nbfm", "2.59 kHz ZCD pulses (3.96 Vpp)", "Unrecovered", "—", "0.019 Vrms alt", "—", "Exposed VCO/threshold sensitivity"],
["Link 5: hw_fsk_bfsk", "2,083.3 bps PRBS (5.20 Vpp)", "0.34% mismatch", "—", "r = 0.9787 (1s)", "—", "Clean BFSK recovery above cliff"],
["Link 6: hw_psk_cliff", "2,083.3 bps PRBS + noise", "7.37% mismatch", "—", "r = 0.8438 (1s)", "—", ">20× errors + 24 saturation spikes"]
])
card(s, 0.6, 5.6, 12.1, 1.25, "Physical Bench Summary", ["Link 3 confirmed real RF-to-ASR recovery via scope CSV (1.79% WER); Links 5 vs. 6 reproduced the 20× digital error cliff physically."])
s = new_slide(prs, 24, "Simulation vs. Physical Hardware Comparison", "Bridging Emona MSO24 waveforms with simulated ASR & digital cliff trends", tag="HARDWARE VS SIMULATION", cite="Ref: [1] Shah et al., ICLR 2025; Emona ETT-101/C + MSO24 CSV captures.")
slot(s, 0.6, 1.4, 7.6, 5.35, "[fig5_hw_vs_sim_comparison.png]", fig("fig5_hw_vs_sim_comparison.png"))
card(s, 8.4, 1.4, 4.3, 5.35, "Hardware vs. Ideal DSP Insights", ["Diode Clipping (Link 2): Real VDC=0 V pinches carrier completely shut between words.", "Phase Delay (Link 3): LPF shifts phase (-2.15 dB RMS) yet STOI stays 0.8492 and WER 1.79%.", "Digital Threshold: Link 6 jumps to 7.37% mismatch vs. Link 5 (0.34%), matching QPSK collapse [1]."])
s = new_slide(prs, 25, "Recording Bandwidth Sweep: 3.4 vs. 7.0 vs. 11.5 kHz", "Measured Whisper & STOI impact across 65 Butterworth-filtered utterances", tag="BANDWIDTH ANALYSIS", cite="8th-order zero-phase Butterworth LPF (5_bandwidth_sweep.py) + 24 kHz WAVs.")
table(s, 0.6, 1.4, 12.1, 2.55, [
["Profile", "Cutoff Range", "Measured WER / CER", "Mean STOI / F0", "ASR Impact"],
["Narrowband", "300 Hz – 3.4 kHz", "7.13% WER / 3.52% CER", "STOI 0.9929 | 1.59 Hz", "Attenuates >3.4 kHz fricatives slightly."],
["Wideband", "50 Hz – 7.0 kHz", "6.56% WER / 3.66% CER", "STOI 1.0000 | 1.18 Hz", "Best WER (6.56%): keeps F1–F3 & cuts HF hiss."],
["Fullband", "20 Hz – 11.5 kHz", "8.60% WER / 5.21% CER", "STOI 1.0000 | 0.00 Hz", "Passband near Nyquist preserves minor HF artifacts."]
])
slot(s, 0.6, 4.1, 12.1, 2.8, "[fig7_bandwidth_sweep.png]", fig("fig7_bandwidth_sweep.png"))
s = new_slide(prs, 26, "Prosodic Cue Survival: Pitch (F0), Energy & Pause Structure", "Comparing simulated trends & measured hardware Link 3 F0/energy retention", tag="PROSODY & EXPRESSION", cite="Refs: [2] Tsiamas et al., 2024; [3] Xie et al., 2026.")
slot(s, 0.6, 1.45, 6.6, 5.2, "[fig6_hardware_prosody_and_link3.png]", fig("fig6_hardware_prosody_and_link3.png"))
card(s, 7.4, 1.45, 5.3, 5.2, "Key Prosodic Findings", ["Simulations: FM preserves pitch best (1.12 Hz F0 RMSE); FSK/QPSK fracture F0 (6.2–7.8 Hz).", "HW Link 3 (DSB-SC): Tracks F0 within 2.9–4.6 Hz on 3 speakers (3.30 Hz in plot) & preserves 0.9115 mean energy corr.", "Overmod AM (Link 2): 0 V carrier pinch-off flattens syllable contrast.", "Expressive translation [3] needs FM/coherent analog or low-BER digital."])
s = new_slide(prs, 27, "Live Demonstration Plan (10-Minute Interactive Walkthrough)", "Real-time audio playback, scope CSV decoding & live ASR comparison", tag="LIVE DEMONSTRATION", cite="Structured for the 10-minute demonstration rubric requirement.")
card(s, 0.6, 1.45, 3.8, 5.2, "1. Hardware Scope & CSV (3 Min)", ["Show 4-panel MSO24 CSV captures (Links 3, 4, 5, 6).", "Contrast normal AM (m=0.47) vs. overmod pinch-off (m>1.1) and FSK vs. PSK PRBS."])
card(s, 4.75, 1.45, 3.8, 5.2, "2. Audio A/B Listening (3 Min)", ["Play recovered & simulated speech:", "1) Clean Baseline (7.13% WER)", "2) HW Link 3 DSB-SC (1.79% WER)", "3) Sim FM vs. Overmod AM", "4) Sim FSK/QPSK Cliff (31.9–35.3%)"])
card(s, 8.9, 1.45, 3.8, 5.2, "3. Live ASR & Metrics (4 Min)", ["Run faster-whisper-small.en on HW Link 3 WAV.", "Display real-time transcript, STOI (0.8492), and F0 contour overlay."])
s = new_slide(prs, 28, "System Limitations & Engineering Lessons Learned", "Transparent scope boundaries and practical hardware-software insights", cite="Repo: https://github.com/lily1c/speech-modulation-asr")
card(s, 0.6, 1.45, 5.9, 5.2, "Hardware & Channel Constraints", ["Emona 2 kHz / 8 kHz digital clocks require low-bitrate framing rather than raw 384 kbps PCM.", "Link 4 ZCD hardware showed practical VCO/threshold sensitivity vs. ideal FM math.", "Single fixed ASR model isolates physical modulation cleanly; multi-LLM eval is future work."])
card(s, 6.8, 1.45, 5.9, 5.2, "Key Engineering Lessons", ["Direct MSO24 oscilloscope CSV capture recovered 24 kHz audio cleanly without line-in hardware.", "Two-point sync alignment prevents clock drift over multi-speaker captures.", "Physical diode drops and PRBS eye noise stress-test receivers beyond AWGN models."])
s = new_slide(prs, 29, "Future Extensions: Muse Spark & IEEE Benchmark Roadmap", "Scaling this class testbed into a public benchmark and CommonThread upgrade", cite="Target: IEEE Region 2 SAC / IEEE SLT Workshop.")
card(s, 0.6, 1.45, 5.9, 5.2, "1. Meta Muse Spark Downstream Evaluation", ["Measure how RF modulation errors cascade into cross-lingual translation BLEU/COMET scores, [3].", "Test zero-shot LLM post-ASR correction on clipped AM and narrowband transcripts."])
card(s, 6.8, 1.45, 5.9, 5.2, "2. Public Hugging Face Benchmark & IEEE Paper", ["Release paired clean + Emona RF-degraded WAV corpus on Hugging Face Hub.", "Submit findings to IEEE Region 2 Student Activities Conference or ICASSP/SLT workshops."])
s = new_slide(prs, 30, "Conclusion & IEEE References", "Summary of contributions and cited literature", cite="Repo: https://github.com/lily1c/speech-modulation-asr")
card(s, 0.6, 1.35, 12.1, 2.35, "Summary of Contributions", ["Built an end-to-end Emona ETT-101/C + Python speech & RF CSV testbed spanning AM, DSB-SC, FM, FSK, and PSK.", "Verified analog resilience (6.2%–7.7% sim WER; 1.79% WER / 0.8492 STOI on real Link 3 DSB-SC hardware) vs. FSK/QPSK cliff collapse (31.9%–35.3% sim WER; 20× PRBS error jump on Link 6 hardware).", "Connected EGR-4164 physical modulation theory directly to modern ASR accuracy and prosodic preservation."])
card(s, 0.6, 3.9, 12.1, 3.0, "References (IEEE Format)", [
"[1] M. Shah et al., 'Speech Robust Bench: A robustness benchmark for speech recognition,' in Proc. ICLR, 2025.",
"[2] I. Tsiamas et al., 'Speech is more than words: Do speech-to-text translation systems leverage prosody?' in Proc. WMT, 2024.",
"[3] H. Xie et al., 'Is prosody lost in translation? Fine-grained cross-lingual prosody similarity across languages,' arXiv:2608.27848, 2026.",
"[4] V. Panayotov et al., 'LibriSpeech: An ASR corpus based on public domain audio books,' in Proc. IEEE ICASSP, 2015.",
"[5] A. Conneau et al., 'FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech,' in Proc. IEEE SLT, 2022.",
"[6] G. Chen, 'EGR-4164 Communication Systems Lecture Notes (Ch. 4 & Ch. 6),' Mount Vernon Nazarene Univ., 2026.",
"[7] Emona Instruments, 'Emona Telecoms-Trainer 101 (ETT-101/C) Experiment Manual (Exps. 4, 5, 6, 7, 10, 16, 17),' 2008."
])
out_pptx = os.path.join(ROOT, "presentation", "Speech_Modulation_ASR_Final_Deck.pptx")
prs.save(out_pptx)
print(f"Done! Saved {out_pptx} (30 slides).")
