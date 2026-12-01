"""Tests for transcript normalization, edit distance and pooled WER."""

from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import speech_eval


class ScoreTests(unittest.TestCase):
    def test_normalization_is_case_and_punctuation_insensitive(self):
        result = speech_eval.score("HELLO, world! It’s ready.", "hello world it's READY")
        self.assertEqual(result.errors, 0)
        self.assertEqual(result.reference_words, 4)

    def test_substitution_deletion_and_insertion(self):
        self.assertEqual(speech_eval.score("a cat", "a dog"), speech_eval.Counts(1, 0, 0, 2))
        self.assertEqual(speech_eval.score("a small cat", "a cat"), speech_eval.Counts(0, 1, 0, 3))
        self.assertEqual(speech_eval.score("a cat", "a small cat"), speech_eval.Counts(0, 0, 1, 2))

    def test_empty_hypothesis_counts_all_reference_words_as_deletions(self):
        self.assertEqual(speech_eval.score("hello there", ""), speech_eval.Counts(0, 2, 0, 2))

    def test_empty_or_punctuation_only_reference_is_invalid(self):
        for reference in ("", "  ", "!? --"):
            with self.subTest(reference=reference), self.assertRaises(ValueError):
                speech_eval.score(reference, "words")

    def test_wer_can_exceed_one(self):
        result = speech_eval.score("one", "one two three")
        self.assertEqual(result.insertions, 2)
        self.assertEqual(result.wer, 2.0)


class CsvTests(unittest.TestCase):
    def test_pooled_wer_is_weighted_by_reference_words(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "input.csv"
            p.write_text(
                "condition,reference,hypothesis\n"
                "AM,one,wrong\n"
                "AM,one two three four five six seven eight nine,one two three four five six seven eight nine\n",
                encoding="utf-8",
            )
            details, totals = speech_eval.read_results(p)
            self.assertEqual(len(details), 2)
            self.assertEqual(totals["AM"].reference_words, 10)
            self.assertAlmostEqual(totals["AM"].wer, 0.1)

    def test_blank_hypothesis_is_allowed_but_missing_field_is_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "input.csv"
            p.write_text("condition,reference,hypothesis\nAM,hello,\n", encoding="utf-8")
            _, totals = speech_eval.read_results(p)
            self.assertEqual(totals["AM"].deletions, 1)
            p.write_text("condition,reference,hypothesis\nAM,hello\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "hypothesis field is missing"):
                speech_eval.read_results(p)

    def test_missing_columns_and_empty_files_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "input.csv"
            p.write_text("condition,reference\nAM,hello\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "hypothesis"):
                speech_eval.read_results(p)
            p.write_text("condition,reference,hypothesis\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no transcript rows"):
                speech_eval.read_results(p)

    def test_cli_exports_and_protects_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "input.csv"
            p.write_text("clip_id,condition,reference,hypothesis\na,AM,hello world,hello\n", encoding="utf-8")
            out = Path(tmp) / "out" / "summary.csv"
            with redirect_stdout(io.StringIO()):
                self.assertEqual(speech_eval.main([str(p), "--summary-csv", str(out)]), 0)
            self.assertIn("0.500000", out.read_text(encoding="utf-8"))
            original = p.read_text(encoding="utf-8")
            with redirect_stderr(io.StringIO()):
                self.assertEqual(speech_eval.main([str(p), "--summary-csv", str(p)]), 2)
            self.assertEqual(p.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
