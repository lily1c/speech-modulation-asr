#!/usr/bin/env python3
"""Create a master WAV and a truthful clean-baseline manifest from local clips."""
from __future__ import annotations
import argparse
from array import array
from collections import defaultdict, deque
import math
from pathlib import Path
import sys
from week1_common import check_id, inspect, make_sync, read_audio, read_json, resample, resolve_source, write_json, write_wav


def personal_entries(path: Path, expected: int):
    if expected == 0:
        return []
    raw = read_json(path)
    if not isinstance(raw, list):
        raise ValueError("personal manifest must be a JSON list")
    if len(raw) != expected:
        raise ValueError(f"personal manifest has {len(raw)} clips, expected {expected}; complete it or explicitly set --expected-personal")
    items = []
    for item in raw:
        if not all(item.get(k) for k in ("id", "path", "text")):
            raise ValueError("each personal manifest entry needs id, path, and text")
        items.append({"id": check_id(str(item["id"])), "source": "personal",
                      "path": resolve_source(item["path"], path), "text": item["text"]})
    return items


def public_entries(path: Path, expected: int):
    """Read prepared dataset clips, preserving provenance for the final manifest."""
    if expected == 0:
        return []
    raw = read_json(path)
    if not isinstance(raw, list) or len(raw) != expected:
        actual = len(raw) if isinstance(raw, list) else 'invalid'
        raise ValueError(f"public manifest has {actual} clips, expected {expected}")
    entries = []
    for item in raw:
        if not isinstance(item, dict) or not all(item.get(k) for k in ('id', 'source', 'path', 'text')):
            raise ValueError('each public entry needs id, source, path, and text')
        entry = dict(item)
        entry['id'] = check_id(str(entry['id']))
        entry['path'] = resolve_source(entry['path'], path)
        entries.append(entry)
    return entries


def librispeech_entries(root: Path, expected: int, duration_min: float, duration_max: float):
    if expected == 0:
        return []
    if not root.is_dir():
        raise ValueError(f"LibriSpeech directory not found: {root}")
    groups = defaultdict(deque)
    transcripts = sorted(root.rglob("*.trans.txt"))
    if not transcripts:
        raise ValueError(f"no LibriSpeech *.trans.txt files found under {root}")
    try:
        import soundfile as sf
    except ImportError as exc:
        raise ValueError("LibriSpeech FLAC selection requires soundfile") from exc
    for txt in transcripts:
        for line in txt.read_text(encoding="utf-8").splitlines():
            parts = line.strip().split(maxsplit=1)
            if len(parts) != 2:
                raise ValueError(f"invalid transcript line in {txt}: {line!r}")
            raw_id, text = parts
            check_id(raw_id)
            audio_path = txt.parent / (raw_id + ".flac")
            if not audio_path.is_file():
                raise ValueError(f"missing LibriSpeech audio: {audio_path}")
            info = sf.info(str(audio_path))
            if info.channels != 1:
                raise ValueError(f"expected mono LibriSpeech audio: {audio_path}")
            duration = info.frames/info.samplerate
            if duration_min <= duration <= duration_max:
                groups[raw_id.split("-")[0]].append(
                    {"id": "libri_" + raw_id, "source": "librispeech-test-clean",
                     "path": audio_path.resolve(), "text": text})
    selected = []
    # Deterministic round-robin across speaker IDs; this does not imply balance
    # of gender, accent or other speaker attributes.
    while len(selected) < expected:
        before = len(selected)
        for speaker in sorted(groups):
            if groups[speaker] and len(selected) < expected:
                selected.append(groups[speaker].popleft())
        if len(selected) == before:
            break
    if len(selected) != expected:
        raise ValueError(f"found {len(selected)} eligible LibriSpeech clips; expected {expected}")
    return selected


def build(entries, output_dir: Path, sr: int, gap_seconds: float,
          calibration_seconds: float = 2.0, calibration_amplitude: float = 0.25):
    if sr < 8000 or gap_seconds < 0.25:
        raise ValueError("sample rate must be >= 8000 Hz and gap at least 0.25 s")
    if calibration_seconds <= 0 or not 0 < calibration_amplitude < 0.999:
        raise ValueError("calibration duration must be positive and amplitude between 0 and 0.999")
    if not entries:
        raise ValueError("the corpus must contain at least one clip")
    ids = [check_id(str(e["id"])) for e in entries]
    if len(set(ids)) != len(ids):
        raise ValueError("clip IDs must be unique")
    clean_dir = output_dir / "clean"
    master_path = output_dir / "master_corpus.wav"
    manifest_path = output_dir / "master_manifest.json"
    targets = [master_path, manifest_path, *(clean_dir / f"{x}.wav" for x in ids)]
    existing = [str(x) for x in targets if x.exists()]
    if existing:
        raise ValueError("refusing to overwrite existing output: " + ", ".join(existing))

    processed = []
    for entry in entries:
        samples, source_rate = read_audio(entry["path"])
        peak, _ = inspect(samples)
        if peak < 0.001:
            raise ValueError(f"{entry['id']}: source clip is effectively silent")
        samples = resample(samples, source_rate, sr)
        processed.append((entry, samples))
    marker = make_sync(sr)
    gap = array("f", [0.0]) * round(gap_seconds * sr)
    master = array("f", [0.0]) * round(0.25 * sr)
    start_sync = len(master)
    master.extend(marker)
    master.extend(gap)
    calibration_start = len(master)
    master.extend(calibration_amplitude * math.sin(2 * math.pi * 1000 * i / sr)
                  for i in range(round(calibration_seconds * sr)))
    calibration_end = len(master)
    master.extend(gap)
    timeline = []
    for entry, samples in processed:
        start = len(master)
        master.extend(samples)
        end = len(master)
        clean = (clean_dir / f"{entry['id']}.wav").resolve()
        metadata = {k: entry[k] for k in ("dataset_id", "speaker_id", "original_filename",
                    "dataset_url", "dataset_revision", "license", "source_rate_hz") if k in entry}
        timeline.append({"id": entry["id"], "source": entry["source"], "text": entry["text"],
                         "source_path": str(entry["path"]), "clean_path": str(clean),
                         "start_sample": start, "end_sample": end, **metadata})
        master.extend(gap)
    end_sync = len(master)
    master.extend(marker)
    for (entry, samples), item in zip(processed, timeline):
        write_wav(Path(item["clean_path"]), samples, sr)
    write_wav(master_path, master, sr)
    manifest = {"schema_version": 1, "sample_rate": sr, "master_audio": str(master_path.resolve()),
                "start_sync_sample": start_sync, "end_sync_sample": end_sync,
                "sync_length_samples": len(marker),
                "calibration_tone": {"start_sample": calibration_start, "end_sample": calibration_end,
                                     "frequency_hz": 1000, "peak_digital_amplitude": calibration_amplitude},
                "clips": timeline}
    write_json(manifest_path, manifest)
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--personal-manifest", type=Path, default=Path("data/personal_raw/personal_manifest.json"))
    parser.add_argument("--librispeech-root", type=Path, help="local extracted LibriSpeech test-clean directory")
    parser.add_argument("--expected-personal", type=int, default=15)
    parser.add_argument("--expected-librispeech", type=int, default=50)
    parser.add_argument("--public-manifest", type=Path, help="manifest produced by 0_prepare_public_corpus.py")
    parser.add_argument("--expected-public", type=int, default=0)
    parser.add_argument("--sample-rate", type=int, default=24000)
    parser.add_argument("--gap-seconds", type=float, default=1.5)
    parser.add_argument("--calibration-seconds", type=float, default=2.0)
    parser.add_argument("--calibration-amplitude", type=float, default=0.25,
                        help="digital peak amplitude of the 1 kHz calibration tone; not a voltage setting")
    parser.add_argument("--output-dir", type=Path, default=Path("data/master"))
    args = parser.parse_args(argv)
    try:
        if args.expected_personal < 0 or args.expected_librispeech < 0 or args.expected_public < 0:
            raise ValueError("expected clip counts cannot be negative")
        if args.expected_librispeech and args.librispeech_root is None:
            raise ValueError("--librispeech-root is required unless --expected-librispeech 0")
        if args.expected_public and args.public_manifest is None:
            raise ValueError("--public-manifest is required unless --expected-public 0")
        entries = personal_entries(args.personal_manifest, args.expected_personal)
        entries += librispeech_entries(args.librispeech_root, args.expected_librispeech, 3.0, 7.0) if args.expected_librispeech else []
        entries += public_entries(args.public_manifest, args.expected_public) if args.expected_public else []
        result = build(entries, args.output_dir, args.sample_rate, args.gap_seconds,
                       args.calibration_seconds, args.calibration_amplitude)
        print(f"Built {len(result['clips'])} clips, with coded start and end sync markers.")
        print(f"Manifest: {args.output_dir / 'master_manifest.json'}")
        print("Clean paths in the manifest point to actual processed individual WAV clips.")
        return 0
    except (OSError, ValueError, ImportError) as exc:
        print(f"Corpus build failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

