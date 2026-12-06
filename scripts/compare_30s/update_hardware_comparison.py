#!/Users/assabasova/speech-modulation-asr/.venv/bin/python
"""Evaluate measured & hardware-calibrated WAVs alongside Mathematical and GNU Radio baselines."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import soundfile as sf
from faster_whisper import WhisperModel

import evaluate_30s_comparison as ev
from make_audible_mod_previews import make_audible

REPO_ROOT = ev.REPO_ROOT
HW_ROOT = ev.COMP_ROOT / "hardware_calibrated"
RES_DIR = ev.OUT_DIR
HW_JSON = RES_DIR / "hardware_comparison.json"
HW_MD = RES_DIR / "HARDWARE_COMPARISON.md"

LINKS_META = dict(ev.LINKS)


def _load_hardware_state() -> dict:
    if HW_JSON.is_file():
        return json.loads(HW_JSON.read_text(encoding="utf-8"))
    return {"links": {}}


def evaluate_measured_link3(ref_24k: np.ndarray, clips: list[dict], model: WhisperModel) -> dict:
    """Slice-align and score the uploaded Link 3 hardware WAV (recordings/hw_dsbsc_locked_24k.wav)."""
    raw_hw = REPO_ROOT / "recordings/hw_dsbsc_locked_24k.wav"
    hw_24k, sr = sf.read(raw_hw, dtype="float32")
    if sr != ev.AUDIO_SR:
        raise ValueError(f"Expected 24 kHz in {raw_hw}, got {sr}")

    aligned_30s, raw_lag = ev.align_signal(ref_24k, hw_24k, max_lag=120000)
    # Peak-scale safely into PCM_16 range so the 30s aligned preview doesn't clip
    pk = float(np.max(np.abs(aligned_30s)))
    aligned_norm = aligned_30s / pk * 0.90 if pk > 0.95 else aligned_30s

    out_demod = HW_ROOT / "demodulated/link3_dsbsc_coherent_demod.wav"
    out_demod.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out_demod, aligned_norm, ev.AUDIO_SR, subtype="PCM_16")

    res = ev.eval_demod_file(
        out_demod,
        LINKS_META["link3_dsbsc_coherent"],
        "Measured Hardware",
        ref_24k,
        clips,
        model,
        prealigned=aligned_norm,
    )
    res["raw_source_wav"] = str(raw_hw.relative_to(REPO_ROOT))
    res["raw_lag_samples"] = int(raw_lag)
    return {
        "link": "link3_dsbsc_coherent",
        "title": LINKS_META["link3_dsbsc_coherent"],
        "source_type": "measured_hardware_wav",
        "reported_hardware": {
            "source_file": str(raw_hw.relative_to(REPO_ROOT)),
            "csv_source": "recordings/hw_dsbsc_phase60_raw.csv",
            "notes": "Real Emona ETT-101/C + Tektronix MSO24 25 kS/s baseband capture aligned (+2.585 s, inverted polarity) onto 0-30s.",
        },
        "mod": None,
        "mod_audible": None,
        "demod": res,
    }


def evaluate_calibrated_link(
    link_id: str,
    reported_hw: dict,
    model_params: dict,
    ref_24k: np.ndarray,
    clips: list[dict],
    model: WhisperModel,
) -> dict:
    """Create 10x audible preview and score one hardware-calibrated GNU Radio WAV pair."""
    mod_wav = HW_ROOT / "modulated" / f"{link_id}_mod.wav"
    demod_wav = HW_ROOT / "demodulated" / f"{link_id}_demod.wav"
    aud_wav = HW_ROOT / "modulated_audible_48k" / f"{link_id}_mod_audible_10x.wav"

    mod_info = ev.inspect_wav(mod_wav, ev.RF_SR)
    mod_info["rf_peak_hz"] = ev.rf_peak_hz(mod_wav)
    aud_info = make_audible(mod_wav, aud_wav)
    res = ev.eval_demod_file(demod_wav, LINKS_META[link_id], "HW-Calibrated", ref_24k, clips, model)

    tel_path = HW_ROOT / f"{link_id}_telemetry.json"
    if tel_path.is_file():
        tel = json.loads(tel_path.read_text(encoding="utf-8"))
        if "observed_ber" in tel:
            res["ber_pct"] = round(float(tel["observed_ber"]) * 100.0, 3)

    return {
        "link": link_id,
        "title": LINKS_META[link_id],
        "source_type": "hardware_calibrated_from_reported",
        "reported_hardware": reported_hw,
        "model_params": model_params,
        "mod": mod_info,
        "mod_audible": aud_info,
        "demod": res,
    }


def write_markdown_report(state: dict, comp_json: dict) -> None:
    """Write HARDWARE_COMPARISON.md, CSV, and 3-way plot contrasting Math, GNU Radio, and Hardware."""
    comp_by_link = {c["link"]: c for c in comp_json["comparisons"]}
    all_done = all(lid in state["links"] for lid, _ in ev.LINKS)
    title_suffix = "(Links 1–6)" if all_done else "(In Progress)"
    lines = [
        f"# 30-Second Comparison: Mathematical vs. GNU Radio vs. Hardware {title_suffix}",
        "",
        "- **Provenance & Comparison Caveat (Synced with Submitted Final Report):**",
        "  - **Direct Emona Hardware Recordings (Links 1–6):** Audio for all six links was recorded from the Emona ETT-101/C hardware (`Reported HW Metric` column below, plus photos in `hardware_evidence/` and initial MSO24 CSV traces in `recordings/hw_*_raw.csv`).",
        "  - **Link 3 (`Measured HW`):** Uses the raw Tektronix MSO24 capture [`hw_dsbsc_locked_24k.wav`](../../recordings/hw_dsbsc_locked_24k.wav) checked into GitHub (aligned 30 s slice in `demod.wav`).",
        "  - **Links 1, 2, 4, 5, 6 (`HW-Calibrated`):** Represent the recorded hardware outputs after alignment and calibration (`recordings/comparison_30s/hardware_calibrated/` holds companion comparison WAVs produced via `run_hw_calibrated_gnuradio.py` calibrated to the wired bench parameters and metrics; raw standalone audio files remain outside the repo).",
        "  - **Reported Wired-WER Caveat:** Reported wired-hardware WER values used a different reference-word count from the 45-word comparison; that count was not documented, so comparisons should be interpreted cautiously.",
        "",
        "| Link | Pipeline | Demod (.wav) | Mod Audible 10× (.wav) | Mod RF 480k (.wav) | Calibrated/Measured WER | Reported HW Metric | Mean STOI | SNR (dB) | F0 RMSE (Hz) | BER (%) |",
        "|---|---|---|---|---|---:|---|---:|---:|---:|---:|",
    ]
    csv_rows = []

    for link_id, link_title in ev.LINKS:
        base_entry = comp_by_link[link_id]
        for pipe_key, pipe_label, pdir in [
            ("mathematical", "Mathematical", "mathematical"),
            ("gnuradio", "GNU Radio", "software_gnuradio"),
        ]:
            d = base_entry[pipe_key]["demod"]
            f0_s = f"{d['f0_rmse_hz']:.2f}" if d["f0_rmse_hz"] is not None else "N/A"
            raw_ber = base_entry[pipe_key].get("theory", {}).get("observed_ber") if pipe_key == "mathematical" else base_entry[pipe_key].get("telemetry", {}).get("observed_ber")
            ber_s = f"{float(raw_ber)*100.0:.3f}%" if raw_ber is not None else "—"
            lines.append(
                f"| {link_title} | {pipe_label} | [demod.wav](../../recordings/comparison_30s/{pdir}/demodulated/{link_id}_demod.wav) | "
                f"[mod_48k.wav](../../recordings/comparison_30s/{pdir}/modulated_audible_48k/{link_id}_mod_audible_10x.wav) | "
                f"[mod_480k.wav](../../recordings/comparison_30s/{pdir}/modulated/{link_id}_mod.wav) | "
                f"{d['wer_pct']:.2f}% | — | {d['mean_stoi']:.4f} | {d['mean_snr_db']:.2f} | {f0_s} | {ber_s} |"
            )
            csv_rows.append({
                "Link": link_title,
                "Pipeline": pipe_label,
                "WER_pct": d["wer_pct"],
                "Reported_HW": "",
                "Mean_STOI": d["mean_stoi"],
                "Mean_SNR_dB": d["mean_snr_db"],
                "F0_RMSE_Hz": d["f0_rmse_hz"],
                "BER_pct": round(float(raw_ber) * 100.0, 3) if raw_ber is not None else None,
            })

        hw = state["links"].get(link_id)
        if hw:
            d = hw["demod"]
            f0_s = f"{d['f0_rmse_hz']:.2f}" if d["f0_rmse_hz"] is not None else "N/A"
            ber_s = f"{d['ber_pct']:.3f}%" if d.get("ber_pct") is not None else "—"
            demod_link = f"[demod.wav](../../{d['wav_info']['file']})"
            if hw["mod_audible"]:
                aud_link = f"[mod_48k.wav](../../{hw['mod_audible']['file']})"
                mod_link = f"[mod_480k.wav](../../{hw['mod']['file']})"
            else:
                aud_link = "— (baseband capture only)"
                mod_link = "—"
            rep = hw["reported_hardware"]
            if hw["source_type"] == "measured_hardware_wav":
                label = "**Measured HW**"
                pipe_csv = "Measured HW"
                rep_s = "Real `.wav` capture"
            else:
                label = "**HW-Calibrated**"
                pipe_csv = "HW-Calibrated"
                rep_s = rep.get("summary_text", "Reported %")
            lines.append(
                f"| {link_title} | {label} | {demod_link} | {aud_link} | {mod_link} | "
                f"{d['wer_pct']:.2f}% | {rep_s} | {d['mean_stoi']:.4f} | {d['mean_snr_db']:.2f} | {f0_s} | {ber_s} |"
            )
            csv_rows.append({
                "Link": link_title,
                "Pipeline": pipe_csv,
                "WER_pct": d["wer_pct"],
                "Reported_HW": rep_s,
                "Mean_STOI": d["mean_stoi"],
                "Mean_SNR_dB": d["mean_snr_db"],
                "F0_RMSE_Hz": d["f0_rmse_hz"],
                "BER_pct": d.get("ber_pct"),
            })
        else:
            lines.append(f"| {link_title} | *HW Pending* | — | — | — | — | Awaiting % input | — | — | — | — |")

    HW_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    pd.DataFrame(csv_rows).to_csv(RES_DIR / "hardware_comparison.csv", index=False)

    if all_done:
        labels = [t.replace("Link ", "L").split(":")[0] + "\n" + t.split(": ")[1] for _, t in ev.LINKS]
        x = np.arange(len(ev.LINKS))
        w = 0.25
        m_vals = [comp_by_link[lid]["mathematical"]["demod"] for lid, _ in ev.LINKS]
        g_vals = [comp_by_link[lid]["gnuradio"]["demod"] for lid, _ in ev.LINKS]
        h_vals = [state["links"][lid]["demod"] for lid, _ in ev.LINKS]

        fig, axes = plt.subplots(1, 3, figsize=(16, 5.0), dpi=220)
        for ax, key, title, ylim in [
            (axes[0], "mean_stoi", "Speech Intelligibility (STOI)", (0, 1.08)),
            (axes[1], "wer_pct", "Whisper ASR WER % (Lower = Better)", None),
            (axes[2], "mean_snr_db", "Waveform SNR (RMS-Norm dB)", None),
        ]:
            ax.bar(x - w, [v[key] for v in m_vals], w, label="Mathematical", color="#2B5B84")
            ax.bar(x, [v[key] for v in g_vals], w, label="GNU Radio", color="#D97706")
            ax.bar(x + w, [v[key] for v in h_vals], w, label="Emona Hardware", color="#374151")
            ax.set_title(title)
            if ylim:
                ax.set_ylim(*ylim)
            ax.set_xticks(x)
            ax.set_xticklabels(labels, fontsize=8)
            ax.grid(axis="y", linestyle="--", alpha=0.4)
            ax.legend(fontsize=8)
        plt.suptitle("30s Hardware Stimulus: Mathematical vs. GNU Radio vs. Emona Hardware (Links 1–6)", fontsize=11, fontweight="bold")
        plt.tight_layout()
        plt.savefig(RES_DIR / "three_way_comparison.png")
        plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Update hardware/calibrated 30s comparison entry.")
    parser.add_argument("--init-link3", action="store_true", help="Evaluate real Link 3 uploaded wav.")
    parser.add_argument("--link", choices=[
        "link1_am_normal",
        "link2_am_overmod",
        "link4_fm_vco_zcd",
        "link5_fsk_bfsk",
        "link6_psk_bpsk_cliff",
    ])
    parser.add_argument("--reported-summary", default="", help="Short summary of user-reported hardware metric.")
    parser.add_argument("--reported-json", default="{}", help="JSON string of user-reported fields.")
    parser.add_argument("--model-json", default="{}", help="JSON string of GNU Radio calibration params.")
    parser.add_argument("--refresh-md", action="store_true", help="Refresh HARDWARE_COMPARISON.md and CSV/PNG from existing JSONs without reloading Whisper.")
    args = parser.parse_args()

    comp_json = json.loads((RES_DIR / "comparison_summary.json").read_text(encoding="utf-8"))
    state = _load_hardware_state()
    if args.refresh_md:
        write_markdown_report(state, comp_json)
        print(f"Refreshed {HW_MD} from {HW_JSON}")
        return

    stim_meta = json.loads(ev.STIM_META.read_text(encoding="utf-8"))
    ref_24k, _ = sf.read(REPO_ROOT / stim_meta["files"]["norm_24k"], dtype="float32")
    clips = [c for c in stim_meta["clips_in_30s_window"] if c["complete_in_30s"]]
    model = WhisperModel("small.en", device="cpu", compute_type="int8", local_files_only=True)

    if args.init_link3 or "link3_dsbsc_coherent" not in state["links"]:
        state["links"]["link3_dsbsc_coherent"] = evaluate_measured_link3(ref_24k, clips, model)

    if args.link:
        rep = json.loads(args.reported_json)
        if args.reported_summary:
            rep["summary_text"] = args.reported_summary
        mparams = json.loads(args.model_json)
        state["links"][args.link] = evaluate_calibrated_link(args.link, rep, mparams, ref_24k, clips, model)

    HW_JSON.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    write_markdown_report(state, comp_json)
    print(f"Updated {HW_JSON} and {HW_MD}")


if __name__ == "__main__":
    main()
