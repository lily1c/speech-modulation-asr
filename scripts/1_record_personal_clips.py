#!/usr/bin/env python3
"""Record the toolkit's personal sentence set after explicit user interaction."""
from __future__ import annotations
import argparse
from pathlib import Path
import sys
from week1_common import inspect, write_json, write_wav

SENTENCES = [
    "The thick fog settled swiftly over the silent valley.",
    "Sixty-six crisp chips sat beside the fresh fish dish.",
    "Please pack five boxes of fragile glass vases tonight.",
    "Why did she whisper softly instead of shouting clearly?",
    "Thirty-three thirsty travelers thanked the thoughtful host.",
    "Bright sparks flashed briefly across the dark copper wire.",
    "Can you measure the peak amplitude before the carrier clips?",
    "Freshly baked bread smells wonderful in the early morning.",
    "Sudden static bursts often mask quiet fricative consonants.",
    "Did Tom or Pam take the blue folder from the top shelf?",
    "Careful calibration prevents severe envelope distortion.",
    "She sells seashells by the seashore every single summer.",
    "How fast can the receiver lock onto a shifting frequency?",
    "Pauses and pitch contours carry vital emotional meaning.",
    "The quick brown fox jumps cleanly over the lazy dog.",
]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-dir", type=Path, default=Path("data/personal_raw"))
    p.add_argument("--sample-rate", type=int, default=24000)
    p.add_argument("--duration", type=float, default=5.5, help="seconds per utterance")
    p.add_argument("--count", type=int, default=15, help="first N sentences to record, for a small pilot")
    p.add_argument("--input-device", help="sounddevice device name or numeric ID")
    p.add_argument("--list-devices", action="store_true", help="list available devices without recording")
    args = p.parse_args(argv)
    try:
        import sounddevice as sd
    except ImportError:
        print("Error: recording requires sounddevice and its PortAudio system library", file=sys.stderr)
        return 2
    try:
        if args.list_devices:
            print(sd.query_devices())
            return 0
        if not 1 <= args.count <= len(SENTENCES) or args.duration <= 0 or args.sample_rate < 8000:
            raise ValueError("count must be 1–15, duration positive, and sample rate at least 8000 Hz")
        directory = args.output_dir.resolve()
        manifest = directory / "personal_manifest.json"
        planned = [directory / f"personal_{i:02d}.wav" for i in range(1, args.count+1)]
        existing = [str(p) for p in [manifest, *planned] if p.exists()]
        if existing:
            raise ValueError("refusing to overwrite existing files: " + ", ".join(existing))
        directory.mkdir(parents=True, exist_ok=True)
        device = int(args.input_device) if args.input_device and args.input_device.isdigit() else args.input_device
        entries = []
        for index, (sentence, path) in enumerate(zip(SENTENCES[:args.count], planned), 1):
            input(f"\n[{index}/{args.count}] Press Enter and read aloud: {sentence}\n")
            try:
                audio = sd.rec(round(args.duration*args.sample_rate), samplerate=args.sample_rate,
                               channels=1, dtype="float32", device=device, blocking=True)
            except Exception as exc:
                raise RuntimeError(f"audio input failed ({type(exc).__name__}); check the device and permissions") from exc
            samples = audio[:, 0]
            peak, _ = inspect(samples)
            if peak < 0.001:
                raise ValueError(f"clip {index} is effectively silent; check microphone and input levels")
            write_wav(path, samples, args.sample_rate)
            entries.append({"id": path.stem, "source": "personal", "path": path.name, "text": sentence})
            write_json(manifest, entries)  # a stopped session has an explicitly incomplete manifest
            print(f"Saved {path} (peak {peak:.3f}; no normalization applied)")
        print(f"Saved {len(entries)} of {args.count} clips and {manifest}")
        return 0
    except (OSError, ValueError, RuntimeError, KeyboardInterrupt) as exc:
        print(f"Recording stopped: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

