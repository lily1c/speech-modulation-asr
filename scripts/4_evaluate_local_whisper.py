import argparse, json, os, re
from faster_whisper import WhisperModel
from jiwer import wer, cer

def norm(t):
    t = re.sub(r"[^\w\s']", "", t.lower().strip())
    return re.sub(r"\s+", " ", t)

parser = argparse.ArgumentParser()
parser.add_argument("--manifest", default="data/master/master_manifest.json")
parser.add_argument("--mode", choices=["clean", "capture"], required=True)
parser.add_argument("--capture-dir", default="")
parser.add_argument("--condition", required=True)
parser.add_argument("--model", default="small.en")
parser.add_argument("--output-dir", required=True)
args = parser.parse_args()

os.makedirs(args.output_dir, exist_ok=True)
model = WhisperModel(args.model, device="cpu", compute_type="int8")

with open(args.manifest) as f:
    data = json.load(f)
items = data["clips"] if isinstance(data, dict) and "clips" in data else data

refs, hyps, rows = [], [], []
for item in items:
    clip_id = item["id"]
    wav_path = item["clean_path"] if args.mode == "clean" else os.path.join(args.capture_dir, f"{clip_id}.wav")
    segments, _ = model.transcribe(wav_path, language="en", beam_size=1, temperature=0.0)
    hyp_text = " ".join(s.text for s in segments)
    
    r, h = norm(item["text"]), norm(hyp_text)
    refs.append(r)
    hyps.append(h)
    rows.append({"id": clip_id, "ref": r, "hyp": h, "wer": round(wer(r, h), 4)})

summary = {
    "condition": args.condition,
    "model": f"faster-whisper-{args.model}",
    "overall_wer": round(wer(refs, hyps), 4),
    "overall_cer": round(cer(refs, hyps), 4),
    "utterances": rows
}
with open(os.path.join(args.output_dir, "wer_results.json"), "w") as f:
    json.dump(summary, f, indent=2)

print(f"[{args.condition}] Overall WER: {summary['overall_wer']*100:.2f}% | CER: {summary['overall_cer']*100:.2f}%")
