#!/Users/assabasova/radioconda/bin/python
"""Generate hardware-calibrated GNU Radio WAVs for user-specified link parameters."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("XDG_CONFIG_HOME", "/tmp")
os.environ.setdefault("HOME", "/tmp")

import run_gnuradio_6links as gr6

REPO_ROOT = Path(__file__).resolve().parents[2]
HW_OUT_ROOT = REPO_ROOT / "recordings/comparison_30s/hardware_calibrated"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate hardware-calibrated GNU Radio WAVs for one link.")
    parser.add_argument("--link", required=True, choices=[
        "link1_am_normal",
        "link2_am_overmod",
        "link4_fm_vco_zcd",
        "link5_fsk_bfsk",
        "link6_psk_bpsk_cliff",
    ])
    parser.add_argument("--m-depth", type=float, default=0.47)
    parser.add_argument("--vdc", type=float, default=1.0)
    parser.add_argument("--fc-vco", type=float, default=25000.0)
    parser.add_argument("--fm-dev", type=float, default=5000.0)
    parser.add_argument("--phase-deg", type=float, default=45.0)
    parser.add_argument("--noise-amp", type=float, default=0.05)
    args = parser.parse_args()

    # Redirect run_gnuradio_6links output folder cleanly to hardware_calibrated/
    gr6.OUT_ROOT = HW_OUT_ROOT

    if args.link == "link1_am_normal":
        res = gr6.run_am_family("link1_am_normal", m_depth=args.m_depth, vdc=args.vdc, noise_amp=args.noise_amp)
    elif args.link == "link2_am_overmod":
        res = gr6.run_am_family("link2_am_overmod", m_depth=args.m_depth, vdc=args.vdc, noise_amp=args.noise_amp)
    elif args.link == "link4_fm_vco_zcd":
        res = gr6.run_fm_zcd(fc_vco=args.fc_vco, fm_dev=args.fm_dev, noise_amp=args.noise_amp)
    elif args.link == "link5_fsk_bfsk":
        res = gr6.run_fsk_speech(f0_hz=48000.0, f1_hz=96000.0, noise_amp=args.noise_amp)
    else:
        res = gr6.run_bpsk_speech(fc_hz=96000.0, phase_deg=args.phase_deg, noise_amp=args.noise_amp)

    tel_path = HW_OUT_ROOT / f"{args.link}_telemetry.json"
    tel_path.parent.mkdir(parents=True, exist_ok=True)
    tel_path.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
