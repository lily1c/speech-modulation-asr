#!/usr/bin/env python3
"""Capture or analyze a trainer loopback and split it using two coded sync cues."""
from __future__ import annotations
import argparse
from array import array
from pathlib import Path
import sys
from week1_common import check_id, find_marker, inspect, make_sync, read_audio, read_json, write_json, write_wav


def validate_manifest(manifest):
    required = {"sample_rate", "master_audio", "start_sync_sample", "end_sync_sample",
                "sync_length_samples", "clips"}
    if not isinstance(manifest, dict) or not required.issubset(manifest):
        raise ValueError("invalid master manifest")
    clips = manifest["clips"]
    if not isinstance(clips, list) or not clips:
        raise ValueError("master manifest has no clips")
    ids = []
    previous = -1
    for clip in clips:
        ids.append(check_id(clip.get("id", "")))
        start, end = clip.get("start_sample"), clip.get("end_sample")
        if not isinstance(start, int) or not isinstance(end, int) or start < previous or end <= start:
            raise ValueError(f"invalid or overlapping clip interval for {clip.get('id')}")
        if end > manifest["end_sync_sample"]:
            raise ValueError("clip extends beyond end sync marker")
        previous = end
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate clip IDs in master manifest")


def align_and_slice(manifest, master, recorded, sr, max_lag_seconds, threshold, max_drift_ms):
    validate_manifest(manifest)
    if sr != manifest["sample_rate"]:
        raise ValueError("recording sample rate does not match the master manifest")
    inspect(recorded)
    marker = make_sync(sr)
    n = len(marker)
    start = manifest["start_sync_sample"]
    end = manifest["end_sync_sample"]
    if manifest["sync_length_samples"] != n or start < 0 or end <= start or end+n > len(master):
        raise ValueError("invalid sync positions or missing end marker in master")
    # Confirm manifest cue matches the actual master before processing a capture.
    if max(abs(master[start+i]-marker[i]) for i in range(n)) > 0.0001:
        raise ValueError("master audio does not match its start sync marker")
    if max(abs(master[end+i]-marker[i]) for i in range(n)) > 0.0001:
        raise ValueError("master audio does not match its end sync marker")
    max_lag = round(max_lag_seconds*sr)
    lag1, corr1 = find_marker(recorded, marker, start, max_lag, sr, threshold)
    lag2, corr2 = find_marker(recorded, marker, end, max_lag, sr, threshold)
    if corr1*corr2 < 0:
        raise ValueError("start and end marker polarities differ; check recording and signal path")
    drift_ms = (lag2-lag1)*1000/sr
    if abs(drift_ms) > max_drift_ms:
        raise ValueError(f"clock drift {drift_ms:.2f} ms exceeds {max_drift_ms:.2f} ms; recapture or align with a validated drift correction")
    slices = []
    for clip in manifest["clips"]:
        a, b = clip["start_sample"]+lag1, clip["end_sample"]+lag1
        if a < 0 or b > len(recorded) or b <= a:
            raise ValueError(f"incomplete captured clip {clip['id']}: samples {a}:{b}, capture has {len(recorded)}")
        slices.append((clip["id"], array("f", recorded[a:b])))
    return slices, {"start_lag_samples": lag1, "end_lag_samples": lag2,
                    "drift_ms": round(drift_ms, 4), "start_correlation": round(corr1, 4),
                    "end_correlation": round(corr2, 4), "inverted": corr1 < 0}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, default=Path("data/master/master_manifest.json"))
    p.add_argument("--condition", help="safe experiment label, e.g. clean_loopback; required except with --list-devices")
    p.add_argument("--output-root", type=Path, default=Path("recordings"))
    p.add_argument("--capture-wav", type=Path, help="analyze an existing mono PCM16 capture without opening audio devices")
    p.add_argument("--sample-rate", type=int, default=24000)
    p.add_argument("--tail-seconds", type=float, default=3.0, help="zeros played after master to capture the end of a delayed signal")
    p.add_argument("--max-lag-seconds", type=float, default=2.0)
    p.add_argument("--max-drift-ms", type=float, default=20.0)
    p.add_argument("--min-correlation", type=float, default=0.55)
    p.add_argument("--input-device", help="sounddevice input device name or numeric ID")
    p.add_argument("--output-device", help="sounddevice output device name or numeric ID")
    p.add_argument("--list-devices", action="store_true")
    args = p.parse_args(argv)
    try:
        if args.list_devices:
            import sounddevice as sd
            print(sd.query_devices())
            return 0
        condition = check_id(args.condition)
        target = args.output_root / condition
        if target.exists():
            raise ValueError(f"refusing to overwrite existing condition directory: {target}")
        if args.max_lag_seconds < 0 or args.max_drift_ms < 0 or args.tail_seconds < args.max_lag_seconds:
            raise ValueError("max lag and drift must be nonnegative and tail must be at least max lag")
        manifest = read_json(args.manifest)
        validate_manifest(manifest)
        master, source_rate = read_audio(Path(manifest["master_audio"]))
        if source_rate != args.sample_rate or source_rate != manifest["sample_rate"]:
            raise ValueError("master, requested, and manifest sample rates must match")
        if args.capture_wav:
            captured, capture_rate = read_audio(args.capture_wav)
            if capture_rate != source_rate:
                raise ValueError("capture sample rate must match the master")
        else:
            try:
                import numpy as np
                import sounddevice as sd
            except ImportError as exc:
                raise ValueError("live playback/capture requires numpy, sounddevice, and PortAudio") from exc
            def device(value):
                return int(value) if value and value.isdigit() else value
            playback = np.concatenate([np.asarray(master, dtype=np.float32),
                                       np.zeros(round(args.tail_seconds*source_rate), dtype=np.float32)])
            try:
                captured_array = sd.playrec(playback, samplerate=source_rate, channels=1, dtype="float32",
                                            device=(device(args.input_device), device(args.output_device)), blocking=True)
            except Exception as exc:
                raise RuntimeError(f"playback/capture failed ({type(exc).__name__}); check devices and permissions") from exc
            captured = array("f", captured_array[:, 0])
        slices, alignment = align_and_slice(manifest, master, captured, source_rate,
                                            args.max_lag_seconds, args.min_correlation, args.max_drift_ms)
        # Check all clips before writing anything; incomplete clips never disappear silently.
        expected = {item["id"] for item in manifest["clips"]}
        if {clip_id for clip_id, _ in slices} != expected:
            raise ValueError("not all expected clips are present")
        target.mkdir(parents=True)
        raw_path = target / f"{condition}_full_raw.wav"
        write_wav(raw_path, captured, source_rate)
        capture_entries = []
        for clip_id, samples in slices:
            output = target / f"{clip_id}.wav"
            write_wav(output, samples, source_rate)
            capture_entries.append({"id": clip_id, "path": str(output.resolve())})
        write_json(target / "capture_manifest.json",
                   {"condition": condition, "sample_rate": source_rate,
                    "source_manifest": str(args.manifest.resolve()), "alignment": alignment,
                    "clips": capture_entries})
        print(f"Saved {len(slices)} complete clips and raw capture to {target}")
        print(f"Alignment: {alignment}")
        print("Polarity is reported, not changed. A clean digital peak does not prove no analog clipping.")
        return 0
    except (OSError, ValueError, ImportError, RuntimeError, KeyboardInterrupt) as exc:
        print(f"Capture/alignment failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

