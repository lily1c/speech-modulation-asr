#!/usr/bin/env python3
"""Transcribe complete clean or captured clips and calculate WER/CER.

Calling this script uploads the selected audio to the OpenAI API and may incur
charges. It never runs during import, tests, or repository setup.
"""
from __future__ import annotations
import argparse
import csv
from pathlib import Path
import sys
from week1_common import check_id, inspect, read_audio, read_json, write_json

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from speech_eval import Counts, normalize_words, score  # noqa: E402


def char_distance(a: str, b: str) -> int:
    previous = list(range(len(b)+1))
    for i, ca in enumerate(a, 1):
        row = [i]
        for j, cb in enumerate(b, 1):
            row.append(min(previous[j]+1, row[-1]+1, previous[j-1]+(ca != cb)))
        previous = row
    return previous[-1]


def select_and_validate(manifest, mode, capture_dir=None, manifest_path=None):
    """Check every expected clip before opening an API client or uploading audio."""
    if not isinstance(manifest, dict) or not isinstance(manifest.get("clips"), list) or not manifest["clips"]:
        raise ValueError("master manifest has no clips")
    clips = manifest["clips"]
    expected = [check_id(c.get("id", "")) for c in clips]
    if len(set(expected)) != len(expected):
        raise ValueError("duplicate clip IDs in master manifest")
    captured = {}
    if mode == "capture":
        if capture_dir is None:
            raise ValueError("--capture-dir is required for capture mode")
        cap = read_json(capture_dir / "capture_manifest.json")
        if not isinstance(cap.get("clips"), list):
            raise ValueError("invalid capture manifest")
        if manifest_path is not None and Path(cap.get("source_manifest", "")).resolve() != manifest_path.resolve():
            raise ValueError("capture was generated using a different master manifest")
        for item in cap["clips"]:
            clip_id = check_id(item.get("id", ""))
            if clip_id in captured:
                raise ValueError(f"duplicate captured clip: {clip_id}")
            captured[clip_id] = Path(item.get("path", ""))
        missing = sorted(set(expected) - set(captured))
        extra = sorted(set(captured) - set(expected))
        if missing or extra:
            raise ValueError(f"capture clip IDs do not match manifest; missing={missing}, extra={extra}")
    elif mode != "clean":
        raise ValueError("mode must be clean or capture")
    result = []
    for clip in clips:
        clip_id = clip["id"]
        text = clip.get("text")
        if not isinstance(text, str) or not normalize_words(text):
            raise ValueError(f"{clip_id}: reference transcript is missing or empty")
        path = Path(clip.get("clean_path", "")) if mode == "clean" else captured[clip_id]
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"{clip_id}: missing or empty audio file: {path}")
        if path.stat().st_size > 25_000_000:
            raise ValueError(f"{clip_id}: audio exceeds the documented 25 MB upload limit")
        samples, sr = read_audio(path)
        if sr != manifest.get("sample_rate") or len(samples) != clip["end_sample"]-clip["start_sample"]:
            raise ValueError(f"{clip_id}: incomplete audio or wrong sample rate in {path}")
        inspect(samples)
        result.append((clip, path))
    return result


def evaluate(client, selected, model, temperature, language):
    rows = []
    totals = Counts()
    char_errors = 0
    char_count = 0
    for clip, path in selected:
        kwargs = {"model": model, "temperature": temperature}
        if language:
            if model == "gpt-transcribe":
                kwargs["extra_body"] = {"languages": [language]}
            else:
                kwargs["language"] = language
        try:
            with path.open("rb") as audio:
                response = client.audio.transcriptions.create(file=audio, **kwargs)
        except Exception as exc:
            raise RuntimeError(
                f"API transcription failed for {clip['id']} ({type(exc).__name__}); "
                f"{len(rows)} earlier request(s) may already have incurred charges"
            ) from exc
        transcript = getattr(response, "text", None)
        if not isinstance(transcript, str):
            raise ValueError(f"{clip['id']}: API response did not contain a text transcript")
        result = score(clip["text"], transcript)
        totals += result
        ref_chars = " ".join(normalize_words(clip["text"]))
        hyp_chars = " ".join(normalize_words(transcript))
        clip_char_errors = char_distance(ref_chars, hyp_chars)
        char_errors += clip_char_errors
        char_count += len(ref_chars)
        rows.append({"clip_id": clip["id"], "source": clip.get("source", ""),
                     "reference": clip["text"], "hypothesis": transcript,
                     "substitutions": result.substitutions, "deletions": result.deletions,
                     "insertions": result.insertions, "reference_words": result.reference_words,
                     "wer": result.wer, "character_errors": clip_char_errors,
                     "reference_characters": len(ref_chars), "cer": clip_char_errors/len(ref_chars)})
        print(f"Transcribed {len(rows)}/{len(selected)}: {clip['id']}")
    return rows, totals, char_errors, char_count


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, default=Path("data/master/master_manifest.json"))
    p.add_argument("--mode", choices=("clean", "capture"), required=True)
    p.add_argument("--capture-dir", type=Path)
    p.add_argument("--condition", required=True)
    p.add_argument("--model", required=True, help="exact OpenAI transcription model to use consistently across runs")
    p.add_argument("--language", help="optional language code, e.g. en")
    p.add_argument("--temperature", type=float, default=0.0)
    p.add_argument("--output-dir", type=Path, required=True, help="new local directory for real results")
    args = p.parse_args(argv)
    try:
        check_id(args.condition)
        if not args.model.strip() or not 0 <= args.temperature <= 1:
            raise ValueError("model must be nonempty and temperature must be between 0 and 1")
        if args.output_dir.exists():
            raise ValueError(f"refusing to overwrite output directory: {args.output_dir}")
        manifest = read_json(args.manifest)
        selected = select_and_validate(manifest, args.mode, args.capture_dir, args.manifest)
        # No API key is read or request made until every input has passed validation.
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ValueError("OpenAI transcription requires the openai Python package") from exc
        try:
            client = OpenAI()
        except Exception as exc:
            raise RuntimeError(f"could not initialize API client ({type(exc).__name__}); check local configuration") from exc
        rows, totals, char_errors, char_count = evaluate(client, selected, args.model, args.temperature, args.language)
        args.output_dir.mkdir(parents=True)
        with (args.output_dir / "transcripts.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["condition", "clip_id", "source", "reference", "hypothesis",
                                                  "substitutions", "deletions", "insertions", "reference_words",
                                                  "wer", "character_errors", "reference_characters", "cer"])
            writer.writeheader()
            writer.writerows({"condition": args.condition, **row} for row in rows)
        write_json(args.output_dir / "summary.json", {
            "condition": args.condition, "mode": args.mode, "model": args.model,
            "temperature": args.temperature, "language": args.language,
            "normalization": "Unicode NFKC, casefold, punctuation removed except internal apostrophes; numbers not expanded",
            "utterances": len(rows), "substitutions": totals.substitutions,
            "deletions": totals.deletions, "insertions": totals.insertions,
            "reference_words": totals.reference_words, "pooled_wer": totals.wer,
            "character_errors": char_errors, "reference_characters": char_count,
            "pooled_cer": char_errors/char_count, "source_manifest": str(args.manifest.resolve())})
        print(f"Pooled WER: {totals.wer:.1%}; pooled CER: {char_errors/char_count:.1%}")
        print(f"Actual transcripts and settings saved in {args.output_dir}")
        return 0
    except (OSError, ValueError, ImportError, RuntimeError) as exc:
        print(f"Evaluation failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

