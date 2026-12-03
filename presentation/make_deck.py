"""Build the 35-slide Speech Recovery, RF Hardware & Neural Receiver defense deck."""

from __future__ import annotations

import os
from slide_helpers import add_title_slide, card, init_prs, new_slide, slot, table, video_demo_box

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANALYSES = os.path.join(ROOT, "simulation", "analysis_outputs")
ASSETS = os.path.join(ROOT, "presentation", "assets")
HW_EV = os.path.join(ROOT, "hardware_evidence")

MAIN_GH = "https://github.com/lily1c/speech-modulation-asr/blob/main"
NEURAL_GH = "https://github.com/lily1c/rf-neural-receiver/blob/main"
TOTAL = 35


def fig(name: str) -> str:
    return os.path.join(ANALYSES, name)


def asset(name: str) -> str:
    return os.path.join(ASSETS, name)


def hw(folder: str, name: str) -> str:
    return os.path.join(HW_EV, folder, name)


def add_link_trio(prs, slide_idx: int, spec: dict) -> int:
    """Render the consistent 3-slide pattern per link: (A) Math + Code + HW, (B) Simulated Waves, (C) Video Demo."""
    tag = spec["tag"]
    cite = spec["cite"]

    # --- Slide A: Theory, Math, GitHub Code Link, and Hardware Bench ---
    s_a = new_slide(
        prs,
        slide_idx,
        spec["title_a"],
        spec["sub_a"],
        tag=tag,
        cite=cite,
        total=TOTAL,
        notes_text=spec["notes_a"],
    )
    card(s_a, 0.55, 1.32, 6.05, 3.35, "Mathematical Formulation & Lab Calculation", spec["math_bullets"], font_pt=11.5)
    card(
        s_a,
        0.55,
        4.82,
        6.05,
        2.05,
        "GitHub Source Code & GNU Radio Flowgraph",
        spec["code_links"],
        font_pt=10.5,
    )

    if spec.get("sim_only"):
        card(s_a, 6.80, 1.32, 5.95, 2.30, "Why Link 4 Uses Simulation + GNU Radio Only", spec["hw_bullets"], font_pt=11.5)
        slot(s_a, 6.80, 3.78, 5.95, 3.09, "[Link 4 Simulated RF & ZCD Analysis]", spec["right_img_1"])
    else:
        card(s_a, 6.80, 1.32, 5.95, 1.95, spec["hw_head"], spec["hw_bullets"], font_pt=11.0)
        if spec.get("right_img_2"):
            slot(s_a, 6.80, 3.40, 2.90, 3.45, "[Board Setup]", spec["right_img_1"])
            slot(s_a, 9.85, 3.40, 2.90, 3.45, "[Scope Trace]", spec["right_img_2"])
        else:
            slot(s_a, 6.80, 3.40, 5.95, 3.45, "[Scope Capture]", spec["right_img_1"])

    # --- Slide B: Simulated Waveforms from Software & GNU Radio Signal Chain ---
    s_b = new_slide(
        prs,
        slide_idx + 1,
        spec["title_b"],
        spec["sub_b"],
        tag=tag,
        cite=f"Generated from {spec['sim_fn']} + data/master/clean/libri_89c6d81d254822430c7c.wav",
        total=TOTAL,
        notes_text=spec["notes_b"],
    )
    slot(s_b, 0.55, 1.25, 12.2, 4.75, f"[{os.path.basename(spec['sim_img'])}]", spec["sim_img"])
    card(s_b, 0.55, 6.08, 12.2, 0.90, "Waveform & Spectral Takeaway", spec["sim_takeaway"], font_pt=11.0)

    # --- Slide C: Audio Running Through Simulation (Video Demo Page) ---
    s_c = new_slide(
        prs,
        slide_idx + 2,
        spec["title_c"],
        spec["sub_c"],
        tag="GNU RADIO LIVE DEMO",
        cite=f"Flowgraph: {spec['grc_path']}",
        total=TOTAL,
        notes_text=spec["notes_c"],
    )
    video_demo_box(
        s_c,
        0.55,
        1.35,
        12.2,
        5.50,
        spec["video_heading"],
        spec["grc_cmd"],
        spec["video_steps"],
    )
    return slide_idx + 3


def main() -> None:
    prs = init_prs()

    # Slide 1: Title
    add_title_slide(
        prs,
        "Speech Recovery, RF Hardware Physics, and Neural Receivers Across 6 Modulation Links",
        "Assol Abasova  |  Mount Vernon Nazarene University\n"
        "EGR-4164 Communication Systems (Dr. Guoyu Chen)  •  Fall 2026\n"
        "Repos: github.com/lily1c/speech-modulation-asr  •  github.com/lily1c/rf-neural-receiver",
        notes_text=(
            "Welcome, everyone. Today I'm presenting a four-tier experimental study connecting classical communication theory "
            "and Emona ETT-101/C physical lab hardware with GNU Radio software simulation, Automatic Speech Recognition (Whisper), "
            "and a custom physics-informed RF Neural Receiver trained on cloud GPUs. Across roughly 35 slides, we will cover theory, "
            "walk step by step through each of the 6 modulation links with code, bench photos, and live simulations, and conclude "
            "with head-to-head AI vs. classical DSP results."
        ),
    )

    # Slide 2: Overview & 4-Tier Architecture
    s = new_slide(
        prs,
        2,
        "End-to-End 4-Tier System Architecture & Project Evolution",
        "Unifying mathematical DSP, physical Emona bench circuits, GNU Radio SDR, and neural RF receivers",
        total=TOTAL,
        notes_text=(
            "Notice how this work evolved beyond a passive speech test. Tier 1 establishes a controlled 65-clip software baseline with fixed "
            "faster-whisper-small.en. Tier 2 validates real Emona ETT-101/C bench hardware with a Tektronix 2 Series MSO oscilloscope, "
            "exposing physical nonlinearities like carrier pinch-off and diode clipping. Tier 3 replicates all 6 links interactively in GNU Radio "
            "Companion so we can sweep every slider knob dynamically. Tier 4 adds our newest contribution: training a compact complex-I/Q "
            "1D Temporal Convolutional Network (RFNeuralRx) on Colab T4 GPU to test whether neural receivers invert channel distortions better than classical DSP."
        ),
    )
    card(s, 0.55, 1.35, 2.9, 5.45, "1. Math DSP Sim", ["65 CC BY 4.0 clips × 6 links (390 WAVs).", "Idealized baseband DSP equations in Python.", "Fixed Whisper-small.en (WER/CER) + STOI/F0/PSD."])
    card(s, 3.65, 1.35, 2.9, 5.45, "2. Emona Hardware", ["Emona ETT-101/C Exps. 4–17 + MSO24.", "Captures real pinch-off, diode drop & BER cliffs.", "1.79% WER on physical Link 3 DSB-SC CSV."])
    card(s, 6.75, 1.35, 2.9, 5.45, "3. GNU Radio (.grc)", ["6 live visual flowgraphs (v3.10.12.0).", "Interactive sliders for m, VDC, Δφ, Δf, noise.", "Real-time virtual scope, FFT & audio output."])
    card(s, 9.85, 1.35, 2.9, 5.45, "4. AI RFNeuralRx", ["Custom dual-head dilated 1D TCN (~140k params).", "Trained on 96 kHz complex I/Q on Colab T4.", "ONNX export + blind 6-link ID (83.3% acc)."])

    # Slide 3: Corpus, Splits & Metrics
    s = new_slide(
        prs,
        3,
        "Standardized Corpus, Speaker-Disjoint Splits & Metrics",
        "65 clean utterances across 10+ speakers ensuring zero train/test leakage",
        cite="Corpus: 50 LibriSpeech test-clean + 15 Google FLEURS en_us (24 kHz mono, CC BY 4.0).",
        total=TOTAL,
        notes_text=(
            "All four tiers pull from one reproducible 65-clip corpus stored at data/master/clean/. "
            "For physical Emona bench captures we concatenated clips with sync chirps to avoid manual recording bias. "
            "For neural receiver training, we enforced a strict speaker-disjoint partition: 46 training clips (7 LibriSpeech speakers + 11 FLEURS), "
            "7 validation clips (1 unseen speaker + 2 FLEURS), and 12 held-out test clips (2 unseen speakers + 2 FLEURS) across all 6 links (72 test captures)."
        ),
    )
    table(
        s,
        0.55,
        1.35,
        12.2,
        2.6,
        [
            ["Evaluation Layer", "Metric / Tool", "What Physical Phenomenon It Captures"],
            ["Semantic / ASR", "WER & CER (faster-whisper-small.en, jiwer)", "Phonetic substitutions (e.g., s/f/th) & word recovery failures."],
            ["Intelligibility & Quality", "STOI (pystoi) & Normalized SNR (dB)", "Sub-band intelligibility plus clipping/noise vs. phase invariance."],
            ["Prosody & Spectrum", "F0 RMSE (librosa.pyin), Energy r, Welch PSD", "Whether carrier offset or filtering warps pitch & formants."],
            ["RF AI & Systems", "Blind Link Acc (6-class) & Latency (ms/clip)", "Autonomous modulation sensing and real-time inference feasibility."],
        ],
    )
    card(s, 0.55, 4.15, 5.95, 2.65, "Speaker-Disjoint Split (rf-neural-receiver)", [
        "Train: 46 clips (276 pairs/epoch, dynamic RF params).",
        "Validation: 7 unseen clips × 6 links = 42 pairs.",
        "Held-Out Test: 12 unseen clips × 6 links = 72 pairs.",
        ("Split Manifest", f"{NEURAL_GH}/data/rf_dataset/splits.json"),
    ], font_pt=11.0)
    card(s, 6.80, 4.15, 5.95, 2.65, "Core ASR & Acoustic Code Links", [
        ("Pre-Flight DSP Links", f"{MAIN_GH}/simulation/simulate_emona_links.py"),
        ("Whisper Evaluator", f"{MAIN_GH}/scripts/4_evaluate_local_whisper.py"),
        ("STOI / F0 / PSD Scripts", f"{MAIN_GH}/scripts/weeks4_5/6_analyze_metrics_and_plots.py"),
    ], font_pt=11.0)

    # Slide 4: RF Theory Foundations
    s = new_slide(
        prs,
        4,
        "Theoretical Foundations: Analog Physics, Digital Cliffs & I/Q",
        "Why modulation physics controls the Sim-to-Real gap for both humans and Speech AI",
        cite="Refs: EGR-4164 Ch. 4 & Ch. 6; Speech Robust Bench (ICLR 2025).",
        total=TOTAL,
        notes_text=(
            "Before looking at individual links, let's establish four theoretical rules that govern everything we measure today. "
            "First, every passband RF signal reduces to complex baseband I + jQ, where amplitude carries AM, phase carries DSB-SC/PSK, "
            "and instantaneous phase derivative carries FM/FSK. Second, analog schemes degrade smoothly with SNR, while digital schemes collapse "
            "abruptly below threshold. Third, real analog circuits introduce nonlinearities—like carrier pinch-off and diode forward voltage drop—that ideal "
            "AWGN software benchmarks completely miss."
        ),
    )
    card(s, 0.55, 1.35, 5.95, 2.60, "Complex Baseband Signal Model", [
        "r(t) = Re{ z(t) · e^(j2π f_c t) },  z(t) = I(t) + j Q(t).",
        "Envelope = |z(t)| = √(I² + Q²); Instantaneous Phase = atan2(Q, I).",
        "Instantaneous Frequency Deviation = (1/2π) · d/dt angle(z(t)).",
    ])
    card(s, 6.80, 1.35, 5.95, 2.60, "The Sim-to-Real Hardware Gap", [
        "Idealized DSP scales waveforms cleanly with synthetic Gaussian noise.",
        "Physical Emona boards exhibit DC bias drift (VDC=0 V), diode drops,",
        "limiter saturation, passband group delay, and burst PRBS spikes.",
    ])
    card(s, 0.55, 4.15, 5.95, 2.65, "Graceful Analog Degradation", [
        "Noise adds proportionally to demodulated audio (AM, DSB-SC, FM).",
        "Foundation ASR (Whisper) uses language context across minor static.",
    ])
    card(s, 6.80, 4.15, 5.95, 2.65, "Abrupt Digital Threshold Cliff", [
        "Comparator slices noisy symbols into discrete bits (FSK, BPSK).",
        "Past ~1% BER, bit flips shatter 4/8-bit PCM samples simultaneously.",
    ])

    # Slide 5: Roadmap Across the 6 Links
    s = new_slide(
        prs,
        5,
        "EGR-4164 Theory & Emona Lab Map Across All 6 Links",
        "Each upcoming link presents: (1) Math & Code + Hardware, (2) Simulated Waves, (3) Live GNU Radio Demo",
        cite="SSB & ASK were dropped from scope; Link 4 FM focuses strictly on simulation + GNU Radio.",
        total=TOTAL,
        notes_text=(
            "This roadmap summarizes the six links we are about to inspect one by one. For Links 1, 2, 3, 5, and 6 we pair the course math "
            "and GitHub Python implementations directly with our physical Emona wiring and Tektronix scope captures. As planned, Link 4 FM "
            "focuses strictly on mathematical simulation and our GNU Radio Companion VCO+ZCD flowgraph without hardware board photos."
        ),
    )
    table(
        s,
        0.55,
        1.38,
        12.2,
        5.35,
        [
            ["Link", "Scheme", "Emona Manual", "Hardware Evidence", "Python Simulation + GNU Radio (.grc)"],
            ["Link 1", "Normal AM (m ≈ 0.47–0.70)", "Exps. 4 & 6", "Board wiring + MSO24 envelope photo", "sim_am() + link1_am_normal.grc"],
            ["Link 2", "Overmodulated AM (m > 1.1)", "Exps. 4 & 6", "Shared AM board + pinch-off scope photo", "sim_am(1.35) + link2_am_overmod.grc"],
            ["Link 3", "Coherent DSB-SC (Δφ = 0° / 60°)", "Exps. 5 & 7", "DSB-SC board + scope + 1.79% WER CSV", "sim_dsbsc() + link3_dsbsc_coherent.grc"],
            ["Link 4", "Narrowband FM (VCO + ZCD)", "Exp. 10 (Sim)", "Simulation & GNU Radio only (no HW deck)", "sim_fm() + link4_fm_vco_zcd.grc"],
            ["Link 5", "Binary FSK (BFSK, 2.08 kbps)", "Exp. 16", "Shared digital board + 10:39 AM PRBS scope", "sim_fsk_bfsk() + link5_fsk_bfsk.grc"],
            ["Link 6", "Coherent PSK Cliff (BPSK)", "Exp. 17", "Shared digital board + 10:51 AM cliff scope", "sim_qpsk_cliff() + link6_psk_bpsk_cliff.grc"],
        ],
        font_pt=10.5,
    )

    # === 6 LINKS × 3 SLIDES EACH (Slides 6–23) ===
    links_data = [
        # Link 1
        {
            "tag": "LINK 1 • NORMAL AM",
            "cite": "Refs: EGR-4164 Ch. 4; Emona Exps. 4 & 6; hw_am_normal.",
            "title_a": "Link 1 (Normal AM): Theory, Python Code & Emona Hardware",
            "sub_a": "Uncoherent envelope detection trading >90% carrier overhead for simple hardware",
            "math_bullets": [
                "φ_AM(t) = [A + m(t)] cos(ω_c t) = A [1 + μ · x_norm(t)] cos(ω_c t).",
                "Scope Modulation Index: m = (P − Q)/(P + Q) = (7.20 − 2.60)/(7.20 + 2.60) = 0.47 (cal. 0.64).",
                "Carrier Power Efficiency: η = m² / (2 + m²) = 0.47² / 2.2209 = 9.95% (~90% power in carrier).",
                "RC Envelope Filter Constraint: 1/ω_c ≪ RC ≪ 1/(2πB) to kill 100 kHz ripple without slurring speech.",
            ],
            "code_links": [
                ("sim_am() Math (lines 22–27)", f"{MAIN_GH}/simulation/simulate_emona_links.py#L22-L27"),
                ("IQ Baseband Link (links.py)", f"{NEURAL_GH}/src/rf_rx/links.py#L140-L150"),
                ("GNU Radio Flowgraph", f"{MAIN_GH}/gnuradio/link1_am_normal.grc"),
            ],
            "hw_head": "Emona Exps. 4 & 6 Bench Setup (Link 1)",
            "hw_bullets": [
                "SPEECH + VARIABLE DCV (CW) → ADDER → MULTIPLIER (Y) × 100 kHz SINE (X) → Diode & RC LPF.",
                "Real speech crest factor forced m ≈ 0.47 to avoid peak clipping; Ch 1 = 1.200 Vpp smooth.",
            ],
            "right_img_1": hw("hw_am_normal", "hw_am_normal_board_01.jpg"),
            "right_img_2": hw("hw_am_normal", "hw_am_normal_scope_envelope.jpg"),
            "notes_a": (
                "Starting with Link 1, Normal Amplitude Modulation. Mathematically, we add a DC carrier bias A so the signal never crosses zero, "
                "allowing a simple diode rectifier and RC lowpass filter—no carrier recovery needed. Notice what we actually calculated from our "
                "Tektronix scope in Emona Exp 4 & 6: peak envelope P=7.20 Vpp and waist Q=2.60 Vpp gives m=0.47, meaning carrier power efficiency η "
                "is only 9.95%—90% of transmitted power goes into the unmodulated carrier! Right side shows our patched Emona board and clean 1.20 Vpp scope trace."
            ),
            "title_b": "Link 1 (Normal AM): Simulated Waveforms & Spectrum",
            "sub_b": "96 kHz complex baseband envelope, 24 kHz speech recovery & Welch PSD (SNR = 22 dB)",
            "sim_fn": "simulate_emona_links.py:sim_am(m=0.70)",
            "sim_img": asset("link1_am_normal.png"),
            "sim_takeaway": [
                "Continuous envelope |I+jQ| tracks speech cleanly above zero; classical envelope detection achieves STOI = 0.9714 & 7.13% WER across 65 clips.",
                "Welch PSD closely matches clean speech formants up to the 4.2 kHz LPF cutoff, losing only weak >4.5 kHz fricatives.",
            ],
            "notes_b": (
                "Here is our software simulation of Link 1 running clean utterance libri_89c6d81d254822430c7c.wav. In the top-left plot, notice "
                "the orange envelope stays well above 0.25 normalized amplitude—no carrier zero-crossings occur. Consequently, top-right recovered "
                "audio overlaps clean speech closely, giving STOI 0.9714 and 7.13% WER identical to clean digital baseline."
            ),
            "title_c": "Link 1 (Normal AM): Live Audio-Through-Simulation Demo",
            "sub_c": "GNU Radio Companion interactive playback with live Modulation Depth & VDC sliders",
            "grc_path": "gnuradio/link1_am_normal.grc",
            "video_heading": "Link 1: Normal AM Speech Playback & Live Scope",
            "grc_cmd": "gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link1_am_normal.grc",
            "video_steps": [
                "Verify continuous 100 kHz AM envelope on QT Time Sink.",
                "Sweep Speech Gain slider (m = 0.30 → 0.85) & hear audio clarity.",
                "Check Audio Sink playback matches clean reference intelligibility.",
            ],
            "notes_c": (
                "In this demonstration video, we run speech directly through link1_am_normal.grc inside GNU Radio Companion. Watch the QT GUI "
                "envelope remain continuous while adjusting modulation index m and channel noise interactively, confirming clear speech playback."
            ),
        },
        # Link 2
        {
            "tag": "LINK 2 • OVERMOD AM",
            "cite": "Refs: EGR-4164 Ch. 4; Emona Exps. 4 & 6; hw_am_overmod.",
            "title_a": "Link 2 (Overmodulated AM): Pinch-Off Math, Code & Hardware",
            "sub_a": "Exposing the Sim-to-Real gap when VDC = 0 V pinches the carrier shut",
            "math_bullets": [
                "When μ > 1 (or VDC = 0 V), A + m(t) swings negative → carrier undergoes 180° phase reversals.",
                "Ideal envelope detector outputs |1 + μ·x(t)| − mean, folding negative excursions upward (harmonic distortion).",
                "Hardware Measurement: VDC = 0 V → P = 1.520 Vpp bursts, minimum waist Q = 0.000 Vpp (flat 0 V gaps).",
                "Diode forward-drop rectifies & bottom-clips recovered speech (1.500 Vpp distorted waveform).",
            ],
            "code_links": [
                ("sim_am(mod_index=1.35)", f"{MAIN_GH}/simulation/simulate_emona_links.py#L96"),
                ("IQ Pinch-Off Synth (links.py)", f"{NEURAL_GH}/src/rf_rx/links.py#L140-L147"),
                ("GNU Radio Flowgraph", f"{MAIN_GH}/gnuradio/link2_am_overmod.grc"),
            ],
            "hw_head": "Emona Hardware Lesson (Link 2 Scope vs. Math)",
            "hw_bullets": [
                "Same AM Emona patch setup (hw_am_normal_board_01.jpg) with VARIABLE DCV turned fully CCW (0 V).",
                "Scope confirms carrier shuts completely off between syllables (Ch 2: 5.20 Vpp burst) & Ch 1 (1.92 Vpp) clips.",
            ],
            "right_img_1": hw("hw_am_overmod", "hw_am_overmod_scope_pinchoff.jpg"),
            "right_img_2": hw("hw_am_normal", "hw_am_normal_board_01.jpg"),
            "notes_a": (
                "Link 2 was our first major hardware revelation. In software, peak normalization disguised overmodulation at m=1.35 (leaving Whisper WER "
                "at 7.01%). On the real Emona board, turning VDC down to 0 V caused complete carrier pinch-off: Q drops to 0.000 V, leaving flat zero-volt gaps "
                "between speech bursts and visible bottom clipping on Ch 1 from the physical diode forward drop. An I/Q neural receiver can see those "
                "180-degree phase flips and unwrap what the classical diode rectifies away."
            ),
            "title_b": "Link 2 (Overmodulated AM): Simulated Pinch-Off & Distortion",
            "sub_b": "Envelope hits zero crossings & harmonic folds appear across 1–4 kHz PSD",
            "sim_fn": "simulate_emona_links.py:sim_am(m=1.35)",
            "sim_img": asset("link2_am_overmod.png"),
            "sim_takeaway": [
                "Notice |I+jQ| touches 0 V during strong negative voice peaks, creating false double-frequency ripples in envelope recovery.",
                "Classical software WER masked this (7.01% vs 7.13%) due to post-sim normalization, whereas hardware exposed true diode clipping.",
            ],
            "notes_b": (
                "On the simulated waveforms for Link 2, look closely at the 60 ms RF zoom when the speech syllable peaks—the orange envelope hits zero "
                "and bounces back upward. In the Welch PSD below, nonlinear rectification lifts spurious harmonic energy relative to Link 1."
            ),
            "title_c": "Link 2 (Overmodulated AM): Live Pinch-Off Simulation Video",
            "sub_c": "Dialing VDC from 1.0 V down to 0.0 V live in GNU Radio Companion",
            "grc_path": "gnuradio/link2_am_overmod.grc",
            "video_heading": "Link 2: Live Overmodulation & Diode Clipping Demo",
            "grc_cmd": "gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link2_am_overmod.grc",
            "video_steps": [
                "Watch RF carrier pinch to 0 V when Carrier DC Offset slider hits 0.0 V.",
                "Observe rectified waveform flattening on QT Time Sink.",
                "Listen to raspy harmonic distortion added to recovered speech.",
            ],
            "notes_c": (
                "This live GNU Radio video demonstrates carrier pinch-off interactively using link2_am_overmod.grc. As we drop the DC bias slider to zero, "
                "you can simultaneously see the RF envelope pinch off on the scope and hear the raspy diode-rectification artifacts."
            ),
        },
        # Link 3
        {
            "tag": "LINK 3 • COHERENT DSB-SC",
            "cite": "Refs: EGR-4164 Ch. 4; Emona Exps. 5 & 7; hw_dsbsc_locked (1.79% WER).",
            "title_a": "Link 3 (Coherent DSB-SC): Math, Python Code & Physical ASR Win",
            "sub_a": "100% power efficiency via carrier suppression — sensitive to LO phase error cos(Δφ)",
            "math_bullets": [
                "φ_DSB-SC(t) = m(t) cos(ω_c t) — zero DC carrier, 100% power efficiency in sidebands.",
                "Coherent Product Detector: e(t) = m(t)cos(ω_c t)·2cos(ω_c t + Δφ) → LPF → m(t) cos(Δφ).",
                "Phase Error Sensitivity: Δφ = 60° loses 50% amplitude (-6 dB); Δφ = 90° causes complete null!",
                "Frequency Error Δf > 30 Hz induces beat warble ('Donald Duck' harmonic shift).",
            ],
            "code_links": [
                ("sim_dsbsc() Math (lines 29–33)", f"{MAIN_GH}/simulation/simulate_emona_links.py#L29-L33"),
                ("Complex CFO/Phase Synth", f"{NEURAL_GH}/src/rf_rx/links.py#L148-L157"),
                ("GNU Radio Flowgraph", f"{MAIN_GH}/gnuradio/link3_dsbsc_coherent.grc"),
            ],
            "hw_head": "Physical Emona Exp. 5 & 7 + Whisper Recovery",
            "hw_bullets": [
                "2× MULTIPLIER + PHASE SHIFTER ('stolen' LO) → TUNEABLE LPF → 39.76 s Tektronix CSV.",
                "Sliced 5 clips: 1.79% WER (4/5 clips at 0.00% WER!), 0.32% CER, STOI = 0.8492, E_corr = 0.9115.",
            ],
            "right_img_1": hw("hw_dsbsc_phase60", "hw_dsbsc_board_01.jpg"),
            "right_img_2": hw("hw_dsbsc_phase60", "hw_dsbsc_scope_coherent.jpg"),
            "notes_a": (
                "Link 3 eliminates wasted carrier power completely: φ(t) = m(t)cos(ω_c t). Because phase flips 180 degrees at every audio zero crossing, "
                "a diode envelope detector fails—you MUST use a coherent product detector multiplied by a synchronized local oscillator. Any phase offset Δφ "
                "scales output by cos(Δφ). On the Emona board (Exps 5 & 7), we locked the LO via Phase Shifter and captured 39.76 seconds of real RF-to-audio "
                "via Tektronix CSV—achieving 1.79% WER across 5 clips with 4 clips at 0.00% error!"
            ),
            "title_b": "Link 3 (Coherent DSB-SC): Simulated Waveforms & Phase Loss",
            "sub_b": "Linearly polarized I/Q constellation rotation at Δφ = 60° and 24 kHz recovery",
            "sim_fn": "simulate_emona_links.py:sim_dsbsc(phase_deg=60.0)",
            "sim_img": asset("link3_dsbsc_phase.png"),
            "sim_takeaway": [
                "Notice both I (blue) and Q (teal) oscillate proportionally in linear lock along the rotated carrier angle Δφ = 60°.",
                "Fixed-LO classical DSP drops to SNR = -3.00 dB under random CFO/phase error, making DSB-SC prime territory for RFNeuralRx.",
            ],
            "notes_b": (
                "In software simulation at 60-degree phase error, look at the RF plot: both In-Phase and Quadrature components carry scaled copies "
                "of the speech signal because the channel rotated the constellation away from the real axis. Fixed-phase classical detection throws away "
                "the Quadrature projection, whereas our upcoming neural receiver captures both I and Q jointly."
            ),
            "title_c": "Link 3 (DSB-SC): Live Phase-Shifter Simulation Demo",
            "sub_c": "Sweeping LO Phase Error (0° → 90° null) live in GNU Radio Companion",
            "grc_path": "gnuradio/link3_dsbsc_coherent.grc",
            "video_heading": "Link 3: Live Coherent Product Detector & Phase Sweep",
            "grc_cmd": "gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link3_dsbsc_coherent.grc",
            "video_steps": [
                "Start at Δφ = 0° for crisp speech recovery.",
                "Drag LO Phase Error slider toward 60° and 90° to watch cos(Δφ) null.",
                "Observe recovered amplitude collapse on QT Time & Frequency Sinks.",
            ],
            "notes_c": (
                "This live GNU Radio recording sweeps the LO Phase Error slider from 0° to 90° inside link3_dsbsc_coherent.grc, proving the exact cos(Δφ) "
                "coherent fading null learned in Emona Exp 7 before shifting to FM."
            ),
        },
        # Link 4 (FM — Simulation & GNU Radio ONLY, NO HARDWARE STUFF)
        {
            "tag": "LINK 4 • NARROWBAND FM (SIM ONLY)",
            "cite": "Refs: EGR-4164 Ch. 4 (4.5–4.10); Carson's Rule; Simulation & GNU Radio only.",
            "sim_only": True,
            "title_a": "Link 4 (Narrowband FM): Theory, Python Code & Simulation Scope",
            "sub_a": "Constant-envelope angle modulation trading extra RF bandwidth for amplitude noise rejection",
            "math_bullets": [
                "φ_FM(t) = A cos[ ω_c t + k_f ∫ m(α) dα ]; instantaneous frequency f_i(t) = f_c + (k_f/2π)·m(t).",
                "Carson's Rule Bandwidth: B_FM = 2(Δf + B) = 2B(β + 1), where deviation ratio β = Δf / B.",
                "Simulated Parameters: Δf = 3.5 kHz, speech BW B ≈ 4.5 kHz → B_FM ≈ 16 kHz, SNR = 28 dB.",
                "Quadrature Discriminator: ω_hat[n] = angle( z[n] · conj(z[n−1]) ) recovers baseband speech.",
            ],
            "code_links": [
                ("sim_fm() Math (lines 35–40)", f"{MAIN_GH}/simulation/simulate_emona_links.py#L35-L40"),
                ("Complex FM + Discriminator", f"{NEURAL_GH}/src/rf_rx/classical_demod.py#L43-L52"),
                ("GNU Radio VCO + ZCD", f"{MAIN_GH}/gnuradio/link4_fm_vco_zcd.grc"),
            ],
            "hw_bullets": [
                "Link 4 is evaluated strictly via Python simulation & GNU Radio VCO+ZCD flowgraph (no hardware photos included).",
                "Achieved best pre-flight speech quality: 6.22% WER (even lower than clean baseline), STOI = 0.9864, F0 RMSE = 1.12 Hz.",
            ],
            "right_img_1": fig("fig1_wer_and_stoi_comparison.png"),
            "notes_a": (
                "Link 4 moves from amplitude modulation to angle modulation—Narrowband FM. Notice we are skipping hardware setup photos for Link 4 and "
                "presenting strictly our theoretical math, Python simulation, and GNU Radio VCO plus Zero-Crossing Detector flowgraph. Because carrier "
                "amplitude A stays constant, additive channel noise cannot corrupt envelope peaks. In our 65-clip software simulation at 3.5 kHz deviation, "
                "NBFM scored the strongest intelligibility (STOI = 0.9864), lowest pitch error (F0 RMSE = 1.12 Hz), and best ASR accuracy (6.22% WER)."
            ),
            "title_b": "Link 4 (Narrowband FM): Simulated Waveforms & Constant Envelope",
            "sub_b": "Constant |I+jQ| = 1.0 envelope with phase modulation & wide 4.5 kHz formant retention",
            "sim_fn": "simulate_emona_links.py:sim_fm(freq_dev_hz=3500)",
            "sim_img": asset("link4_fm_nbfm.png"),
            "sim_takeaway": [
                "Orange RF envelope |I+jQ| stays flat around 1.0 while I and Q trade energy smoothly via cos/sin phase trajectories.",
                "Notice Welch PSD preserves speech formants cleanly out to 4.5 kHz, explaining FM's 1.12 Hz F0 RMSE and 0.9543 STOI under test.",
            ],
            "notes_b": (
                "Look at the top-left plot of Link 4: unlike Links 1–3 where amplitude moved with voice, here the orange magnitude |I+jQ| stays completely constant "
                "except minor AWGN ripple, while I and Q rotate around the unit circle as speech modulates instantaneous frequency."
            ),
            "title_c": "Link 4 (FM VCO + ZCD): Live GNU Radio Simulation Demo",
            "sub_c": "Real-time VCO modulator -> Limiter -> 12.5 µs ZCD pulse train -> 4.5 kHz LPF",
            "grc_path": "gnuradio/link4_fm_vco_zcd.grc",
            "video_heading": "Link 4: Simulated FM VCO + ZCD Speech Flowgraph",
            "grc_cmd": "gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link4_fm_vco_zcd.grc",
            "video_steps": [
                "Observe constant-envelope VCO output on frequency/time sinks.",
                "Sweep VCO Deviation (500 → 15,000 Hz/V) to hear modulation clarity vs. bandwidth.",
                "Listen to recovered speech after 4.5 kHz baseband LPF.",
            ],
            "notes_c": (
                "Here is the live Link 4 simulation in link4_fm_vco_zcd.grc. Even without physical FM hardware captures in the slides, GNU Radio lets us "
                "sweep VCO frequency deviation live and hear how wide passband FM preserves vocal fricatives."
            ),
        },
        # Link 5
        {
            "tag": "LINK 5 • DIGITAL BFSK",
            "cite": "Refs: EGR-4164 Ch. 6; Emona Exp. 16; hw_fsk_bfsk_raw.csv (0.34% mismatch).",
            "title_a": "Link 5 (Binary FSK): Theory, Python Code & Emona Hardware",
            "sub_a": "Non-coherent orthogonal tone keying bridging analog FM to digital bitstreams",
            "math_bullets": [
                "s_FSK(t) switches between space frequency f_0 (bit 0) and mark f_1 (bit 1) every bit period T_b.",
                "MSK sets minimum orthogonal deviation index m_f = Δf·T_b = 0.5.",
                "Speech Pipeline: 6–8 kHz quantized PCM → orthogonal tone pair → AWGN → non-coherent energy detector.",
                "Hardware Measurement (Exp. 16): 2,083.3 bps PRBS → 5.20 Vpp, r = 0.9787, only 0.34% bit mismatch.",
            ],
            "code_links": [
                ("sim_fsk_bfsk() Math (lines 52–81)", f"{MAIN_GH}/simulation/simulate_emona_links.py#L52-L81"),
                ("Non-Coherent Matched Filter", f"{NEURAL_GH}/src/rf_rx/classical_demod.py#L55-L71"),
                ("GNU Radio Flowgraph", f"{MAIN_GH}/gnuradio/link5_fsk_bfsk.grc"),
            ],
            "hw_head": "Emona Exp. 16 Hardware Bench (10:39 AM Capture)",
            "hw_bullets": [
                "SEQUENCE GENERATOR (PRBS) → VCO FSK → TUNEABLE LPF (ASK conversion) → Rectifier → Comparator.",
                "Scope confirms crisp rail-to-rail 5 Vpp digital PRBS edges cleanly tracking the filtered envelope.",
            ],
            "right_img_1": hw("hw_fsk_bfsk", "hw_fsk_board_01.jpg"),
            "right_img_2": hw("hw_fsk_bfsk", "hw_fsk_scope_prbs.jpg"),
            "notes_a": (
                "Link 5 crosses into digital communications using Binary Frequency-Shift Keying from Emona Exp 16. Speech must first be quantized into bits, "
                "then mapped to two orthogonal complex tones. On the physical Emona bench, using a 2,083.3 bps 31-bit PRBS sequence, the comparator recovered "
                "a clean rail-to-rail 5.20 Vpp digital stream with 0.9787 1-second periodicity correlation and only 0.34% bit mismatch (7 out of 2,077 bits)."
            ),
            "title_b": "Link 5 (Binary FSK): Simulated Digital Quantization & Cliff Noise",
            "sub_b": "4-sample BFSK complex symbol blocks at 96 kHz & impulse glitches in quantized speech",
            "sim_fn": "simulate_emona_links.py:sim_fsk_bfsk(snr_db=3.5)",
            "sim_img": asset("link5_fsk_bfsk.png"),
            "sim_takeaway": [
                "Notice uniform RF symbol blocks in the 12 ms window, while rare bit errors inject spiky quantization clicks in speech (31.90% WER, STOI 0.6482).",
                "PSD shows narrowband roll-off around ~3.5 kHz from reduced-rate digital voice framing.",
            ],
            "notes_b": (
                "Look at the 12-millisecond zoom for Link 5: unlike smooth analog waves, baseband signals now hold constant across discrete 4-sample symbol blocks. "
                "Even a ~0.5% to 1% bit-error rate hits most-significant PCM bits occasionally, causing sharp clicks that spike Whisper WER from ~7% to 31.90%."
            ),
            "title_c": "Link 5 (Binary FSK): Live GNU Radio Simulation Demo",
            "sub_c": "Tuning LPF cutoff & comparator threshold to watch ASK conversion and threshold errors",
            "grc_path": "gnuradio/link5_fsk_bfsk.grc",
            "video_heading": "Link 5: Live BFSK → LPF → Comparator PRBS Demo",
            "grc_cmd": "gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link5_fsk_bfsk.grc",
            "video_steps": [
                "Inspect clean BFSK two-tone spectrum on QT Frequency Sink.",
                "Sweep Tuneable LPF Cutoff to convert FSK into detectable ASK.",
                "Increase Channel Noise to trigger bit-flip bursts past comparator threshold.",
            ],
            "notes_c": (
                "In link5_fsk_bfsk.grc, watch how tuning the Tuneable LPF isolates one FSK tone into an ASK envelope before rectification and slicing, "
                "mirroring our exact Emona Experiment 16 hardware setup."
            ),
        },
        # Link 6
        {
            "tag": "LINK 6 • PSK DIGITAL CLIFF",
            "cite": "Refs: EGR-4164 Ch. 6; Emona Exp. 17; hw_psk_cliff_raw.csv (7.37% mismatch).",
            "title_a": "Link 6 (Coherent PSK Cliff): Theory, Code & Hardware Degradation",
            "sub_a": "Antipodal polar keying ±A cos(ω_c t) — >20× higher hardware BER under channel noise",
            "math_bullets": [
                "BPSK uses polar bits a_k ∈ {−1, +1}: φ_PSK(t) = a_k A cos(ω_c t) ('digital DSB-SC').",
                "Theoretical AWGN BER = Q(√(2 E_b / N_0)), steep waterfall curve → sudden 'cliff effect'.",
                "With LO phase offset Δφ, coherent decision SNR scales by cos²(Δφ).",
                "Hardware Exp. 17 (10:51 AM): 7.40 Vpp + 24 saturation spikes, r = 0.8438, 7.37% bit mismatch (>20× Link 5!).",
            ],
            "code_links": [
                ("sim_qpsk_cliff() Math (lines 42–50)", f"{MAIN_GH}/simulation/simulate_emona_links.py#L42-L50"),
                ("Hard BPSK Slicer (classical_demod.py)", f"{NEURAL_GH}/src/rf_rx/classical_demod.py#L74-L86"),
                ("GNU Radio Flowgraph", f"{MAIN_GH}/gnuradio/link6_psk_bpsk_cliff.grc"),
            ],
            "hw_head": "Emona Exp. 17 Hardware Bench (10:51 AM Capture)",
            "hw_bullets": [
                "Shared digital bench (hw_fsk_board_01.jpg) adding NOISE GENERATOR + PHASE SHIFTER.",
                "Tektronix screen confirms noisy ±4 V analog excursion and ringing/overshoot spikes on Ch 2.",
            ],
            "right_img_1": hw("hw_psk_cliff", "hw_psk_scope_cliff.jpg"),
            "right_img_2": hw("hw_fsk_bfsk", "hw_fsk_board_01.jpg"),
            "notes_a": (
                "Link 6 tests coherent Phase-Shift Keying under noise stress from Emona Exp 17. BPSK achieves optimal antipodal spacing in theory, but under "
                "physical channel noise and phase error on the bench, look at our 10:51 AM Tektronix trace: noisy ±4 V peaks, ringing, 24 saturation spikes, "
                "and 7.37% PRBS repeat mismatch—more than 20 times higher error rate than Link 5 BFSK! That triggers the digital cliff in speech ASR."
            ),
            "title_b": "Link 6 (PSK Cliff): Simulated Waveform & Noise Floor Collapse",
            "sub_b": "1.5% BER impulse noise flattens spectrum above 3 kHz & drives WER to 35.29%",
            "sim_fn": "simulate_emona_links.py:sim_qpsk_cliff(ber=0.015)",
            "sim_img": asset("link6_psk_cliff.png"),
            "sim_takeaway": [
                "Bit-error spikes raise wideband noise floor across 0–8 kHz PSD, pulling classical uncalibrated BPSK down to STOI = 0.5067 and 35.29% WER.",
                "Demonstrates worst-case failure threshold for uncoded digital speech.",
            ],
            "notes_b": (
                "In software simulation, even a 1.5% bit error rate flips PCM bits violently, raising the broadband noise floor across the entire spectrum and "
                "pushing Whisper WER to 35.29%. On our uncalibrated phase-shifted I/Q test split, classical BPSK slicing drops all the way to 0.5067 STOI."
            ),
            "title_c": "Link 6 (PSK Cliff): Live GNU Radio Noise-Cliff Demo",
            "sub_c": "Sweeping RX Phase Shifter & Channel Noise past the regenerative threshold",
            "grc_path": "gnuradio/link6_psk_bpsk_cliff.grc",
            "video_heading": "Link 6: Live BPSK Noise Cliff & Phase Shifter Demo",
            "grc_cmd": "gnuradio-companion /Users/assabasova/speech-modulation-asr/gnuradio/link6_psk_bpsk_cliff.grc",
            "video_steps": [
                "Observe clean BPSK constellation/waveform at 0 dB noise & 0° RX phase.",
                "Sweep RX Phase Shifter and boost Channel Noise to cross the digital cliff.",
                "Watch bit-flip jitter explode on the virtual oscilloscope.",
            ],
            "notes_c": (
                "Finally, in link6_psk_bpsk_cliff.grc, sweeping Channel Noise and RX Phase Shifter lets us cross the digital cliff interactively and watch clean "
                "PRBS square waves break down just like our 10:51 AM Tektronix bench capture."
            ),
        },
    ]

    next_idx = 6
    for spec in links_data:
        next_idx = add_link_trio(prs, next_idx, spec)

    # --- Slide 24: Pre-Flight Simulation Summary ---
    s = new_slide(
        prs,
        24,
        "Pre-Flight Software Simulation Results (65 Clips × 6 Links)",
        "Baseline WER, CER, STOI, and Prosodic Pitch (F0) before hardware & neural tests",
        tag="PRE-FLIGHT SIMULATION",
        cite="Evaluated with fixed faster-whisper-small.en (cpu, int8, temp=0.0).",
        total=TOTAL,
        notes_text=(
            "Pulling all 6 simulated baselines together across all 65 utterances (390 WAVs): every analog link remained resilient between 6.22% and 7.69% WER "
            "with STOI above 0.955 and pitch RMSE under 1.63 Hz. By contrast, both digital threshold conditions—FSK and the 1.5% BER cliff—suffered a sharp "
            "4.5× to 4.9× WER surge up to 31.90% and 35.29%, proving the analog graceful degradation vs. digital cliff hypothesis."
        ),
    )
    table(
        s,
        0.55,
        1.32,
        12.2,
        3.95,
        [
            ["Simulated Condition", "Clips", "WER (%)", "CER (%)", "Fidelity (dB)", "Mean STOI", "F0 RMSE (Hz)", "Energy r"],
            ["clean_digital (Baseline)", "65", "7.13%", "3.77%", "∞ (Ref)", "1.0000", "0.00 Hz", "1.0000"],
            ["sim_fm_nbfm (Δf = 3.5 kHz)", "65", "6.22%", "3.33%", "19.80 dB", "0.9864", "1.12 Hz", "0.9930"],
            ["sim_am_normal (m = 0.70)", "65", "7.13%", "3.71%", "18.26 dB", "0.9714", "1.51 Hz", "0.9911"],
            ["sim_am_overmod (m = 1.35)", "65", "7.01%", "3.66%", "17.52 dB", "0.9626", "1.58 Hz", "0.9909"],
            ["sim_dsbsc_phase60 (Δφ = 60°)", "65", "7.69%", "4.02%", "17.23 dB", "0.9552", "1.63 Hz", "0.9909"],
            ["sim_fsk_bfsk (12 kbps PCM)", "65", "31.90%", "20.08%", "4.03 dB", "0.6482", "7.77 Hz", "0.9234"],
            ["sim_qpsk_cliff (BER = 1.5%)", "65", "35.29%", "24.84%", "4.17 dB", "0.6935", "6.20 Hz", "0.9691"],
        ],
    )
    card(s, 0.55, 5.45, 12.2, 1.35, "Key Pre-Flight Observation & Caveat", [
        "Analog conditions preserved both ASR words and vocal pitch (F0 RMSE ≤ 1.63 Hz); digital bit flips fractured both.",
        ("Simulation Caveats", f"{MAIN_GH}/simulation/README.md"),
    ], font_pt=11.0)

    # --- Slide 25: Prosody & Spectral Analysis ---
    s = new_slide(
        prs,
        25,
        "Pre-Flight Prosody (F0 / Energy) & Spectral Density Preservation",
        "FM preserves pitch best (1.12 Hz RMSE) while digital cliffs break pitch contours (6.2–7.8 Hz)",
        tag="PRE-FLIGHT SIMULATION",
        cite="Scripts: scripts/weeks4_5/6_analyze_metrics_and_plots.py",
        total=TOTAL,
        notes_text=(
            "Looking beyond plain Word Error Rate: Figure 2 tracks pitch F0 RMSE and energy correlation, while Figure 3 overlays Welch PSD curves. "
            "If speech loses fundamental frequency or loudness dynamics—critical for expressive speech translation—downstream semantic systems fail silently "
            "even when some words survive."
        ),
    )
    slot(s, 0.55, 1.32, 5.95, 5.45, "[fig2_prosody_f0_preservation.png]", fig("fig2_prosody_f0_preservation.png"))
    slot(s, 6.80, 1.32, 5.95, 5.45, "[fig3_psd_spectral_comparison.png]", fig("fig3_psd_spectral_comparison.png"))

    # --- Slide 26: Physical Hardware vs. Simulation Summary ---
    s = new_slide(
        prs,
        26,
        "Physical Emona Hardware Results vs. Pre-Flight Simulation",
        "Measured ETT-101/C bench telemetry across Links 1, 2, 3, 5 & 6 (Link 4 simulation-only)",
        tag="HARDWARE VS SIMULATION",
        cite="See hardware_testing/hardware_vs_simulation_comparison.md",
        total=TOTAL,
        notes_text=(
            "This figure compares measured hardware phenomena directly against simulation expectations. Three physical takeaways stand out: "
            "1) Overmodulated AM exposes true 0 V carrier shutoff masked by software normalization; 2) Coherent Link 3 DSB-SC succeeded end-to-end "
            "over Tektronix CSV capture at 1.79% WER even with -2.15 dB group-delay RMS offset; and 3) Physical Link 6 jumped >20× in PRBS bit error "
            "over Link 5 BFSK."
        ),
    )
    slot(s, 0.55, 1.32, 7.25, 5.45, "[fig5_hw_vs_sim_comparison.png]", fig("fig5_hw_vs_sim_comparison.png"))
    card(s, 8.00, 1.32, 4.75, 5.45, "Measured Bench Comparison", [
        "Link 1 (Normal AM): m = 0.47, η = 9.95%, clean 1.000 Vpp envelope.",
        "Link 2 (Overmod AM): VDC = 0 V → 0 V carrier pinch-off + diode clip.",
        "Link 3 (DSB-SC): 39.76 s CSV → 1.79% WER (4/5 clips 0%), STOI 0.8492.",
        "Link 4 (FM): Evaluated via simulation & GNU Radio (no HW photos).",
        "Link 5 vs. 6 PRBS: 0.34% mismatch (FSK) → 7.37% mismatch (PSK cliff).",
        ("HW Comparison Log", f"{MAIN_GH}/hardware_testing/hardware_vs_simulation_comparison.md"),
    ], font_pt=10.8)

    # --- Slide 27: Bandwidth Sweep & Hardware Prosody ---
    s = new_slide(
        prs,
        27,
        "Recording Bandwidth Sweep & Hardware Link 3 Prosody",
        "Narrowband (3.4 kHz) vs. Wideband (7.0 kHz) vs. Fullband (11.5 kHz) across 65 utterances",
        tag="BANDWIDTH & PROSODY",
        cite="Script: scripts/weeks4_5/5_bandwidth_sweep.py",
        total=TOTAL,
        notes_text=(
            "We also isolated bandwidth as an independent variable using 8th-order zero-phase Butterworth filtering. Wideband 7.0 kHz achieved the lowest "
            "WER (6.56%), keeping key vowel formants and fricatives while attenuating high-frequency artifacts. On the right, Figure 6 shows physical "
            "hardware Link 3 preserved energy envelope correlation at 0.9115 and tracked F0 within 2.9 to 4.6 Hz on clean speakers."
        ),
    )
    slot(s, 0.55, 1.32, 5.95, 3.60, "[fig7_bandwidth_sweep.png]", fig("fig7_bandwidth_sweep.png"))
    card(s, 0.55, 5.05, 5.95, 1.75, "Bandwidth Sweep Numbers (65 Clips)", [
        "Narrowband (3.4 kHz): 7.13% WER | STOI 0.9929 | 1.59 Hz F0.",
        "Wideband (7.0 kHz): 6.56% WER (Best) | STOI 1.0000 | 1.18 Hz F0.",
        "Fullband (11.5 kHz): 8.60% WER | STOI 1.0000 | 0.00 Hz F0.",
    ], font_pt=10.5)
    slot(s, 6.80, 1.32, 5.95, 5.48, "[fig6_hardware_prosody_and_link3.png]", fig("fig6_hardware_prosody_and_link3.png"))

    # --- Slide 28: Why & How We Built an RF Neural Receiver ---
    s = new_slide(
        prs,
        28,
        "Implementing the AI RF Receiver (Why Custom Complex-I/Q)",
        "Why off-the-shelf LLMs, 5G checkpoints, and Linux-only Aerial RAN do not fit analog speech",
        tag="AI RF RECEIVER",
        cite=f"Repo: https://github.com/lily1c/rf-neural-receiver",
        total=TOTAL,
        notes_text=(
            "Now let's walk into the newest part of the project: building an actual RF Neural Receiver. Why build custom instead of loading "
            "pretrained weights? First, LLMs operate on slow discrete text tokens, whereas RF distortions act in microseconds on continuous waveforms. "
            "Second, NVIDIA neural_rx checkpoints expect 5G OFDM cellular grids—not AM, DSB-SC, FM, or Emona BFSK. Third, NVIDIA Aerial requires Linux CUDA "
            "hardware, so we decoupled workflows: train on free Google Colab T4 GPU, export to ONNX, and run fast inference locally on macOS CPU."
        ),
    )
    table(
        s,
        0.55,
        1.35,
        12.2,
        2.95,
        [
            ["Candidate Option", "What It Provides", "Why Chosen / Rejected for This Testbed"],
            ["NVlabs/neural_rx", "Pretrained 5G NR PUSCH neural receiver weights", "Rejected: Locked to OFDM resource grids; incompatible with AM/FM/DSB-SC audio."],
            ["NVIDIA Aerial (ACAR)", "Sub-500 µs GPU-accelerated O-RAN dApps", "Rejected locally: Requires Linux + datacenter/Jetson NVIDIA GPU (not macOS)."],
            ["TorchSig / RadioML", "Blind RF modulation sensing across 50+ waveforms", "Inspired auxiliary classifier head, but does not demodulate continuous speech."],
            ["Custom RFNeuralRx (Ours)", "96 kHz I/Q TCN trained on Colab T4 → ONNX CPU", "Selected: End-to-end speech demodulation + blind 6-link ID across speaker splits."],
        ],
        font_pt=10.8,
    )
    card(s, 0.55, 4.52, 5.95, 2.30, "Industry & Wireless PHY Context (2024–2026)", [
        "Aligns with Wireless PHY Foundation Models (WiFo-2, FM-Receiver) & O-RAN dApps.",
        "Hardware analogy: replaces rigid PHY demodulator chips (SX1280/SiK) with programmable I/Q neural inference while keeping antenna/LNA/ADC front-end.",
    ], font_pt=11.0)
    card(s, 6.80, 4.52, 5.95, 2.30, "GitHub Implementation Links", [
        ("Neural Model & ONNX Export", f"{NEURAL_GH}/src/rf_rx/neural_receiver.py"),
        ("Colab GPU Training Loop", f"{NEURAL_GH}/src/rf_rx/train_torch.py"),
        ("Benchmark Harness", f"{NEURAL_GH}/src/rf_rx/benchmark.py"),
    ], font_pt=10.5)

    # --- Slide 29: RFNeuralRx Architecture & Math ---
    s = new_slide(
        prs,
        29,
        "RFNeuralRx Architecture: Complex-I/Q TCN & Multi-Res STFT Loss",
        "~140k-parameter dual-head dilated 1D network trained dynamically on unseen RF distortions",
        tag="AI RF RECEIVER",
        cite="Code: rf-neural-receiver/src/rf_rx/neural_receiver.py",
        total=TOTAL,
        notes_text=(
            "Inside RFNeuralRx: raw 96 kHz complex I/Q pairs enter a strided 1D convolutional stem (stride 4) acting as a learned matched filter and downconverter "
            "to 24 kHz latent features. Six gated WaveNet-style residual blocks with exponentially growing dilations (1, 2, 4, 8, 16, 32) give wide temporal context "
            "to unwrap phase rotation and suppress click noise. Dual heads output both reconstructed audio and blind 6-class link logits, trained with Time-L1 + "
            "Multi-Resolution STFT loss (FFT 256/512/1024) to preserve speech formants and F0 pitch."
        ),
    )
    card(s, 0.55, 1.35, 5.95, 5.45, "Model Pipeline (96 kHz I/Q → 24 kHz Speech)", [
        "Input Tensor: [B, 2, 4N] RMS-normalized complex baseband (I, Q).",
        "RF Matched-Filter Stem: Conv1d(2 → 48, k=15, stride=4) + GELU + Conv1d(k=5).",
        "Temporal Backbone: 6 Dilated Gated Residual Blocks (d = 1, 2, 4, 8, 16, 32), z = tanh(f) ⊙ σ(g).",
        "Audio Head: Conv1d(48 → 24 → 1) + tanh → [B, N] 24 kHz waveform.",
        "Blind Link Head: Mean+Std Pool (96-dim) → MLP → 6 modulation logits.",
    ], font_pt=11.5)
    card(s, 6.80, 1.35, 5.95, 5.45, "Physics-Aware Training Strategy", [
        "Loss = L1(x̂, x) + 0.5·Σ_FFT (SpecConv + LogMag STFT) + 0.2·CE(link).",
        "Multi-Resolution FFTs (256, 512, 1024) protect vocal pitch F0 & consonants.",
        "Stateless Comparison Baseline: scikit-learn IQ-Feature MLP (FastMLReceiver).",
        "Hardware Split: 25 epochs (~20 s/ep) on Colab Tesla T4 → exported ONNX opset 18.",
        ("Synthetic 6-Link Channel Engine", f"{NEURAL_GH}/src/rf_rx/links.py"),
    ], font_pt=11.5)

    # --- Slide 30: Training Dynamics (Colab T4 GPU) ---
    s = new_slide(
        prs,
        30,
        "Colab T4 GPU Training Progression (25 Epochs)",
        "Training loss falls 5.14 → 3.05 while validation STOI climbs to 0.7521 & blind acc reaches 90.5%",
        tag="AI RF RECEIVER",
        cite="Logged in rf-neural-receiver/outputs/torch_rx/history.json (~8.3 min total on CUDA T4).",
        total=TOTAL,
        notes_text=(
            "Here are our real training logs from the 25-epoch Google Colab Tesla T4 run. After fixing CPU bottlenecks (~528 s/epoch on CPU down to ~20 s/epoch on CUDA), "
            "training completed in ~8.3 minutes. Validation STOI climbed steadily from 0.5635 in Epoch 1 to a best checkpoint of 0.7521 in Epoch 25, "
            "while blind 6-class link identification surged from 33.3% up to 97.6% peak (90.5% final) on unseen speakers."
        ),
    )
    slot(s, 0.55, 1.30, 12.2, 4.30, "[rf_neural_rx_training_curve.png]", asset("rf_neural_rx_training_curve.png"))
    card(s, 0.55, 5.75, 12.2, 1.15, "Key Convergence & Checkpoint Highlights", [
        "Epoch 01 → 25: Loss 5.1433 → 3.0479 (min 2.8969 @ Ep 23) | Best val_STOI = 0.7521 | Peak Val Cls Acc = 97.6% (Ep 12).",
        "Automatic model selection saved best weights (730 KB .pt) and exported dynamic-length rf_neural_rx.onnx (166 KB) for CPU inference.",
    ], font_pt=11.0)

    # --- Slide 31: Neural Benchmark Comparison Plot ---
    s = new_slide(
        prs,
        31,
        "Held-Out Benchmark: Classical DSP vs. Stateless MLP vs. RFNeuralRx",
        "Evaluated on 72 unseen complex-I/Q test captures (12 held-out utterances × 6 randomized RF links)",
        tag="NEURAL BENCHMARK",
        cite="Saved in rf-neural-receiver/outputs/benchmark/summary.csv & benchmark_comparison.png",
        total=TOTAL,
        notes_text=(
            "Now let's compare all three demodulation paradigms head-to-head on 72 completely unseen test captures. Look left for STOI intelligibility "
            "and right for CPU wall-clock latency in milliseconds. Notice three clean scientific stories: 1) Stateless IQ-Feature MLP fails on temporal links; "
            "2) RFNeuralRx recovers strong analog speech blindly and beats Classical DSP on uncalibrated DSB-SC; 3) Digital FSK/PSK exposes a clean architectural boundary."
        ),
    )
    slot(s, 0.55, 1.30, 12.2, 4.45, "[rf_neural_rx_benchmark.png]", asset("rf_neural_rx_benchmark.png"))
    card(s, 0.55, 5.85, 12.2, 1.05, "Headline Held-Out Test Metrics", [
        "Blind 6-Link Accuracy: RFNeuralRx (ONNX) = 83.3% overall (100% on AM Normal, DSB-SC, BFSK, BPSK; 91.7% FM) vs. IQ-MLP = 77.8%.",
        ("Full Benchmark Runner", f"{NEURAL_GH}/src/rf_rx/benchmark.py"),
    ], font_pt=11.0)

    # --- Slide 32: Deep Scientific Analysis of Neural Findings ---
    s = new_slide(
        prs,
        32,
        "Why RFNeuralRx Beat DSP on DSB-SC — And Hit a Digital Bit Wall",
        "Translating empirical neural receiver behavior into textbook RF engineering insight",
        tag="AI ANALYSIS",
        cite="Verified directly against rf-neural-receiver/outputs/benchmark/summary.csv.",
        total=TOTAL,
        notes_text=(
            "Professors always ask 'why did your model win here and lose there?' Here are the exact physical reasons. On Coherent DSB-SC with unknown phase offsets "
            "(35 to 78 degrees) plus frequency drift, Classical DSP uses a rigid fixed real-axis detector (Re{z}) and suffers -3 dB waveform loss (STOI 0.8505). "
            "RFNeuralRx learns phase-invariant quadrature reconstruction blindly, climbing to 0.9054 STOI (+0.055 gain!). Conversely, on BFSK and BPSK, mapping "
            "raw complex tones across nonlinear 4-bit mu-law powers of 2 via smooth convolutions blurs discrete bit weights—proving you need a hybrid neural bit-demapper."
        ),
    )
    card(s, 0.55, 1.35, 5.95, 5.45, "Where Temporal I/Q Neural Rx Wins", [
        "Coherent DSB-SC Win: 0.9054 STOI vs. 0.8505 Classical DSP (+0.055) and 0.5786 stateless MLP.",
        "Reason: Dilated convolutions process I and Q jointly over time, inverting LO rotation without side-channel Δφ metadata.",
        "Blind Analog Parity: Hits 0.8538 STOI on Normal AM, 0.8784 on Overmod AM, and 0.8681 on FM blindly (zero link label given).",
        "Stateless MLP Proof: Per-frame MLPs scored only 0.48 on FM and 0.58 on DSB-SC because phase derivatives require temporal receptive field.",
    ], font_pt=11.5)
    card(s, 6.80, 1.35, 5.95, 5.45, "Where Classical Modularity Wins (Honest Boundary)", [
        "BFSK Gap: Classical matched filter = 0.8325 STOI vs. RFNeuralRx = 0.4258 (despite 100% blind link classification!).",
        "BPSK Cliff: Both struggle without phase recovery (Classical 0.5067 vs. RFNeuralRx 0.4609).",
        "Physical Explanation: 4 consecutive symbols encode MSB vs. LSB bits with exponentially different voltage weights.",
        "Future Fix: Replace end-to-end audio regression on digital links with Neural Soft-Bit LLR Demapper → Fixed μ-Law Decoder → Speech Denoiser.",
    ], font_pt=11.5)

    # --- Slide 33: Master Unified Comparison Table ---
    s = new_slide(
        prs,
        33,
        "Master Comparison Across All 6 Links & Evaluation Tiers",
        "Pre-Flight DSP Sim  •  Emona Hardware Bench  •  Matched Classical DSP  •  IQ-MLP  •  RFNeuralRx (ONNX)",
        tag="MASTER RESULTS",
        cite="All metrics verified from simulation/, hardware_testing/, and rf-neural-receiver/outputs/benchmark/summary.csv.",
        total=TOTAL,
        notes_text=(
            "This master table puts every tier of your entire semester and AI extension side by side on a single slide. Notice how each tier tells a distinct part "
            "of the engineering story: ideal math predicts behavior cleanly; hardware reveals real pinch-off and 20× BER cliffs; classical DSP leads discrete digital "
            "decoding and clean FM; and RFNeuralRx achieves 83.3% blind link sensing while surpassing fixed-LO DSB-SC by +0.055 STOI."
        ),
    )
    table(
        s,
        0.55,
        1.32,
        12.2,
        4.60,
        [
            ["Link", "Pre-Flight Sim (WER / STOI)", "Emona Physical Bench", "Matched DSP (Test STOI / ms)", "IQ-MLP (STOI / Acc)", "RFNeuralRx ONNX (STOI / Acc / ms)"],
            ["1. Normal AM", "7.13% / 0.9714", "m=0.47, 1.20 Vpp scope", "0.8759 / 29.9 ms", "0.8221 / 100%", "0.8538 / 100% / 930 ms"],
            ["2. Overmod AM", "7.01% / 0.9626", "VDC=0 V pinch-off (Q=0)", "0.9095 / 31.2 ms", "0.8406 / 0%", "0.8784 / 8.3% / 979 ms"],
            ["3. Coherent DSB-SC", "7.69% / 0.9552", "1.79% WER / 0.8492 STOI", "0.8505 / 33.1 ms", "0.5786 / 100%", "0.9054 (+0.055) / 100% / 978 ms"],
            ["4. NBFM", "6.22% / 0.9864", "Sim & .grc only (no HW)", "0.9543 / 39.8 ms", "0.4771 / 67%", "0.8681 / 91.7% / 967 ms"],
            ["5. Binary FSK", "31.90% / 0.6482", "0.34% PRBS err (5.2 Vpp)", "0.8325 / 20.9 ms", "0.4049 / 100%", "0.4258 / 100% / 925 ms"],
            ["6. PSK Cliff", "35.29% / 0.6935", "7.37% PRBS err (>20×)", "0.5067 / 21.9 ms", "0.3518 / 100%", "0.4609 / 100% / 905 ms"],
        ],
        font_pt=9.8,
    )
    card(s, 0.55, 6.02, 12.2, 0.85, "Compute & System Takeaway", [
        "Classical DSP takes 21–40 ms/clip on CPU vs. ~905–979 ms/clip (~4–5× faster than real-time) for ONNX RFNeuralRx, explaining why production AI-RAN uses NPUs/FPGAs.",
    ], font_pt=10.5)

    # --- Slide 34: Hardware Replacement, Latency & Signal-to-Action Future Work ---
    s = new_slide(
        prs,
        34,
        "Hardware Impact & Future Closed-Loop 'Signal-to-Action' Control",
        "Where RF neural models sit in embedded radios (e.g., drone links) and next research steps",
        tag="FUTURE & DEPLOYMENT",
        cite="Connects SDR/GNU Radio actuators to O-RAN dApps and hybrid neural bit decoding.",
        total=TOTAL,
        notes_text=(
            "To close the architectural loop for embedded systems like drones: an autopilot such as CubePilot Cube Orange+ (STM32H7) has no internal flight RF chip "
            "and reads clean MAVLink/CRSF UART bytes from an external radio. An RF neural receiver leaves antennas, LNA/PA, filters, and ADCs physical, "
            "but replaces rigid single-standard demodulator ASICs (like SX1280 or SiK ICs) with software-defined neural inference on an FPGA or NPU. "
            "Next, we can feed real physical Emona CSVs directly through rf_neural_rx.onnx and wire GNU Radio Python setters into closed-loop reinforcement control."
        ),
    )
    card(s, 0.55, 1.35, 5.95, 5.45, "What Hardware Component Does It Replace?", [
        "Stays Physical: Antenna, SAW/BPF filters, LNA/PA, mixer & ADC digitizing raw (I, Q).",
        "Replaced by RF Neural Model: Rigid fixed-PHY demodulator ASICs (e.g., SX1280, SiK/GFSK ICs) and static equalizers.",
        "Autopilot Unchanged: Cube Orange+ (STM32H7) still receives MAVLink/CRSF UART packets.",
        "Benefit: One SDR + FPGA/NPU handles multi-band interference via ONNX weight updates.",
    ], font_pt=11.5)
    card(s, 6.80, 1.35, 5.95, 5.45, "Immediate Research Next Steps", [
        "Run rf_neural_rx.onnx + Whisper WER directly on captured physical Emona hardware waveforms.",
        "Hybrid Digital Rx: Pair a neural LLR soft-bit demapper with μ-law expansion for Links 5–6.",
        "RF 'Signal-to-Action' (VLA Analogue): Use live IQ telemetry to adjust GNU Radio sliders (VDC, LO phase, VCO dev) in real time.",
        "Evaluate downstream translation quality (BLEU/COMET) under nonlinear RF distortion.",
    ], font_pt=11.5)

    # --- Slide 35: Conclusion & References ---
    s = new_slide(
        prs,
        35,
        "Conclusion, Open-Source Repositories & References",
        "Verified four-tier bridge between communication systems hardware and Speech AI",
        cite="Repositories: github.com/lily1c/speech-modulation-asr  &  github.com/lily1c/rf-neural-receiver",
        total=TOTAL,
        notes_text=(
            "To summarize: we built a complete, reproducible pipeline connecting EGR-4164 modulation equations, physical Emona ETT-101/C bench hardware, "
            "six live GNU Radio flowgraphs, downstream Whisper speech evaluation, and a Colab-trained complex-I/Q neural receiver exported to ONNX. "
            "Thank you—and I'm ready for questions or live GNU Radio demonstrations."
        ),
    )
    card(s, 0.55, 1.32, 12.2, 2.55, "Summary of Verified Contributions & Open Repositories", [
        ("Main 6-Link Speech/HW Repo", "https://github.com/lily1c/speech-modulation-asr"),
        ("Neural Receiver Training Repo", "https://github.com/lily1c/rf-neural-receiver"),
        "Verified analog graceful degradation (6.2–7.7% sim WER; 1.79% WER on physical Link 3) vs. >20× digital cliff error jump (Link 6 vs. Link 5).",
        "Trained custom RFNeuralRx (Colab T4 → ONNX) reaching 83.3% blind modulation ID and beating fixed-LO Classical DSP on phase-rotated DSB-SC (0.9054 vs. 0.8505 STOI).",
    ], font_pt=11.0)
    card(
        s,
        0.55,
        4.05,
        12.2,
        2.85,
        "References (IEEE Format)",
        [
            "[1] M. Shah et al., 'Speech Robust Bench: A robustness benchmark for speech recognition,' in Proc. ICLR, 2025.",
            "[2] I. Tsiamas et al., 'Speech is more than words: Do speech-to-text translation systems leverage prosody?' in Proc. WMT, 2024.",
            "[3] H. Xie et al., 'Is prosody lost in translation? Fine-grained cross-lingual prosody similarity across languages,' arXiv:2608.27848, 2026.",
            "[4] V. Panayotov et al., 'LibriSpeech: An ASR corpus based on public domain audio books,' in Proc. IEEE ICASSP, 2015.",
            "[5] A. Conneau et al., 'FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech,' in Proc. IEEE SLT, 2022.",
            "[6] G. Chen, 'EGR-4164 Communication Systems Lecture Notes (Ch. 4 & Ch. 6),' Mount Vernon Nazarene Univ., 2026.",
            "[7] Emona Instruments, 'Emona Telecoms-Trainer 101 (ETT-101/C) Experiment Manual (Exps. 4, 5, 6, 7, 10, 16, 17),' 2008.",
            "[8] J. Hoydis et al., 'Sionna: An Open-Source Library for Next-Generation Physical Layer Research,' arXiv:2203.11854, 2022–2025.",
        ],
        font_pt=10.2,
    )

    out_pptx = os.path.join(ROOT, "presentation", "Speech_Modulation_ASR_Final_Deck.pptx")
    prs.save(out_pptx)
    print(f"Done! Saved {out_pptx} ({len(prs.slides)} slides).")


if __name__ == "__main__":
    main()
