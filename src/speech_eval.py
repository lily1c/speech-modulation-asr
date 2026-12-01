#!/usr/bin/env python3
"""Score speech-recognition transcripts by condition using word error rate.

The input is a UTF-8 CSV with condition, reference, and hypothesis columns.
An optional clip_id column is used in the per-utterance output. This program
evaluates existing transcripts; it does not run speech recognition or model a
communications link.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
import re
import sys
import unicodedata


# Keep words and internal apostrophes; ignore case and other punctuation.
# Numerals remain numerals and are not converted to spoken words.
WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)*", re.UNICODE)


def normalize_words(text: str) -> list[str]:
    """Apply the same simple normalization to reference and hypothesis."""
    text = unicodedata.normalize("NFKC", text).casefold()
    text = text.replace("\N{RIGHT SINGLE QUOTATION MARK}", "'")
    text = text.replace("\N{LEFT SINGLE QUOTATION MARK}", "'")
    return WORD.findall(text)


@dataclass(frozen=True)
class Counts:
    substitutions: int = 0
    deletions: int = 0
    insertions: int = 0
    reference_words: int = 0

    @property
    def errors(self) -> int:
        return self.substitutions + self.deletions + self.insertions

    @property
    def wer(self) -> float:
        if self.reference_words == 0:
            raise ValueError("reference must contain at least one word")
        return self.errors / self.reference_words

    def __add__(self, other: Counts) -> Counts:
        return Counts(
            self.substitutions + other.substitutions,
            self.deletions + other.deletions,
            self.insertions + other.insertions,
            self.reference_words + other.reference_words,
        )


def score(reference: str, hypothesis: str) -> Counts:
    """Return one minimum-edit alignment's substitutions, deletions and insertions.

    If several alignments have the same minimum total errors, deterministic
    tie-breaking prefers substitution, then deletion, then insertion. The total
    WER is unaffected by this choice, though individual S/D/I counts can vary.
    An empty hypothesis is a valid all-deletion result.
    """
    ref = normalize_words(reference)
    hyp = normalize_words(hypothesis)
    if not ref:
        raise ValueError("reference must contain at least one word")

    n, m = len(ref), len(hyp)
    distance = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        distance[i][0] = i
    for j in range(m + 1):
        distance[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            distance[i][j] = min(
                distance[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]),
                distance[i - 1][j] + 1,
                distance[i][j - 1] + 1,
            )

    substitutions = deletions = insertions = 0
    i, j = n, m
    while i or j:
        if i and j and ref[i - 1] == hyp[j - 1] and distance[i][j] == distance[i - 1][j - 1]:
            i -= 1
            j -= 1
        elif i and j and distance[i][j] == distance[i - 1][j - 1] + 1:
            substitutions += 1
            i -= 1
            j -= 1
        elif i and distance[i][j] == distance[i - 1][j] + 1:
            deletions += 1
            i -= 1
        else:
            insertions += 1
            j -= 1
    return Counts(substitutions, deletions, insertions, n)


def read_results(path: Path) -> tuple[list[dict[str, object]], dict[str, Counts]]:
    """Load and score all CSV rows, returning per-utterance and pooled counts."""
    details: list[dict[str, object]] = []
    totals: dict[str, Counts] = {}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        required = {"condition", "reference", "hypothesis"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError("missing required CSV columns: " + ", ".join(sorted(missing)))
        for row in reader:
            line = reader.line_num
            if row.get("condition") is None or not row["condition"].strip():
                raise ValueError(f"line {line}: condition must not be empty")
            if row.get("reference") is None:
                raise ValueError(f"line {line}: reference is missing")
            if row.get("hypothesis") is None:
                raise ValueError(f"line {line}: hypothesis field is missing (use an empty field for no words)")
            condition = row["condition"].strip()
            try:
                counts = score(row["reference"], row["hypothesis"])
            except ValueError as error:
                raise ValueError(f"line {line}: {error}") from error
            clip_id = (row.get("clip_id") or "").strip() or f"line-{line}"
            details.append({"clip_id": clip_id, "condition": condition, "counts": counts})
            totals[condition] = totals.get(condition, Counts()) + counts
    if not details:
        raise ValueError("CSV contains no transcript rows")
    return details, totals


def write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def count_columns(counts: Counts) -> dict[str, object]:
    return {
        "substitutions": counts.substitutions,
        "deletions": counts.deletions,
        "insertions": counts.insertions,
        "reference_words": counts.reference_words,
        "wer": f"{counts.wer:.6f}",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", type=Path, help="CSV containing condition, reference, hypothesis")
    parser.add_argument("--details-csv", type=Path, help="optional destination for per-utterance scores")
    parser.add_argument("--summary-csv", type=Path, help="optional destination for pooled condition scores")
    args = parser.parse_args(argv)
    try:
        # Avoid destroying the input, including when paths use different spelling.
        input_path = args.input_csv.resolve()
        targets = [p.resolve() for p in (args.details_csv, args.summary_csv) if p is not None]
        if input_path in targets or len(targets) != len(set(targets)):
            raise ValueError("input and output CSV paths must all be different")
        details, totals = read_results(args.input_csv)
        detail_rows = [
            {"clip_id": item["clip_id"], "condition": item["condition"], **count_columns(item["counts"])}
            for item in details
        ]
        summary_rows = [
            {"condition": condition, "utterances": sum(item["condition"] == condition for item in details), **count_columns(counts)}
            for condition, counts in sorted(totals.items())
        ]
        print("Per utterance (WER = (S + D + I) / reference words)")
        for item in details:
            counts = item["counts"]
            print(f"  {item['clip_id']} [{item['condition']}]: {counts.wer:.1%} "
                  f"(S={counts.substitutions}, D={counts.deletions}, I={counts.insertions}, N={counts.reference_words})")
        print("\nPooled by condition (total errors / total reference words)")
        for condition, counts in sorted(totals.items()):
            print(f"  {condition}: {counts.wer:.1%} "
                  f"(S={counts.substitutions}, D={counts.deletions}, I={counts.insertions}, N={counts.reference_words})")
        base_fields = ["substitutions", "deletions", "insertions", "reference_words", "wer"]
        if args.details_csv:
            write_csv(args.details_csv, ["clip_id", "condition", *base_fields], detail_rows)
        if args.summary_csv:
            write_csv(args.summary_csv, ["condition", "utterances", *base_fields], summary_rows)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
