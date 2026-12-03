#!/usr/bin/env python3
"""Encode Whisper-transcribed (or custom) text into a 1 kbps Manchester WAV for
Emona Exp. 16 hardware FSK transmission, and decode Tektronix CSV / WAV captures.
"""
from __future__ import annotations
import argparse
import os
import subprocess
import zlib
import numpy as np
import soundfile as sf
from scipy.signal import butter, filtfilt

SYNC_WORD = 0xD391
BIT_RATE = 1000.0
OUT_SR = 24000


def bytes_to_bits(data: bytes) -> list[int]:
    bits = []
    for b in data:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    return bits


def bits_to_bytes(bits: list[int]) -> bytes:
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        val = 0
        for b in bits[i : i + 8]:
            val = (val << 1) | b
        out.append(val)
    return bytes(out)


def build_packet_bits(text: str) -> list[int]:
    payload = text.encode("utf-8")
    if len(payload) > 255:
        raise ValueError("Payload text must be <= 255 UTF-8 bytes")
    crc = zlib.crc32(payload) & 0xFFFF
    body = bytes([len(payload)]) + payload + crc.to_bytes(2, "big")
    preamble = [1, 0] * 12  # 24 alternating bits for clock settling
    sync = [(SYNC_WORD >> i) & 1 for i in range(15, -1, -1)]
    return preamble + sync + bytes_to_bits(body)


def manchester_waveform(bits: list[int], sr: int = OUT_SR, bit_rate: float = BIT_RATE) -> np.ndarray:
    spb = round(sr / bit_rate)
    half = spb // 2
    # Bit 0 -> [-1, +1]; Bit 1 -> [+1, -1] (zero DC per bit, energy at 500-1000 Hz)
    chips = []
    for b in bits:
        if b == 0:
            chips.extend([-0.85] * half + [0.85] * (spb - half))
        else:
            chips.extend([0.85] * half + [-0.85] * (spb - half))
    return np.array(chips, dtype=np.float32)


def encode_wav(text: str, out_wav: str, duration_s: float = 20.0):
    pkt_bits = build_packet_bits(text)
    pkt_wave = manchester_waveform(pkt_bits, sr=OUT_SR, bit_rate=BIT_RATE)
    gap = np.zeros(int(0.12 * OUT_SR), dtype=np.float32)
    unit = np.concatenate([pkt_wave, gap])
    reps = max(1, int(np.ceil(duration_s * OUT_SR / len(unit))))
    full = np.tile(unit, reps)[: int(duration_s * OUT_SR)]
    os.makedirs(os.path.dirname(out_wav) or ".", exist_ok=True)
    sf.write(out_wav, full.astype(np.float32), OUT_SR)
    print(f"Encoded {len(text)} chars ({len(pkt_bits)} bits/pkt, {len(pkt_wave)/OUT_SR:.2f}s/pkt) x{reps} -> {out_wav}")


def load_signal(path: str) -> tuple[np.ndarray, int]:
    if path.lower().endswith(".csv"):
        sr = 25000
        vals = []
        with open(path, "r") as f:
            for line in f:
                if line.startswith("Sample Interval,"):
                    sr = round(1.0 / float(line.split(",")[1]))
                if line.startswith("TIME,"):
                    break
            for line in f:
                parts = line.strip().split(",")
                if len(parts) >= 2 and parts[1]:
                    vals.append(float(parts[1]))
        x = np.array(vals, dtype=np.float32)
        if not np.all(np.isfinite(x)):
            fin = x[np.isfinite(x)]
            x = np.nan_to_num(x, posinf=float(fin.max()), neginf=float(fin.min()))
        return x, sr
    x, sr = sf.read(path, dtype="float32")
    if x.ndim > 1:
        x = x[:, 0]
    return x, sr


def decode_signal(x: np.ndarray, sr: int, bit_rate: float = BIT_RATE) -> dict:
    # Bandpass / DC removal suitable for 500-1000 Hz Manchester
    x = x.astype(np.float32) - float(np.median(x))
    b, a = butter(4, [150.0 / (0.5 * sr), min(3500.0, 0.45 * sr) / (0.5 * sr)], btype="band")
    x = filtfilt(b, a, x).astype(np.float32)

    spb = sr / bit_rate
    half = spb / 2.0
    sync_bits = [(SYNC_WORD >> i) & 1 for i in range(15, -1, -1)]
    sync_arr = np.array(sync_bits, dtype=int)

    best = {"valid_packets": [], "all_candidates": 0, "polarity": 1, "offset": 0}
    # Search phase offsets (step 1 sample) and both polarities
    step = max(1, int(round(spb)))
    for pol in (1, -1):
        xp = x * pol
        for off in range(step):
            # Sample half-bit energies via matched template across entire signal
            n_bits = int((len(xp) - off) // spb)
            if n_bits < 40:
                continue
            starts = off + np.round(np.arange(n_bits) * spb).astype(int)
            mids = off + np.round((np.arange(n_bits) + 0.5) * spb).astype(int)
            ends = off + np.round((np.arange(n_bits) + 1.0) * spb).astype(int)
            valid_idx = ends <= len(xp)
            starts, mids, ends = starts[valid_idx], mids[valid_idx], ends[valid_idx]

            # Mean in first half vs second half of each bit cell
            cumsum = np.concatenate([[0.0], np.cumsum(xp, dtype=np.float64)])
            first_half = (cumsum[mids] - cumsum[starts]) / np.maximum(mids - starts, 1)
            second_half = (cumsum[ends] - cumsum[mids]) / np.maximum(ends - mids, 1)
            # bit 1 has [+1, -1] => first_half > second_half
            bits = (first_half > second_half).astype(int)

            # Find sync_word matches (allow up to 1 bit error in sync for candidate inspection)
            valid_pkts = []
            cands = 0
            idx = 0
            while idx <= len(bits) - 40:
                if np.sum(bits[idx : idx + 16] == sync_arr) >= 15:
                    cands += 1
                    length_bits = bits[idx + 16 : idx + 24].tolist()
                    if len(length_bits) == 8:
                        plen = bits_to_bytes(length_bits)[0]
                        need = 24 + (plen + 2) * 8
                        if 0 < plen <= 255 and idx + need <= len(bits):
                            pbytes = bits_to_bytes(bits[idx + 24 : idx + 24 + plen * 8].tolist())
                            crc_bytes = bits_to_bytes(bits[idx + 24 + plen * 8 : idx + need].tolist())
                            rx_crc = int.from_bytes(crc_bytes, "big")
                            calc_crc = zlib.crc32(pbytes) & 0xFFFF
                            if rx_crc == calc_crc:
                                try:
                                    valid_pkts.append(pbytes.decode("utf-8"))
                                    idx += need
                                    continue
                                except UnicodeDecodeError:
                                    pass
                idx += 1
            if len(valid_pkts) > len(best["valid_packets"]) or (
                len(valid_pkts) == len(best["valid_packets"]) and cands > best["all_candidates"]
            ):
                best = {
                    "valid_packets": valid_pkts,
                    "all_candidates": cands,
                    "polarity": pol,
                    "offset": off,
                }
    return best


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    enc = sub.add_parser("encode", help="Transcribe a WAV (or use --text) and write 1 kbps Manchester WAV")
    enc.add_argument("--wav", help="Optional speech WAV to transcribe with faster-whisper-small.en")
    enc.add_argument("--text", help="Direct text to encode (skips Whisper if provided)")
    enc.add_argument("--out", default="recordings/fsk_payload_1kbps.wav")
    enc.add_argument("--duration", type=float, default=20.0)

    dec = sub.add_parser("decode", help="Decode 1 kbps Manchester packets from a Tektronix CSV or WAV")
    dec.add_argument("input_path")
    dec.add_argument("--speak", action="store_true", help="Speak decoded text with macOS 'say'")

    args = p.parse_args()
    if args.cmd == "encode":
        if args.text:
            text = args.text
        elif args.wav:
            from faster_whisper import WhisperModel
            m = WhisperModel("small.en", device="cpu", compute_type="int8")
            segs, _ = m.transcribe(args.wav, language="en", beam_size=1, temperature=0.0)
            text = " ".join(s.text.strip() for s in segs).strip()
            print(f"Whisper transcript: {text!r}")
        else:
            raise ValueError("Provide either --text or --wav")
        encode_wav(text, args.out, duration_s=args.duration)
    elif args.cmd == "decode":
        x, sr = load_signal(args.input_path)
        res = decode_signal(x, sr)
        print(f"Input: {args.input_path} (sr={sr} Hz, {len(x)/sr:.2f}s)")
        print(f"Sync candidates: {res['all_candidates']}, CRC-verified packets: {len(res['valid_packets'])}, polarity={res['polarity']}, offset={res['offset']}")
        if res["valid_packets"]:
            decoded = res["valid_packets"][0]
            print(f"Decoded text: {decoded!r}")
            if args.speak:
                subprocess.run(["say", decoded], check=False)
        else:
            print("No CRC-verified packets recovered.")


if __name__ == "__main__":
    main()
