#!/Users/assabasova/speech-modulation-asr/.venv/bin/python
"""Create 48 kHz audible 10x-slowed previews of the 480 kHz modulated RF WAVs (5.60s-7.60s Clip 1 slice) and update REPORT.md with clickable .wav links."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import soundfile as sf

REPO_ROOT = Path(__file__).resolve().parents[2]
COMP_ROOT = REPO_ROOT / "recordings/comparison_30s"
OUT_DIR = COMP_ROOT
RES_DIR = REPO_ROOT / "results/comparison_30s"

RF_SR = 480000
AUDIBLE_SR = 48000
SLICE_START_S = 5.60
SLICE_END_S = 7.60  # 2.0s RF -> 20.0s audible @ 48 kHz

LINKS = [
    ("link1_am_normal", "Link 1: Normal AM"),
    ("link2_am_overmod", "Link 2: Overmod AM"),
    ("link3_dsbsc_coherent", "Link 3: DSB-SC"),
    ("link4_fm_vco_zcd", "Link 4: FM (VCO+ZCD)"),
    ("link5_fsk_bfsk", "Link 5: Binary FSK"),
    ("link6_psk_bpsk_cliff", "Link 6: BPSK Cliff"),
]


def make_audible(mod_wav: Path, out_wav: Path) -> dict:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    s = int(SLICE_START_S * RF_SR)
    e = int(SLICE_END_S * RF_SR)
    with sf.SoundFile(mod_wav) as f:
        f.seek(s)
        y = f.read(e - s, dtype="float32")
    sf.write(out_wav, y, AUDIBLE_SR, subtype="PCM_16")
    return {
        "file": str(out_wav.relative_to(REPO_ROOT)),
        "sr": AUDIBLE_SR,
        "duration_s": round(len(y) / AUDIBLE_SR, 2),
        "rms": round(float(np.sqrt(np.mean(y ** 2))), 4),
    }


def main() -> None:
    for pipe_dir in ("mathematical", "software_gnuradio"):
        for link_id, _ in LINKS:
            src = COMP_ROOT / pipe_dir / "modulated" / f"{link_id}_mod.wav"
            dst = COMP_ROOT / pipe_dir / "modulated_audible_48k" / f"{link_id}_mod_audible_10x.wav"
            info = make_audible(src, dst)
            assert info["rms"] > 1e-4, f"Silent audible preview: {dst}"

    # Update REPORT.md with clickable relative .wav links on every row
    df = pd.read_csv(RES_DIR / "comparison_summary.csv")
    stim_meta = json.loads((COMP_ROOT / "stimulus/stimulus_metadata.json").read_text(encoding="utf-8"))
    comp_json = json.loads((RES_DIR / "comparison_summary.json").read_text(encoding="utf-8"))
    clean_base, ulaw_base = comp_json["baselines"][0], comp_json["baselines"][1]

    link_to_id = {title: lid for lid, title in LINKS}
    lines = [
        "# 30-Second Stimulus Comparison: Mathematical vs. GNU Radio Software (Links 1–6)",
        "",
        f"- **Stimulus (24 kHz):** [`master_0_30s_24k_norm.wav`](../../{stim_meta['files']['norm_24k']}) (`0:00–0:30` from `data/master/master_corpus.wav`)",
        f"- **Digital u-law Baseline (24 kHz):** [`master_0_30s_6k_ulaw_ref.wav`](../../{stim_meta['files']['digital_ulaw_ref_24k']}) (`WER = {ulaw_base['wer_pct']}%`, `STOI = {ulaw_base['mean_stoi']}`)",
        f"- **Clean 24 kHz Baseline (4 utterances):** `WER = {clean_base['wer_pct']}%`, `CER = {clean_base['cer_pct']}%`",
        "- **Audio Files:** Every link row links directly to **Demodulated (24 kHz speech)**, **Modulated RF (480 kHz)**, and **Modulated Audible 10× Slow (48 kHz)** `.wav` files.",
        "",
        "## Side-by-Side Metrics & Audio Files",
        "",
        "| Link | Pipeline | Demod (.wav) | Mod Audible 10× (.wav) | Mod RF 480k (.wav) | WER (%) | Mean STOI | SNR (dB) | F0 RMSE (Hz) | BER (%) |",
        "|---|---|---|---|---|---:|---:|---:|---:|---:|",
    ]

    for _, r in df.iterrows():
        lid = link_to_id[r["Link"]]
        pdir = "mathematical" if r["Pipeline"] == "Mathematical" else "software_gnuradio"
        demod_rel = f"../../recordings/comparison_30s/{pdir}/demodulated/{lid}_demod.wav"
        aud_rel = f"../../recordings/comparison_30s/{pdir}/modulated_audible_48k/{lid}_mod_audible_10x.wav"
        mod_rel = f"../../recordings/comparison_30s/{pdir}/modulated/{lid}_mod.wav"
        f0_s = f"{r['F0_RMSE_Hz']:.2f}" if pd.notna(r["F0_RMSE_Hz"]) else "N/A"
        ber_s = f"{r['BER_pct']:.3f}%" if pd.notna(r["BER_pct"]) else "—"
        lines.append(
            f"| {r['Link']} | {r['Pipeline']} | [demod.wav]({demod_rel}) | [mod_48k.wav]({aud_rel}) | [mod_480k.wav]({mod_rel}) | "
            f"{r['WER_pct']:.2f}% | {r['Mean_STOI']:.4f} | {r['Mean_SNR_dB']:.2f} | {f0_s} | {ber_s} |"
        )

    (RES_DIR / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Generated 12 audible 48kHz modulated previews and updated results/comparison_30s/REPORT.md")


if __name__ == "__main__":
    main()
