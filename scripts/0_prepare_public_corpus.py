#!/usr/bin/env python3
"""Explicitly download selected LibriSpeech and FLEURS clips for the v4 corpus.

Network access occurs only when run. Dataset materials are saved locally, not
committed; obey dataset licenses. Selection is reproducible only with pinned
dataset revisions and recorded IDs.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

from week1_common import inspect, write_json, write_wav


def make_clip_id(prefix, dataset_id, original_filename):
    """Use original identity and path; FLEURS text IDs can repeat per speaker."""
    key = f"{dataset_id}\0{original_filename}"
    return prefix + "_" + sha256(key.encode("utf-8")).hexdigest()[:20]


def item_metadata(item, source, revision):
    """Extract the published dataset identity without claiming demographic balance."""
    raw_id = item.get("id")
    if raw_id is None:
        raise ValueError(f"{source}: dataset row has no id")
    audio = item.get("audio")
    if not isinstance(audio, dict):
        raise ValueError(f"{source}: expected non-decoded audio bytes/path")
    filename = str(item.get("path") or item.get("file") or audio.get("path") or "")
    if not filename:
        raise ValueError(f"{source}: dataset row has no original audio filename")
    text = item.get("text") if source == "librispeech-test-clean" else item.get("transcription")
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"{source}: dataset row has no transcript")
    return {
        "id": make_clip_id("libri" if source.startswith("librispeech") else "fleurs", str(raw_id), filename),
        "dataset_id": str(raw_id),
        "speaker_id": str(item["speaker_id"]) if item.get("speaker_id") is not None else None,
        "original_filename": filename,
        "source": source,
        "text": text.strip(),
        "dataset_url": ("https://huggingface.co/datasets/openslr/librispeech_asr"
                        if source.startswith("librispeech") else "https://huggingface.co/datasets/google/fleurs"),
        "dataset_revision": revision or "main (unpinned)",
        "license": "CC BY 4.0",
    }


def audio_file(item):
    """Read embedded bytes or an existing local file, never trust remote paths."""
    audio = item["audio"]
    data = audio.get("bytes")
    if data is not None:
        return BytesIO(data)
    path = audio.get("path")
    if path and Path(path).is_file():
        return str(path)
    raise ValueError("audio row contains neither embedded bytes nor an existing local path")


def stage_dataset(rows, source, revision, count, output, sf, seen, max_per_speaker=5):
    """Select suitable audio from a streaming split and write PCM16 clips."""
    entries = []
    speakers = Counter()
    skipped = Counter()
    if count < 0 or max_per_speaker < 1:
        raise ValueError("counts must be non-negative and max-per-speaker positive")
    if count == 0:
        return entries, speakers, skipped
    for item in rows:
        meta = item_metadata(item, source, revision)
        if meta["id"] in seen:
            skipped["duplicate"] += 1
            continue
        # FLEURS published row schema has no speaker ID; do not guess.
        speaker = meta["speaker_id"]
        if speaker and speakers[speaker] >= max_per_speaker:
            skipped["speaker_cap"] += 1
            continue
        samples, sr = sf.read(audio_file(item), dtype="float32", always_2d=True)
        if samples.shape[1] != 1:
            raise ValueError(f"{meta['id']}: source audio is not mono")
        seconds = len(samples) / sr if sr else 0
        if not 3.0 <= seconds <= 7.5:
            skipped["duration"] += 1
            continue
        try:
            peak, _ = inspect(samples[:, 0])
            if peak < 0.001:
                raise ValueError("silent")
        except ValueError:
            skipped["silent_or_clipped"] += 1
            continue
        filename = meta["id"] + ".wav"
        write_wav(output / filename, samples[:, 0], int(sr))
        meta["path"] = filename
        meta["source_rate_hz"] = int(sr)
        entries.append(meta)
        seen.add(meta["id"])
        if speaker:
            speakers[speaker] += 1
        if len(entries) >= count:
            break
    if len(entries) != count:
        raise ValueError(f"{source}: obtained {len(entries)} of {count} eligible clips; "
                         f"partial files remain in {output}; choose a new output directory to retry")
    return entries, speakers, skipped


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-dir", type=Path, default=Path("data/public_corpus"))
    p.add_argument("--librispeech-count", type=int, default=50)
    p.add_argument("--fleurs-count", type=int, default=15)
    p.add_argument("--max-per-speaker", type=int, default=5,
                   help="upper bound for each known LibriSpeech speaker")
    p.add_argument("--libri-revision", help="optional pinned Hugging Face revision")
    p.add_argument("--fleurs-revision", help="optional pinned Hugging Face revision")
    args = p.parse_args(argv)
    try:
        if args.librispeech_count < 0 or args.fleurs_count < 0 or args.max_per_speaker < 1:
            raise ValueError("counts must be non-negative and max-per-speaker positive")
        if args.librispeech_count + args.fleurs_count == 0:
            raise ValueError("select at least one clip")
        if args.output_dir.exists():
            raise ValueError(f"refusing to overwrite {args.output_dir}; choose a new output directory")
        try:
            from datasets import load_dataset
            import soundfile as sf
        except ImportError as exc:
            raise ValueError("requires datasets>=4.8.3 and soundfile; see scripts/README.md") from exc
        args.output_dir.mkdir(parents=True)
        all_entries, seen = [], set()
        specs = [
            ("openslr/librispeech_asr", "clean", "librispeech-test-clean",
             args.libri_revision, args.librispeech_count),
            ("google/fleurs", "en_us", "fleurs-en_us-test",
             args.fleurs_revision, args.fleurs_count),
        ]
        for name, config, source, revision, count in specs:
            if not count:
                continue
            kwargs = {"split": "test", "streaming": True}
            if revision:
                kwargs["revision"] = revision
            print(f"Streaming {count} eligible clips from {name} ({config}, test)...")
            # Official iterable datasets API returns encoded bytes/path without
            # TorchCodec, rather than executing remote dataset scripts.
            rows = load_dataset(name, config, **kwargs).decode(False)
            entries, speakers, skipped = stage_dataset(rows, source, revision, count,
                                                       args.output_dir, sf, seen, args.max_per_speaker)
            all_entries.extend(entries)
            write_json(args.output_dir / "public_manifest.json", all_entries)
            print(f"Selected {len(entries)} from {source}; known speakers={len(speakers)}; skipped={dict(skipped)}")
        print(f"Saved {len(all_entries)} clips and {args.output_dir / 'public_manifest.json'}")
        print("Verify transcripts and IDs. Dataset audio remains local; selection is not demographic balancing.")
        return 0
    except (OSError, ValueError, ImportError, RuntimeError) as exc:
        print(f"Dataset preparation failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

