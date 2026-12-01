"""Shared local audio and manifest helpers for the Week 1 tools.

Importing this module performs no recording, playback, network access, or file
writes. Audio is stored as mono, signed 16-bit PCM WAV without peak
normalization; source FLAC or sample-rate conversion requires optional libs.
"""
from __future__ import annotations

from array import array
import json
import math
from pathlib import Path
import re
import sys
import wave

SAFE_ID = re.compile(r"^[A-Za-z0-9_-]+$")


def check_id(value: str) -> str:
    if not SAFE_ID.fullmatch(value or ""):
        raise ValueError(f"unsafe clip ID {value!r}; use letters, numbers, underscore or hyphen")
    return value


def read_json(path: Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(value, f, indent=2, ensure_ascii=False)
        f.write("\n")


def resolve_source(path_text: str, manifest_file: Path) -> Path:
    path = Path(path_text).expanduser()
    candidates = [path] if path.is_absolute() else [manifest_file.parent / path, Path.cwd() / path]
    for item in candidates:
        if item.is_file():
            return item.resolve()
    raise ValueError(f"source file not found for {path_text!r} (relative to manifest or working directory)")


def inspect(samples, *, reject_clipping=True) -> tuple[float, int]:
    if len(samples) == 0:
        raise ValueError("audio has no samples")
    peak = 0.0
    clipped = 0
    for x in samples:
        value = float(x)
        if not math.isfinite(value):
            raise ValueError("audio contains a non-finite sample")
        peak = max(peak, abs(value))
        if abs(value) >= 0.999:
            clipped += 1
    if reject_clipping and clipped:
        raise ValueError(f"audio has {clipped} sample(s) at or near digital full scale; re-record at a lower input level")
    return peak, clipped


def read_audio(path: Path) -> tuple[array, int]:
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path), "rb") as w:
                if w.getnchannels() != 1 or w.getsampwidth() != 2 or w.getcomptype() != "NONE":
                    raise ValueError(f"{path}: WAV must be mono, uncompressed, 16-bit PCM")
                sr = w.getframerate()
                frame_count = w.getnframes()
                raw = w.readframes(frame_count)
                if len(raw) != frame_count * 2:
                    raise ValueError(f"{path}: WAV data is truncated")
        except (wave.Error, EOFError) as exc:
            raise ValueError(f"invalid WAV {path}: {exc}") from exc
        s = array("h")
        s.frombytes(raw)
        if sys.byteorder != "little":
            s.byteswap()
        return array("f", (v / 32768.0 for v in s)), sr
    if path.suffix.lower() == ".flac":
        try:
            import soundfile as sf
        except ImportError as exc:
            raise ValueError("reading FLAC requires the optional soundfile package") from exc
        samples, sr = sf.read(str(path), dtype="float32", always_2d=True)
        if samples.shape[1] != 1:
            raise ValueError(f"{path}: audio must be mono")
        return array("f", samples[:, 0]), int(sr)
    raise ValueError(f"{path}: supported input formats are WAV and FLAC")


def write_wav(path: Path, samples, sr: int, *, overwrite=False) -> None:
    if path.exists() and not overwrite:
        raise FileExistsError(f"refusing to overwrite {path}")
    if sr <= 0:
        raise ValueError("sample rate must be positive")
    inspect(samples)
    pcm = array("h", (int(round(float(x) * 32767.0)) for x in samples))
    if sys.byteorder != "little":
        pcm.byteswap()
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def resample(samples, source_rate: int, target_rate: int) -> array:
    if source_rate == target_rate:
        return array("f", samples)
    if source_rate <= 0 or target_rate <= 0:
        raise ValueError("sample rates must be positive")
    try:
        import numpy as np
        from scipy.signal import resample_poly
    except ImportError as exc:
        raise ValueError("sample-rate conversion requires numpy and scipy; no low-quality fallback is used") from exc
    common = math.gcd(source_rate, target_rate)
    y = resample_poly(np.asarray(samples, dtype=np.float32), target_rate // common, source_rate // common)
    result = array("f", y)
    inspect(result)  # filter overshoot can clip, even when the source did not
    return result


def make_sync(sr: int) -> array:
    """A short deterministic coded chirp, not a periodic 1 kHz sine wave."""
    if sr < 8000:
        raise ValueError("sample rate must be at least 8000 Hz for the sync cue")
    duration = 0.39
    count = round(duration * sr)
    code = (1, 1, 1, 1, 1, -1, -1, 1, 1, -1, 1, -1, 1)
    freq_start, freq_end = 300.0, 1500.0
    result = array("f")
    for i in range(count):
        t = i / sr
        phase = 2 * math.pi * (freq_start * t + (freq_end - freq_start) * t * t / (2 * duration))
        fade = min(1.0, i / max(1, 0.015 * sr), (count - i - 1) / max(1, 0.015 * sr))
        chip = min(len(code) - 1, i * len(code) // count)
        result.append(0.45 * max(0.0, fade) * code[chip] * math.sin(phase))
    return result


def _decimate_average(samples, factor: int) -> list[float]:
    return [sum(samples[i:i + factor]) / factor for i in range(0, len(samples) - factor + 1, factor)]


def _correlation(samples, template) -> float:
    """Normalized mean-removed correlation, signed to expose polarity."""
    n = len(template)
    sx = sum(samples)
    st = sum(template)
    xx = sum(v * v for v in samples) - sx * sx / n
    tt = sum(v * v for v in template) - st * st / n
    if xx <= 1e-18 or tt <= 1e-18:
        return 0.0
    return (sum(a * b for a, b in zip(samples, template)) - sx * st / n) / math.sqrt(xx * tt)


def find_marker(capture, marker, expected: int, max_lag: int, sr: int, threshold: float) -> tuple[int, float]:
    """Find a marker at a nonnegative lag with coarse-to-fine correlation.

    Correlation is signed; taking its absolute value accepts an inverted path
    without changing the captured waveform. Low confidence or partial markers
    are errors, never guessed timestamps.
    """
    if expected < 0 or max_lag < 0 or not 0 < threshold <= 1:
        raise ValueError("invalid alignment settings")
    end = min(len(capture), expected + max_lag + len(marker))
    window = capture[expected:end]
    if len(window) < len(marker):
        raise ValueError("capture ends before the complete sync marker")
    factor = max(1, sr // 4000)
    short_ref = _decimate_average(marker, factor)
    short_win = _decimate_average(window, factor)
    n = len(short_ref)
    t_mean = sum(short_ref) / n
    t_zero = [v - t_mean for v in short_ref]
    tt = sum(v * v for v in t_zero)
    if tt <= 1e-18:
        raise ValueError("invalid silent sync template")
    # Prefix sums keep the normalization O(1) for each candidate.
    prefix = [0.0]
    squares = [0.0]
    for x in short_win:
        prefix.append(prefix[-1] + x)
        squares.append(squares[-1] + x*x)
    best_i, best_abs = 0, -1.0
    for i in range(len(short_win) - n + 1):
        sx = prefix[i+n]-prefix[i]
        xx = squares[i+n]-squares[i] - sx*sx/n
        if xx <= 1e-18:
            continue
        dot = sum(short_win[i+j] * t_zero[j] for j in range(n))
        magnitude = abs(dot / math.sqrt(tt * xx))
        if magnitude > best_abs:
            best_i, best_abs = i, magnitude
    coarse = best_i * factor
    lower = max(0, coarse-factor*2)
    upper = min(max_lag, len(window)-len(marker), coarse+factor*2)
    best_lag, best_corr = -1, 0.0
    for lag in range(lower, upper+1):
        value = _correlation(window[lag:lag+len(marker)], marker)
        if abs(value) > abs(best_corr):
            best_lag, best_corr = lag, value
    if best_lag < 0 or abs(best_corr) < threshold:
        raise ValueError(f"sync not found reliably (best |correlation|={abs(best_corr):.3f}, threshold={threshold:.3f})")
    return best_lag, best_corr

