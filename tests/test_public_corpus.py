import importlib.util
import sys
import tempfile
import unittest
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


prepare = load("prepare_public_corpus", "0_prepare_public_corpus.py")
builder = load("build_master_corpus", "2_build_master_corpus.py")


class Samples:
    shape = (24800, 1)
    def __len__(self):
        return self.shape[0]
    def __getitem__(self, key):
        return array("f", [0.1]) * self.shape[0]


class FakeSoundFile:
    @staticmethod
    def read(stream, dtype, always_2d):
        return Samples(), 8000


class PublicCorpusTests(unittest.TestCase):
    def row(self, item_id, speaker, file):
        return {"id": item_id, "speaker_id": speaker, "file": file,
                "audio": {"bytes": b"fake", "path": file}, "text": "hello world"}

    def test_source_identity_and_no_fabricated_speaker(self):
        f = {"id": 42, "path": "42_audio.wav",
             "audio": {"bytes": b"fake"}, "transcription": "A sample"}
        x = prepare.item_metadata(f, "fleurs-en_us-test", None)
        self.assertEqual(x["dataset_id"], "42")
        self.assertIsNone(x["speaker_id"])
        self.assertEqual(x["dataset_revision"], "main (unpinned)")
        self.assertNotEqual(x["id"], prepare.make_clip_id("fleurs", "42", "another.wav"))

    def test_stream_selection_cap_and_provenance_through_builder(self):
        rows = [self.row("1", 10, "a.flac"), self.row("2", 10, "b.flac"),
                self.row("3", 11, "c.flac")]
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            selected, speakers, skipped = prepare.stage_dataset(
                rows, "librispeech-test-clean", "testrevision", 2, directory,
                FakeSoundFile(), set(), max_per_speaker=1)
            self.assertEqual(len(selected), 2)
            self.assertEqual(skipped["speaker_cap"], 1)
            prepare.write_json(directory / "public_manifest.json", selected)
            entries = builder.public_entries(directory / "public_manifest.json", 2)
            result = builder.build(entries, directory / "master", 8000, 0.25)
            self.assertEqual(result["clips"][0]["dataset_revision"], "testrevision")
            self.assertEqual(result["clips"][0]["speaker_id"], "10")
            self.assertEqual(result["clips"][0]["source_rate_hz"], 8000)
            with self.assertRaises(ValueError):
                builder.public_entries(directory / "public_manifest.json", 3)


if __name__ == "__main__":
    unittest.main()

