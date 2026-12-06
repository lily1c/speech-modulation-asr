#!/Users/assabasova/radioconda/bin/python
"""Run all 6 Emona speech modulation links headlessly in GNU Radio 3.10.12.0.

Produces 6 modulated RF WAVs (480 kHz) and 6 demodulated speech WAVs (24 kHz)
from the exact 0:00-0:30 hardware stimulus.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import time

# Allow GNU Radio prefs/config writes cleanly inside sandboxed or restricted environments
os.environ.setdefault("XDG_CONFIG_HOME", "/tmp")
os.environ.setdefault("HOME", "/tmp")

import numpy as np
from gnuradio import analog, blocks, filter, gr, vocoder
from gnuradio.fft import window
from gnuradio.filter import firdes

REPO_ROOT = Path(__file__).resolve().parents[2]
STIMULUS_WAV = REPO_ROOT / "recordings/comparison_30s/stimulus/master_0_30s_24k_norm.wav"
OUT_ROOT = REPO_ROOT / "recordings/comparison_30s/software_gnuradio"
TELEMETRY_JSON = REPO_ROOT / "results/comparison_30s/gnuradio_telemetry.json"

AUDIO_SR = 24000
RF_SR = 480000
SPS_DIG = 10  # 48 kbps -> 6 kHz * 8-bit mu-law


def _wav_sink(path: Path, sr: int):
    path.parent.mkdir(parents=True, exist_ok=True)
    return blocks.wavfile_sink(str(path), 1, sr, blocks.FORMAT_WAV, blocks.FORMAT_PCM_16, False)


def run_am_family(link_name: str, m_depth: float, vdc: float, noise_amp: float) -> dict:
    """Link 1 (Normal AM) and Link 2 (Overmodulated AM)."""
    t0 = time.perf_counter()
    mod_wav = OUT_ROOT / "modulated" / f"{link_name}_mod.wav"
    demod_wav = OUT_ROOT / "demodulated" / f"{link_name}_demod.wav"

    tb = gr.top_block()
    src = blocks.wavfile_source(str(STIMULUS_WAV), False)
    up_rf = filter.rational_resampler_fff(20, 1)
    mod_gain = blocks.multiply_const_ff(m_depth)
    add_dc = blocks.add_const_ff(vdc)
    carrier = analog.sig_source_f(RF_SR, analog.GR_COS_WAVE, 100000.0, 1.0, 0.0)
    am_mod = blocks.multiply_vff()
    noise = analog.noise_source_f(analog.GR_GAUSSIAN, noise_amp, 42)
    chan_add = blocks.add_vff()

    # Scale modulated RF branch safely into PCM_16 range [-1, 1] without altering demod path
    mod_scale = 0.50
    mod_att = blocks.multiply_const_ff(mod_scale)
    sink_mod = _wav_sink(mod_wav, RF_SR)

    # Diode + RC LPF envelope detector (matching link1/link2 .grc)
    rect_abs = blocks.abs_ff()
    diode_sum = blocks.add_vff()
    diode_half = blocks.multiply_const_ff(0.5)
    lpf_rx = filter.fir_filter_fff(
        10, firdes.low_pass(3.0, RF_SR, 4500.0, 1200.0, window.WIN_HAMMING, 6.76)
    )
    dc_block = filter.dc_blocker_ff(1024, True)
    dec_24k = filter.rational_resampler_fff(1, 2)  # 48 kHz -> 24 kHz
    demod_scale = 0.85
    demod_att = blocks.multiply_const_ff(demod_scale)
    sink_demod = _wav_sink(demod_wav, AUDIO_SR)

    tb.connect(src, up_rf, mod_gain, add_dc, (am_mod, 0))
    tb.connect(carrier, (am_mod, 1))
    tb.connect(am_mod, (chan_add, 0))
    tb.connect(noise, (chan_add, 1))
    tb.connect(chan_add, mod_att, sink_mod)

    tb.connect(chan_add, (diode_sum, 0))
    tb.connect(chan_add, rect_abs, (diode_sum, 1))
    tb.connect(diode_sum, diode_half, lpf_rx, dc_block, dec_24k, demod_att, sink_demod)

    tb.run()
    return {
        "link": link_name,
        "params": {"m_depth": m_depth, "vdc": vdc, "fc_hz": 100000.0, "noise_amp": noise_amp},
        "mod_wav": str(mod_wav.relative_to(REPO_ROOT)),
        "demod_wav": str(demod_wav.relative_to(REPO_ROOT)),
        "wav_scales": {"mod_scale": mod_scale, "demod_scale": demod_scale},
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def run_dsbsc(phase_deg: float = 0.0, noise_amp: float = 0.02) -> dict:
    """Link 3: Coherent DSB-SC (Exp 5 & 7)."""
    t0 = time.perf_counter()
    link_name = "link3_dsbsc_coherent"
    mod_wav = OUT_ROOT / "modulated" / f"{link_name}_mod.wav"
    demod_wav = OUT_ROOT / "demodulated" / f"{link_name}_demod.wav"

    tb = gr.top_block()
    src = blocks.wavfile_source(str(STIMULUS_WAV), False)
    up_rf = filter.rational_resampler_fff(20, 1)
    tx_carrier = analog.sig_source_f(RF_SR, analog.GR_COS_WAVE, 100000.0, 1.0, 0.0)
    dsbsc_mod = blocks.multiply_vff()
    noise = analog.noise_source_f(analog.GR_GAUSSIAN, noise_amp, 42)
    chan_add = blocks.add_vff()

    mod_scale = 0.85
    mod_att = blocks.multiply_const_ff(mod_scale)
    sink_mod = _wav_sink(mod_wav, RF_SR)

    rx_lo = analog.sig_source_f(
        RF_SR, analog.GR_COS_WAVE, 100000.0, 2.0, 0.0, math.radians(phase_deg)
    )
    prod_det = blocks.multiply_vff()
    lpf_rx = filter.fir_filter_fff(
        10, firdes.low_pass(1.0, RF_SR, 4500.0, 1200.0, window.WIN_HAMMING, 6.76)
    )
    dec_24k = filter.rational_resampler_fff(1, 2)
    demod_scale = 0.85
    demod_att = blocks.multiply_const_ff(demod_scale)
    sink_demod = _wav_sink(demod_wav, AUDIO_SR)

    tb.connect(src, up_rf, (dsbsc_mod, 0))
    tb.connect(tx_carrier, (dsbsc_mod, 1))
    tb.connect(dsbsc_mod, (chan_add, 0))
    tb.connect(noise, (chan_add, 1))
    tb.connect(chan_add, mod_att, sink_mod)

    tb.connect(chan_add, (prod_det, 0))
    tb.connect(rx_lo, (prod_det, 1))
    tb.connect(prod_det, lpf_rx, dec_24k, demod_att, sink_demod)

    tb.run()
    return {
        "link": link_name,
        "params": {"fc_hz": 100000.0, "phase_deg": phase_deg, "noise_amp": noise_amp},
        "mod_wav": str(mod_wav.relative_to(REPO_ROOT)),
        "demod_wav": str(demod_wav.relative_to(REPO_ROOT)),
        "wav_scales": {"mod_scale": mod_scale, "demod_scale": demod_scale},
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def run_fm_zcd(fc_vco: float = 25000.0, fm_dev: float = 5000.0, noise_amp: float = 0.01) -> dict:
    """Link 4: Narrowband FM VCO + 12.5 us ZCD One-Shot (Exp 10)."""
    t0 = time.perf_counter()
    link_name = "link4_fm_vco_zcd"
    mod_wav = OUT_ROOT / "modulated" / f"{link_name}_mod.wav"
    demod_wav = OUT_ROOT / "demodulated" / f"{link_name}_demod.wav"

    tb = gr.top_block()
    src = blocks.wavfile_source(str(STIMULUS_WAV), False)
    up_rf = filter.rational_resampler_fff(20, 1)
    dev_gain = blocks.multiply_const_ff(fm_dev)
    add_fc = blocks.add_const_ff(fc_vco)
    vco = blocks.vco_f(RF_SR, 2.0 * math.pi, 1.0)
    noise = analog.noise_source_f(analog.GR_GAUSSIAN, noise_amp, 42)
    chan_add = blocks.add_vff()

    mod_scale = 0.85
    mod_att = blocks.multiply_const_ff(mod_scale)
    sink_mod = _wav_sink(mod_wav, RF_SR)

    comparator = blocks.threshold_ff(0.0, 0.0, 0)
    f2b = blocks.float_to_char(1, 1)
    zcd_delay = blocks.delay(gr.sizeof_char, 6)  # 6 / 480k = 12.5 us
    zcd_xor = blocks.xor_bb()
    b2f = blocks.char_to_float(1, 1.0)
    lpf_rx = filter.fir_filter_fff(
        10, firdes.low_pass(4.0, RF_SR, 4500.0, 1200.0, window.WIN_HAMMING, 6.76)
    )
    dc_block = filter.dc_blocker_ff(1024, True)
    dec_24k = filter.rational_resampler_fff(1, 2)
    demod_scale = 0.70
    demod_att = blocks.multiply_const_ff(demod_scale)
    sink_demod = _wav_sink(demod_wav, AUDIO_SR)

    tb.connect(src, up_rf, dev_gain, add_fc, vco, (chan_add, 0))
    tb.connect(noise, (chan_add, 1))
    tb.connect(chan_add, mod_att, sink_mod)

    tb.connect(chan_add, comparator, f2b)
    tb.connect(f2b, (zcd_xor, 0))
    tb.connect(f2b, zcd_delay, (zcd_xor, 1))
    tb.connect(zcd_xor, b2f, lpf_rx, dc_block, dec_24k, demod_att, sink_demod)

    tb.run()
    return {
        "link": link_name,
        "params": {"fc_vco_hz": fc_vco, "fm_dev_hz_per_v": fm_dev, "noise_amp": noise_amp},
        "mod_wav": str(mod_wav.relative_to(REPO_ROOT)),
        "demod_wav": str(demod_wav.relative_to(REPO_ROOT)),
        "wav_scales": {"mod_scale": mod_scale, "demod_scale": demod_scale},
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def run_fsk_speech(f0_hz: float = 48000.0, f1_hz: float = 96000.0, noise_amp: float = 0.25) -> dict:
    """Link 5: Binary FSK over 6 kHz 8-bit mu-law speech (48 kbps) with audio recovery."""
    t0 = time.perf_counter()
    link_name = "link5_fsk_bfsk"
    mod_wav = OUT_ROOT / "modulated" / f"{link_name}_mod.wav"
    demod_wav = OUT_ROOT / "demodulated" / f"{link_name}_demod.wav"

    tb = gr.top_block()
    src = blocks.wavfile_source(str(STIMULUS_WAV), False)
    decim_6k = filter.rational_resampler_fff(1, 4)
    f2s = blocks.float_to_short(1, 32767.0)
    enc = vocoder.ulaw_encode_sb()
    unpack = blocks.packed_to_unpacked_bb(1, gr.GR_MSB_FIRST)
    b2f = blocks.uchar_to_float()
    rep = blocks.repeat(gr.sizeof_float, SPS_DIG)
    scale = blocks.multiply_const_ff(f1_hz - f0_hz)
    off = blocks.add_const_ff(f0_hz)
    vco = blocks.vco_f(RF_SR, 2.0 * math.pi, 1.0)
    noise = analog.noise_source_f(analog.GR_GAUSSIAN, noise_amp, 42)
    chan_add = blocks.add_vff()

    mod_scale = 0.40
    mod_att = blocks.multiply_const_ff(mod_scale)
    sink_mod = _wav_sink(mod_wav, RF_SR)

    # Mark tone selector BPF -> rectifier -> LPF -> comparator -> exact byte-aligned sampler
    bpf_taps = firdes.band_pass(1.0, RF_SR, 76000.0, 116000.0, 12000.0, window.WIN_HAMMING)
    bpf = filter.fir_filter_fff(1, bpf_taps)
    rect = blocks.abs_ff()
    lpf_taps = firdes.low_pass(1.0, RF_SR, 48000.0, 16000.0, window.WIN_HAMMING)
    lpf = filter.fir_filter_fff(1, lpf_taps)
    thr = blocks.threshold_ff(0.32, 0.32, 0)
    f2u = blocks.float_to_uchar()
    d_exp = (len(bpf_taps) - 1) // 2 + (len(lpf_taps) - 1) // 2
    skip = blocks.skiphead(gr.sizeof_char, d_exp + 5 - (SPS_DIG - 1))
    keep = blocks.keep_one_in_n(gr.sizeof_char, SPS_DIG)
    pack = blocks.unpacked_to_packed_bb(1, gr.GR_MSB_FIRST)
    dec = vocoder.ulaw_decode_bs()
    s2f = blocks.short_to_float(1, 32767.0)
    up_24k = filter.rational_resampler_fff(4, 1)
    alpf = filter.fir_filter_fff(1, firdes.low_pass(1.0, AUDIO_SR, 3000.0, 600.0, window.WIN_HAMMING))
    demod_scale = 0.90
    demod_att = blocks.multiply_const_ff(demod_scale)
    sink_demod = _wav_sink(demod_wav, AUDIO_SR)

    tx_bits_sink = blocks.vector_sink_b()
    rx_bits_sink = blocks.vector_sink_b()

    tb.connect(src, decim_6k, f2s, enc, unpack)
    tb.connect(unpack, tx_bits_sink)
    tb.connect(unpack, b2f, rep, scale, off, vco, (chan_add, 0))
    tb.connect(noise, (chan_add, 1))
    tb.connect(chan_add, mod_att, sink_mod)

    tb.connect(chan_add, bpf, rect, lpf, thr, f2u, skip, keep)
    tb.connect(keep, rx_bits_sink)
    tb.connect(keep, pack, dec, s2f, up_24k, alpf, demod_att, sink_demod)

    tb.run()
    txb = np.array(tx_bits_sink.data(), dtype=np.uint8)
    rxb = np.array(rx_bits_sink.data(), dtype=np.uint8)
    n_b = min(len(txb), len(rxb))
    ber = float(np.mean(txb[:n_b] != rxb[:n_b]))
    return {
        "link": link_name,
        "params": {
            "f0_hz": f0_hz,
            "f1_hz": f1_hz,
            "bit_rate_bps": 48000,
            "sps": SPS_DIG,
            "noise_amp": noise_amp,
        },
        "observed_ber": round(ber, 6),
        "bit_errors": int(np.sum(txb[:n_b] != rxb[:n_b])),
        "total_bits": int(n_b),
        "mod_wav": str(mod_wav.relative_to(REPO_ROOT)),
        "demod_wav": str(demod_wav.relative_to(REPO_ROOT)),
        "wav_scales": {"mod_scale": mod_scale, "demod_scale": demod_scale},
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def run_bpsk_speech(fc_hz: float = 96000.0, phase_deg: float = 45.0, noise_amp: float = 0.65) -> dict:
    """Link 6: Coherent BPSK over 6 kHz 8-bit mu-law speech (48 kbps) at digital cliff."""
    t0 = time.perf_counter()
    link_name = "link6_psk_bpsk_cliff"
    mod_wav = OUT_ROOT / "modulated" / f"{link_name}_mod.wav"
    demod_wav = OUT_ROOT / "demodulated" / f"{link_name}_demod.wav"

    tb = gr.top_block()
    src = blocks.wavfile_source(str(STIMULUS_WAV), False)
    decim_6k = filter.rational_resampler_fff(1, 4)
    f2s = blocks.float_to_short(1, 32767.0)
    enc = vocoder.ulaw_encode_sb()
    unpack = blocks.packed_to_unpacked_bb(1, gr.GR_MSB_FIRST)
    b2f = blocks.uchar_to_float()
    rep = blocks.repeat(gr.sizeof_float, SPS_DIG)
    p2x = blocks.multiply_const_ff(2.0)
    psub = blocks.add_const_ff(-1.0)
    tx_c = analog.sig_source_f(RF_SR, analog.GR_COS_WAVE, fc_hz, 1.0, 0.0)
    bpsk_mod = blocks.multiply_vff()
    noise = analog.noise_source_f(analog.GR_GAUSSIAN, noise_amp, 42)
    chan_add = blocks.add_vff()

    mod_scale = 0.25
    mod_att = blocks.multiply_const_ff(mod_scale)
    sink_mod = _wav_sink(mod_wav, RF_SR)

    bpf_taps = firdes.band_pass(1.0, RF_SR, 48000.0, 144000.0, 12000.0, window.WIN_HAMMING)
    d_bpf = (len(bpf_taps) - 1) // 2
    chan_bpf = filter.fir_filter_fff(1, bpf_taps)
    # Compensate BPF carrier group-delay phase then apply intentional cliff phase offset
    rx_phase = -(2.0 * math.pi * fc_hz * d_bpf / RF_SR) + math.radians(phase_deg)
    rx_lo = analog.sig_source_f(RF_SR, analog.GR_COS_WAVE, fc_hz, 2.0, 0.0, rx_phase)
    prod_det = blocks.multiply_vff()
    lpf_taps = firdes.low_pass(1.0, RF_SR, 48000.0, 16000.0, window.WIN_HAMMING)
    lpf_rx = filter.fir_filter_fff(1, lpf_taps)
    thr = blocks.threshold_ff(0.0, 0.0, 0)
    f2u = blocks.float_to_uchar()
    d_total = d_bpf + (len(lpf_taps) - 1) // 2
    skip = blocks.skiphead(gr.sizeof_char, d_total + 5 - (SPS_DIG - 1))
    keep = blocks.keep_one_in_n(gr.sizeof_char, SPS_DIG)
    pack = blocks.unpacked_to_packed_bb(1, gr.GR_MSB_FIRST)
    dec = vocoder.ulaw_decode_bs()
    s2f = blocks.short_to_float(1, 32767.0)
    up_24k = filter.rational_resampler_fff(4, 1)
    alpf = filter.fir_filter_fff(1, firdes.low_pass(1.0, AUDIO_SR, 3000.0, 600.0, window.WIN_HAMMING))
    demod_scale = 0.70
    demod_att = blocks.multiply_const_ff(demod_scale)
    sink_demod = _wav_sink(demod_wav, AUDIO_SR)

    tx_bits_sink = blocks.vector_sink_b()
    rx_bits_sink = blocks.vector_sink_b()

    tb.connect(src, decim_6k, f2s, enc, unpack)
    tb.connect(unpack, tx_bits_sink)
    tb.connect(unpack, b2f, rep, p2x, psub, (bpsk_mod, 0))
    tb.connect(tx_c, (bpsk_mod, 1))
    tb.connect(bpsk_mod, (chan_add, 0))
    tb.connect(noise, (chan_add, 1))
    tb.connect(chan_add, mod_att, sink_mod)

    tb.connect(chan_add, chan_bpf, (prod_det, 0))
    tb.connect(rx_lo, (prod_det, 1))
    tb.connect(prod_det, lpf_rx, thr, f2u, skip, keep)
    tb.connect(keep, rx_bits_sink)
    tb.connect(keep, pack, dec, s2f, up_24k, alpf, demod_att, sink_demod)

    tb.run()
    txb = np.array(tx_bits_sink.data(), dtype=np.uint8)
    rxb = np.array(rx_bits_sink.data(), dtype=np.uint8)
    n_b = min(len(txb), len(rxb))
    ber = float(np.mean(txb[:n_b] != rxb[:n_b]))
    return {
        "link": link_name,
        "params": {
            "fc_hz": fc_hz,
            "bit_rate_bps": 48000,
            "sps": SPS_DIG,
            "phase_deg": phase_deg,
            "noise_amp": noise_amp,
        },
        "observed_ber": round(ber, 6),
        "bit_errors": int(np.sum(txb[:n_b] != rxb[:n_b])),
        "total_bits": int(n_b),
        "mod_wav": str(mod_wav.relative_to(REPO_ROOT)),
        "demod_wav": str(demod_wav.relative_to(REPO_ROOT)),
        "wav_scales": {"mod_scale": mod_scale, "demod_scale": demod_scale},
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }


def main() -> None:
    t0_all = time.perf_counter()
    TELEMETRY_JSON.parent.mkdir(parents=True, exist_ok=True)
    results = [
        run_am_family("link1_am_normal", m_depth=0.70, vdc=1.0, noise_amp=0.02),
        run_am_family("link2_am_overmod", m_depth=1.35, vdc=0.0, noise_amp=0.02),
        run_dsbsc(phase_deg=0.0, noise_amp=0.02),
        run_fm_zcd(fc_vco=25000.0, fm_dev=5000.0, noise_amp=0.01),
        run_fsk_speech(f0_hz=48000.0, f1_hz=96000.0, noise_amp=0.25),
        run_bpsk_speech(fc_hz=96000.0, phase_deg=45.0, noise_amp=0.65),
    ]
    payload = {
        "pipeline": "software_gnuradio",
        "gnuradio_version": gr.version(),
        "stimulus": str(STIMULUS_WAV.relative_to(REPO_ROOT)),
        "total_elapsed_s": round(time.perf_counter() - t0_all, 3),
        "links": results,
    }
    TELEMETRY_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Completed GNU Radio {gr.version()} 6-link pipeline in {payload['total_elapsed_s']:.2f}s:")
    for r in results:
        extra = f" | BER={r['observed_ber']*100:.3f}%" if "observed_ber" in r else ""
        print(f"  - {r['link']}: {r['elapsed_s']:.2f}s{extra}")


if __name__ == "__main__":
    main()
