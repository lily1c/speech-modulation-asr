"""Synthetic, offline tests for the Week 1 audio tools; no microphone/API used."""
from array import array
import importlib.util
import math
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from week1_common import find_marker, inspect, make_sync, read_audio, read_json, write_wav


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load("week1_builder", "2_build_master_corpus.py")
harness = load("week1_harness", "3_play_and_record_harness.py")
evaluation = load("week1_evaluation", "4_evaluate_baseline_wer.py")


def tone(sr, duration, frequency=570):
    return array("f", (0.25*math.sin(2*math.pi*frequency*i/sr) for i in range(round(sr*duration))))


class SyncTests(unittest.TestCase):
    def test_inverted_delayed_coded_marker_is_found(self):
        sr = 8000
        marker = make_sync(sr)
        capture = array("f", [0.0])*203
        capture.extend(array("f", (-0.5*x for x in marker)))
        capture.extend(array("f", [0.0])*100)
        lag, correlation = find_marker(capture, marker, 0, 300, sr, 0.6)
        self.assertEqual(lag, 203)
        self.assertLess(correlation, -0.99)

    def test_periodic_tone_does_not_match_sync_cue(self):
        sr = 8000
        marker = make_sync(sr)
        capture = tone(sr, 0.8, 1000)
        with self.assertRaisesRegex(ValueError, "sync not found"):
            find_marker(capture, marker, 0, 800, sr, 0.6)

    def test_clipping_is_not_hidden_by_normalization(self):
        with self.assertRaisesRegex(ValueError, "full scale"):
            inspect(array("f", [0.1, -1.0, 0.2]))


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.sr = 8000
        self.entries = []
        for i in range(2):
            path = self.root / f"original{i}.wav"
            write_wav(path, tone(self.sr, 0.15, 570+i*120), self.sr)
            self.entries.append({"id": f"clip{i}", "source": "synthetic",
                                 "path": path, "text": f"hello {i}"})
        self.manifest = builder.build(self.entries, self.root/"master", self.sr, 0.3)
        self.master, _ = read_audio(Path(self.manifest["master_audio"]))

    def capture(self, lag=128, invert=False, drift=0):
        values = array("f", [0.0])*lag
        pivot = self.manifest["end_sync_sample"]
        sign = -1 if invert else 1
        values.extend(array("f", (sign*x for x in self.master[:pivot])))
        values.extend(array("f", [0.0])*drift)
        values.extend(array("f", (sign*x for x in self.master[pivot:])))
        return values

    def test_real_clean_paths_and_all_clips_in_manifest(self):
        selected = evaluation.select_and_validate(self.manifest, "clean")
        self.assertEqual(len(selected), 2)
        self.assertTrue(all(p.is_file() for _, p in selected))
        self.assertNotEqual(selected[0][1], Path(self.manifest["master_audio"]))
        selected[0][1].unlink()
        with self.assertRaisesRegex(ValueError, "missing or empty audio"):
            evaluation.select_and_validate(self.manifest, "clean")

    def test_delayed_inverted_signal_and_end_sync(self):
        slices, metrics = harness.align_and_slice(self.manifest, self.master,
                                                  self.capture(invert=True), self.sr, 0.05, 0.6, 1.0)
        self.assertEqual(len(slices), 2)
        self.assertEqual(metrics["start_lag_samples"], 128)
        self.assertEqual(metrics["end_lag_samples"], 128)
        self.assertTrue(metrics["inverted"])
        first = self.manifest["clips"][0]
        self.assertEqual(len(slices[0][1]), first["end_sample"]-first["start_sample"])
        self.assertAlmostEqual(slices[0][1][3], -self.master[first["start_sample"]+3], places=5)

    def test_truncated_tail_or_clock_drift_is_rejected(self):
        incomplete = self.capture()[:-len(make_sync(self.sr))//2]
        with self.assertRaises(ValueError):
            harness.align_and_slice(self.manifest, self.master, incomplete, self.sr, 0.05, 0.6, 1.0)
        with self.assertRaisesRegex(ValueError, "clock drift"):
            harness.align_and_slice(self.manifest, self.master, self.capture(drift=100), self.sr, 0.05, 0.6, 1.0)

    def test_missing_or_incomplete_personal_manifest_is_not_skipped(self):
        p = self.root/"personal.json"
        p.write_text('[{"id":"a","path":"missing.wav","text":"hi"}]', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "expected 2"):
            builder.personal_entries(p, 2)
        with self.assertRaisesRegex(ValueError, "not found"):
            builder.personal_entries(p, 1)

    def test_incomplete_capture_manifest_is_rejected(self):
        directory = self.root / "capture"
        directory.mkdir()
        (directory/"capture_manifest.json").write_text('{"clips": []}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "missing="):
            evaluation.select_and_validate(self.manifest, "capture", directory)

    def test_mocked_transcription_no_network(self):
        class Response:
            text = "hello zero"
        class Transcriptions:
            def __init__(self): self.calls = []
            def create(self, **kwargs):
                self.calls.append({"model": kwargs["model"], "temperature": kwargs["temperature"],
                                   "extra_body": kwargs.get("extra_body"), "bytes": len(kwargs["file"].read())})
                return Response()
        class Obj: pass
        transcriptions = Transcriptions()
        client = Obj()
        client.audio = Obj()
        client.audio.transcriptions = transcriptions
        selected = evaluation.select_and_validate(self.manifest, "clean")[:1]
        rows, totals, errors, characters = evaluation.evaluate(client, selected, "gpt-transcribe", 0.0, "en")
        self.assertEqual(rows[0]["hypothesis"], "hello zero")
        self.assertEqual(totals.substitutions, 1)
        self.assertEqual(transcriptions.calls[0]["extra_body"], {"languages": ["en"]})
        self.assertGreater(transcriptions.calls[0]["bytes"], 44)


if __name__ == "__main__":
    unittest.main()

