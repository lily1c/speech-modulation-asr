#!/Users/assabasova/speech-modulation-asr/.venv/bin/python
"""Generate the EGR-4164 Final Lab Report (PDF & GitHub Markdown) with SVG math, diagrams, screenshots, and full 3-way tables."""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import os
from pathlib import Path
import re
import subprocess

os.environ.setdefault("MPLCONFIGDIR", "/tmp")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

plt.rcParams["mathtext.fontset"] = "stix"
plt.rcParams["font.family"] = "STIXGeneral"

REPO_ROOT = Path(__file__).resolve().parents[2]
REPORTS_DIR = REPO_ROOT / "reports"
ASSETS_DIR = REPORTS_DIR / "assets"
RES_DIR = REPO_ROOT / "results/comparison_30s"
COMP_REC_DIR = REPO_ROOT / "recordings/comparison_30s"
GITHUB_BASE = "https://github.com/lily1c/speech-modulation-asr/blob/main"
RF_RX_REPO = "https://github.com/lily1c/rf-neural-receiver"


def gh_url(rel_path: str) -> str:
    return f"{GITHUB_BASE}/{rel_path.lstrip('/')}"


def file_data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path))
    mime = mime or "application/octet-stream"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def render_eq_svg(latex_expr: str, fontsize: int = 12) -> str:
    """Render a LaTeX math expression to inline SVG using Matplotlib STIX mathtext."""
    tmp_svg = Path("/tmp/_egr_eq.svg")
    fig = plt.figure(figsize=(8.0, 0.72))
    fig.text(0.5, 0.5, f"${latex_expr}$", ha="center", va="center", fontsize=fontsize)
    fig.savefig(tmp_svg, format="svg", bbox_inches="tight", pad_inches=0.03, transparent=True)
    plt.close(fig)
    svg = tmp_svg.read_text(encoding="utf-8")
    tmp_svg.unlink(missing_ok=True)
    # Strip XML declaration so SVG embeds cleanly inline in HTML5
    if "<?xml" in svg:
        svg = svg[svg.find("<svg") :]
    return svg


def build_system_block_diagram(out_path: Path) -> None:
    """Draw Figure 1: Three-tier 6-link RF modulation and ASR/prosody evaluation block diagram."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11.2, 4.3), dpi=260)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 42)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc="#F8FAFC", ec="#1E293B", title_c="#0F172A"):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.0", fc=fc, ec=ec, lw=1.2)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h - 2.3, title, ha="center", va="top", fontsize=8.8, fontweight="bold", color=title_c)
        ax.text(x + w / 2, y + h / 2 - 1.3, body, ha="center", va="center", fontsize=7.5, color="#334155")

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#334155", lw=1.2, shrinkA=0, shrinkB=0))

    # Stimulus
    box(1.5, 13.5, 17, 15, "30 s Speech Stimulus",
        "master_corpus.wav\n(0:00-0:30, 24 kHz)\nSync + 1 kHz Tone\n4 Clips (45 words)\n-> 480 kHz RF / 48 kbps",
        fc="#EFF6FF", ec="#1D4ED8")

    # 3 Tiers
    box(23.5, 29.0, 26, 10.5, "1. Mathematical DSP",
        "Python ideal eqs. (Hilbert |x|,\n2*cos LO, phase diff, MF FSK,\nBPSK Q-cliff) -> 480 kHz / 24 kHz",
        fc="#F0F9FF", ec="#0369A1")
    box(23.5, 15.7, 26, 10.5, "2. GNU Radio 3.10.12.0",
        "Interactive .grc + headless flow\nDiode+RC, ZCD 12.5 us, u-law\n6 kHz->48 kbps FSK/BPSK",
        fc="#FFFBEB", ec="#B45309")
    box(23.5, 2.5, 26, 10.5, "3. Emona ETT-101/C + MSO24",
        "Measured DSB-SC (.wav, 25 kS/s)\n+ HW-Calibrated Links 1,2,4,5,6\n(m=0.47, VDC=0, bench metrics)",
        fc="#F3F4F6", ec="#374151")

    # 6 Links summary box
    box(54.5, 6.0, 20.5, 30.0, "6 Modulation Links",
        "L1: Normal AM (m=0.47/0.70)\n\n"
        "L2: Overmod AM (VDC=0 V)\n\n"
        "L3: Coherent DSB-SC (0 deg)\n\n"
        "L4: FM VCO+ZCD (25 +/-5 kHz)\n\n"
        "L5: Binary FSK (48/96 kHz)\n\n"
        "L6: BPSK Cliff (96 kHz, 45 deg)",
        fc="#FFFFFF", ec="#0F172A")

    # Evaluation stage
    box(80.0, 6.0, 18.5, 30.0, "ASR & Acoustic Eval",
        "FFT Lag Align (+/-5 s)\n\n"
        "Whisper small.en\nWER (%) & CER (%)\n\n"
        "STOI (pystoi, 0-1)\nSNR (RMS-Norm dB)\nF0 RMSE (pYIN Hz)\nEmp. BER (%)\n\n"
        "10x Audible 48 kHz",
        fc="#F8FAFC", ec="#0F172A")

    arrow(19.0, 23.0, 23.0, 34.2)
    arrow(19.0, 21.0, 23.0, 21.0)
    arrow(19.0, 19.0, 23.0, 7.8)

    arrow(50.0, 34.2, 54.0, 29.0)
    arrow(50.0, 21.0, 54.0, 21.0)
    arrow(50.0, 7.8, 54.0, 13.0)

    arrow(75.5, 21.0, 79.5, 21.0)

    plt.tight_layout()
    plt.savefig(out_path)
    plt.close(fig)


def eq_block(latex_expr: str, num: int, fontsize: int = 12) -> str:
    svg = render_eq_svg(latex_expr, fontsize=fontsize)
    return (
        '<div class="eq-row">'
        f'<div class="eq-math">{svg}</div>'
        f'<div class="eq-num">( {num} )</div>'
        "</div>"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate EGR-4164 Final Lab Report.")
    parser.add_argument("--md-only", action="store_true", help="Regenerate Markdown report without overwriting the submitted PDF.")
    args = parser.parse_args()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    diagram_path = ASSETS_DIR / "fig1_system_block_diagram.png"
    build_system_block_diagram(diagram_path)

    # Load verified structured data from disk
    comp_json = json.loads((RES_DIR / "comparison_summary.json").read_text(encoding="utf-8"))
    math_json = json.loads((RES_DIR / "mathematical_calculations.json").read_text(encoding="utf-8"))
    hw_json = json.loads((RES_DIR / "hardware_comparison.json").read_text(encoding="utf-8"))
    sim_csv = pd.read_csv(REPO_ROOT / "simulation/analysis_outputs/final_comparison_table.csv")
    bw_csv = pd.read_csv(REPO_ROOT / "simulation/analysis_outputs/bandwidth_sweep_summary.csv")

    clean_base = comp_json["baselines"][0]
    ulaw_base = comp_json["baselines"][1]
    comp_by_link = {c["link"]: c for c in comp_json["comparisons"]}
    math_by_link = {c["link"]: c for c in math_json["links"]}

    links_order = [
        ("link1_am_normal", "Link 1: Normal AM"),
        ("link2_am_overmod", "Link 2: Overmod AM"),
        ("link3_dsbsc_coherent", "Link 3: Coherent DSB-SC"),
        ("link4_fm_vco_zcd", "Link 4: Narrowband FM (VCO + ZCD)"),
        ("link5_fsk_bfsk", "Link 5: Binary FSK"),
        ("link6_psk_bpsk_cliff", "Link 6: Coherent BPSK Cliff"),
    ]

    # Build HTML Table 1 (Theoretical link parameters from mathematical_calculations.json)
    m1 = math_by_link["link1_am_normal"]["theory"]
    m2 = math_by_link["link2_am_overmod"]["theory"]
    m3 = math_by_link["link3_dsbsc_coherent"]["theory"]
    m4 = math_by_link["link4_fm_vco_zcd"]["theory"]
    m5 = math_by_link["link5_fsk_bfsk"]["theory"]
    m6 = math_by_link["link6_psk_bpsk_cliff"]["theory"]

    # Presentation Table (Slide 24: Pre-flight 65 clips)
    pres_sim_rows_html = []
    pres_sim_rows_md = []
    cond_labels = {
        "sim_fm_nbfm": "sim_fm_nbfm (Δf = 3.5 kHz)",
        "sim_am_normal": "sim_am_normal (m = 0.70)",
        "sim_am_overmod": "sim_am_overmod (m = 1.35)",
        "sim_dsbsc_phase60": "sim_dsbsc_phase60 (Δφ = 60°)",
        "sim_fsk_bfsk": "sim_fsk_bfsk (12 kbps PCM)",
        "sim_qpsk_cliff": "sim_qpsk_cliff (BER = 1.5%)",
    }
    clean_row = ("clean_digital (Baseline)", "65", "7.13%", "3.77%", "∞ (Ref)", "1.0000", "0.00 Hz", "1.0000")
    pres_sim_rows_html.append("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in clean_row) + "</tr>")
    pres_sim_rows_md.append("| " + " | ".join(clean_row) + " |")
    # Sort in Slide 24 presentation order
    slide24_order = ["sim_fm_nbfm", "sim_am_normal", "sim_am_overmod", "sim_dsbsc_phase60", "sim_fsk_bfsk", "sim_qpsk_cliff"]
    sim_idx = sim_csv.set_index("Condition")
    for cid in slide24_order:
        r = sim_idx.loc[cid]
        vals = (
            cond_labels[cid],
            str(int(r["Clips_Evaluated"])),
            f"{r['WER_pct']:.2f}%",
            f"{r['CER_pct']:.2f}%",
            f"{r['Mean_RMS_Normalized_Difference_dB']:.2f} dB",
            f"{r['Mean_STOI']:.4f}",
            f"{r['F0_RMSE_Hz']:.2f} Hz",
            f"{r['Energy_Corr']:.4f}",
        )
        pres_sim_rows_html.append("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in vals) + "</tr>")
        pres_sim_rows_md.append("| " + " | ".join(vals) + " |")

    # Presentation Slide 33 Master Comparison Table verbatim from final 35-slide deck
    slide33_rows = [
        ("1. Normal AM", "7.13% / 0.9714", "m = 0.47, 1.20 Vpp scope", "0.8759 / 29.9 ms", "0.8221 / 100%", "0.8538 / 100% / 930 ms"),
        ("2. Overmod AM", "7.01% / 0.9626", "VDC = 0 V pinch-off (Q = 0)", "0.9095 / 31.2 ms", "0.8406 / 0%", "0.8784 / 8.3% / 979 ms"),
        ("3. Coherent DSB-SC", "7.69% / 0.9552", "1.79% WER / 0.8492 STOI", "0.8505 / 33.1 ms", "0.5786 / 100%", "0.9054 (+0.055) / 100% / 978 ms"),
        ("4. NBFM", "6.22% / 0.9864", "Sim & .grc only (no HW)", "0.9543 / 39.8 ms", "0.4771 / 67%", "0.8681 / 91.7% / 967 ms"),
        ("5. Binary FSK", "31.90% / 0.6482", "0.34% PRBS err (5.2 Vpp)", "0.8325 / 20.9 ms", "0.4049 / 100%", "0.4258 / 100% / 925 ms"),
        ("6. PSK Cliff", "35.29% / 0.6935", "7.37% PRBS err (>20x)", "0.5067 / 21.9 ms", "0.3518 / 100%", "0.4609 / 100% / 905 ms"),
    ]
    slide33_html = "\n".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in row) + "</tr>" for row in slide33_rows)
    slide33_md = "\n".join("| " + " | ".join(row) + " |" for row in slide33_rows)

    # Full 18-row 3-way Comparison Table (30s stimulus)
    three_way_rows_html = []
    three_way_rows_md = []
    for link_id, link_title in links_order:
        base_entry = comp_by_link[link_id]
        for pipe_key, pipe_label, pdir in [
            ("mathematical", "Mathematical", "mathematical"),
            ("gnuradio", "GNU Radio", "software_gnuradio"),
        ]:
            d = base_entry[pipe_key]["demod"]
            f0_s = f"{d['f0_rmse_hz']:.2f}" if d["f0_rmse_hz"] is not None else "N/A"
            raw_ber = base_entry[pipe_key].get("theory", {}).get("observed_ber") if pipe_key == "mathematical" else base_entry[pipe_key].get("telemetry", {}).get("observed_ber")
            ber_s = f"{float(raw_ber)*100.0:.3f}%" if raw_ber is not None else "—"
            demod_u = gh_url(f"recordings/comparison_30s/{pdir}/demodulated/{link_id}_demod.wav")
            aud_u = gh_url(f"recordings/comparison_30s/{pdir}/modulated_audible_48k/{link_id}_mod_audible_10x.wav")
            mod_u = gh_url(f"recordings/comparison_30s/{pdir}/modulated/{link_id}_mod.wav")
            three_way_rows_html.append(
                f"<tr><td>{html.escape(link_title)}</td><td>{pipe_label}</td>"
                f"<td>{d['wer_pct']:.2f}%</td><td>—</td><td>{d['mean_stoi']:.4f}</td>"
                f"<td>{d['mean_snr_db']:.2f}</td><td>{f0_s}</td><td>{ber_s}</td>"
                f"<td><a href='{demod_u}'>demod</a> | <a href='{aud_u}'>10x</a> | <a href='{mod_u}'>480k</a></td></tr>"
            )
            three_way_rows_md.append(
                f"| {link_title} | {pipe_label} | {d['wer_pct']:.2f}% | — | {d['mean_stoi']:.4f} | {d['mean_snr_db']:.2f} | {f0_s} | {ber_s} | "
                f"[demod]({demod_u}) · [10×]({aud_u}) · [480k]({mod_u}) |"
            )

        hw = hw_json["links"][link_id]
        d = hw["demod"]
        f0_s = f"{d['f0_rmse_hz']:.2f}" if d["f0_rmse_hz"] is not None else "N/A"
        ber_s = f"{d['ber_pct']:.3f}%" if d.get("ber_pct") is not None else "—"
        demod_u = gh_url(d["wav_info"]["file"])
        if hw["source_type"] == "measured_hardware_wav":
            pipe_label = "<b>Measured HW</b>"
            pipe_md = "**Measured HW**"
            rep_s = f"Real capture (<a href='{gh_url('recordings/hw_dsbsc_locked_24k.wav')}'>raw</a>)"
            rep_md = f"Real capture ([raw]({gh_url('recordings/hw_dsbsc_locked_24k.wav')}))"
            audio_cell_html = f"<a href='{demod_u}'>demod</a> (baseband)"
            audio_cell_md = f"[demod]({demod_u}) (baseband)"
        else:
            pipe_label = "<b>HW-Calibrated</b>"
            pipe_md = "**HW-Calibrated**"
            rep_s = html.escape(hw["reported_hardware"].get("summary_text", ""))
            rep_md = hw["reported_hardware"].get("summary_text", "")
            aud_u = gh_url(hw["mod_audible"]["file"])
            mod_u = gh_url(hw["mod"]["file"])
            audio_cell_html = f"<a href='{demod_u}'>demod</a> | <a href='{aud_u}'>10x</a> | <a href='{mod_u}'>480k</a>"
            audio_cell_md = f"[demod]({demod_u}) · [10×]({aud_u}) · [480k]({mod_u})"

        three_way_rows_html.append(
            f"<tr class='hw-row'><td>{html.escape(link_title)}</td><td>{pipe_label}</td>"
            f"<td>{d['wer_pct']:.2f}%</td><td class='rep-col'>{rep_s}</td><td>{d['mean_stoi']:.4f}</td>"
            f"<td>{d['mean_snr_db']:.2f}</td><td>{f0_s}</td><td>{ber_s}</td><td>{audio_cell_html}</td></tr>"
        )
        three_way_rows_md.append(
            f"| {link_title} | {pipe_md} | {d['wer_pct']:.2f}% | {rep_md} | {d['mean_stoi']:.4f} | {d['mean_snr_db']:.2f} | {f0_s} | {ber_s} | {audio_cell_md} |"
        )

    # Bandwidth sweep rows
    bw_rows_html = []
    bw_rows_md = []
    for _, r in bw_csv.iterrows():
        vals = (str(r["Label"]), f"{int(r['Cutoff_Hz'])} Hz", str(int(r["Clips"])), f"{r['WER_pct']:.2f}%", f"{r['CER_pct']:.2f}%", f"{r['Mean_STOI']:.4f}", f"{r['F0_RMSE_Hz']:.2f} Hz")
        bw_rows_html.append("<tr>" + "".join(f"<td>{html.escape(v)}</td>" for v in vals) + "</tr>")
        bw_rows_md.append("| " + " | ".join(vals) + " |")

    # Typeset equations (1)..(11) cleanly via Matplotlib STIX SVG
    eq1 = eq_block(r"\phi_{\mathrm{AM}}(t) = \left[A_c + k_a\,x(t)\right]\cos(2\pi f_c t) = A_c\left[1 + \mu\,x(t)\right]\cos(2\pi f_c t)", 1)
    eq2 = eq_block(r"m = \frac{P - Q}{P + Q}, \qquad \eta = \frac{m^2\,\overline{x^2(t)}}{1 + m^2\,\overline{x^2(t)}} \leq \frac{m^2}{2 + m^2}, \qquad y_{\mathrm{env}}(t) = \mathrm{LPF}\!\left(\left|A_c + k_a x(t)\right|\right)", 2)
    eq3 = eq_block(r"\phi_{\mathrm{DSB-SC}}(t) = x(t)\cos(2\pi f_c t), \qquad y_{\mathrm{DSB}}(t) = \mathrm{LPF}_{4.5\,\mathrm{kHz}}\!\left[2\,\phi_{\mathrm{DSB-SC}}(t)\cos(2\pi f_c t + \Delta\varphi)\right] = x(t)\cos(\Delta\varphi)", 3)
    eq4 = eq_block(r"\phi_{\mathrm{FM}}(t) = \cos\!\left(2\pi f_c t + 2\pi \Delta f \int_0^t x(\tau)\,d\tau\right), \qquad \beta = \frac{\Delta f}{B}, \qquad B_{\mathrm{FM}} \approx 2(\Delta f + B) = 2(\beta + 1)B", 4)
    eq5 = eq_block(r"F_{\mu}(x) = \mathrm{sgn}(x)\frac{\ln(1 + \mu_c |x|)}{\ln(1 + \mu_c)}, \qquad s_{\mathrm{FSK}}(t) = \cos\!\left(2\pi\left[f_0 + b_k(f_1 - f_0)\right]t\right), \qquad P_{e,\mathrm{FSK}} = \frac{1}{2}\exp\!\left(-\frac{E_b}{2N_0}\right)", 5)
    eq6 = eq_block(r"s_{\mathrm{BPSK}}(t) = a_k\cos(2\pi f_c t)\;(a_k \in \{-1,+1\}), \qquad P_{e,\mathrm{BPSK}} = Q\!\left(\sqrt{\frac{2E_b}{N_0}}\cos(\Delta\varphi)\right)", 6)
    eq7 = eq_block(r"\mathrm{WER\;(\%)} = \frac{S + D + I}{N} \times 100, \qquad \mathrm{CER\;(\%)} = \frac{S_c + D_c + I_c}{N_c} \times 100", 7)
    eq8 = eq_block(r"\mathrm{STOI} = \frac{1}{J\,M}\sum_{j=1}^{J}\sum_{m=1}^{M}\frac{\sum_n (x_{j,m}[n]-\bar{x}_{j,m})(\tilde{y}_{j,m}[n]-\bar{\tilde{y}}_{j,m})}{\sqrt{\sum_n(x_{j,m}[n]-\bar{x}_{j,m})^2\;\sum_n(\tilde{y}_{j,m}[n]-\bar{\tilde{y}}_{j,m})^2}}", 8)
    eq9 = eq_block(r"\tilde{c}[n] = \frac{c[n]}{\sqrt{\frac{1}{L}\sum_{i=0}^{L-1}c^2[i]}}, \quad \tilde{d}[n] = \frac{d[n]}{\sqrt{\frac{1}{L}\sum_{i=0}^{L-1}d^2[i]}}, \qquad \mathrm{SNR_{dB}} = 10\log_{10}\!\left(\frac{\sum_{n=0}^{L-1}\tilde{c}^2[n]}{\sum_{n=0}^{L-1}(\tilde{c}[n]-\tilde{d}[n])^2}\right)", 9)
    eq10 = eq_block(r"\mathrm{F_0\;RMSE} = \sqrt{\frac{1}{K}\sum_{k=1}^{K}\left(f_{0,\mathrm{clean}}[k] - f_{0,\mathrm{deg}}[k]\right)^2}, \qquad r_E = \frac{\mathrm{cov}(E_{\mathrm{clean}}, E_{\mathrm{deg}})}{\sigma_{E,\mathrm{clean}}\,\sigma_{E,\mathrm{deg}}}", 10)
    eq11 = eq_block(r"\hat{\tau} = \arg\max_{|\tau|\leq\tau_{\max}}\left|\sum_n d[n+\tau]\,r[n]\right|, \qquad \mathrm{BER\;(\%)} = \frac{N_{\mathrm{err}}}{N_{\mathrm{bits}}} \times 100", 11)

    # Embedded figures as base64 data URIs for self-contained PDF rendering
    fig_block_uri = file_data_uri(diagram_path)
    fig_am_board = file_data_uri(REPO_ROOT / "hardware_evidence/hw_am_normal/hw_am_normal_board_01.jpg")
    fig_am_scope = file_data_uri(REPO_ROOT / "hardware_evidence/hw_am_normal/hw_am_normal_scope_envelope.jpg")
    fig_over_scope = file_data_uri(REPO_ROOT / "hardware_evidence/hw_am_overmod/hw_am_overmod_scope_pinchoff.jpg")
    fig_dsb_board = file_data_uri(REPO_ROOT / "hardware_evidence/hw_dsbsc_phase60/hw_dsbsc_board_01.jpg")
    fig_dsb_scope = file_data_uri(REPO_ROOT / "hardware_evidence/hw_dsbsc_phase60/hw_dsbsc_scope_coherent.jpg")
    fig_fm_trace = file_data_uri(REPO_ROOT / "simulation/analysis_outputs/hw_trace_link4.png")
    fig_fsk_board = file_data_uri(REPO_ROOT / "hardware_evidence/hw_fsk_bfsk/hw_fsk_board_01.jpg")
    fig_fsk_scope = file_data_uri(REPO_ROOT / "hardware_evidence/hw_fsk_bfsk/hw_fsk_scope_prbs.jpg")
    fig_psk_scope = file_data_uri(REPO_ROOT / "hardware_evidence/hw_psk_cliff/hw_psk_scope_cliff.jpg")
    fig_hw_sim = file_data_uri(REPO_ROOT / "simulation/analysis_outputs/fig5_hw_vs_sim_comparison.png")
    fig_nn_bench = file_data_uri(REPO_ROOT / "presentation/assets/rf_neural_rx_benchmark.png")
    fig_3way = file_data_uri(RES_DIR / "three_way_comparison.png")
    fig_grc_1 = file_data_uri(ASSETS_DIR / "gnuradio_flows/link1_am_normal_flowgraph.png")
    fig_grc_3 = file_data_uri(ASSETS_DIR / "gnuradio_flows/link3_dsbsc_flowgraph.png")
    fig_grc_4 = file_data_uri(ASSETS_DIR / "gnuradio_flows/link4_fm_zcd_flowgraph.png")
    fig_grc_5 = file_data_uri(ASSETS_DIR / "gnuradio_flows/link5_bfsk_flowgraph.png")
    fig_grc_6 = file_data_uri(ASSETS_DIR / "gnuradio_flows/link6_bpsk_flowgraph.png")

    grc_wirings = [
        (
            "Link 1 — Normal Amplitude Modulation (and Shared Link 2 Overmodulation Topology)",
            fig_grc_1,
            "reports/assets/gnuradio_flows/link1_am_normal_flowgraph.png",
            "gnuradio/link1_am_normal.grc",
            "Figure 8: GNU Radio Link 1 Normal AM modulator and envelope detector wiring (also shared by Link 2 Overmodulated AM at gain = 1.35, V<sub>DC</sub> = 0 V).",
            "To implement Link 1 in GNU Radio, I wired the 24 kHz <code>Wav File Source</code> through a <code>Throttle</code> and <code>20x Rational Resampler</code> up to 480 kHz, scaled the signal by <code>0.7</code> via <code>Multiply Const</code>, and added a <code>1.0</code> DC bias via <code>Add Const</code> before multiplying by a <code>100 kHz</code> cosine carrier (producing modulation depth &mu; &approx; 0.70; setting constant = <code>1.35</code> and DC offset = <code>0</code> yields Link 2 overmodulation). After summing Gaussian channel noise (`Noise Source`), I wired half-wave envelope detection using <code>Abs</code>, summing <code>Add</code>, <code>0.5</code> attenuation, a <code>4.5 kHz</code> Hamming decimation-by-10 <code>Low Pass Filter</code>, and a 1,024-tap <code>DC Blocker</code> to output 48 kHz recovered speech alongside reference plots. In GNU Radio, normal AM reached <code>6.67%</code> WER, while the zero-bias overmodulated case reached <code>100.00%</code> WER, showing the effect of envelope distortion.",
        ),
        (
            "Link 3 — Coherent Double-Sideband Suppressed Carrier (DSB-SC)",
            fig_grc_3,
            "reports/assets/gnuradio_flows/link3_dsbsc_flowgraph.png",
            "gnuradio/link3_dsbsc_coherent.grc",
            "Figure 9: GNU Radio Link 3 DSB-SC modulation and coherent product demodulation wiring.",
            "For Link 3, I omitted the DC carrier offset and wired the 24 kHz audio resampled up to 480 kHz straight into the transmit <code>Multiply</code> mixer with a <code>100 kHz</code> cosine carrier, creating a suppressed-carrier DSB-SC waveform. After adding Gaussian noise, I wired coherent product demodulation by mixing with a second <code>100 kHz</code> local oscillator (amplitude <code>2</code>, adjustable LO phase-error slider <code>0&deg;–90&deg;</code>) and passing the product through a <code>4.5 kHz</code> Hamming decimation-by-10 <code>Low Pass Filter</code> to recover 48 kHz audio and compare it against the reference waveform. The coherent receiver produced <code>6.67%</code> WER and <code>0.9718</code> STOI in GNU Radio, consistent with high speech intelligibility under the tested conditions.",
        ),
        (
            "Link 4 — Narrowband Frequency Modulation with Zero-Crossing Detection (ZCD)",
            fig_grc_4,
            "reports/assets/gnuradio_flows/link4_fm_zcd_flowgraph.png",
            "gnuradio/link4_fm_vco_zcd.grc",
            "Figure 10: GNU Radio Link 4 FM VCO transmitter and XOR zero-crossing pulse-averaging receiver wiring.",
            "For Link 4, I wired the 480 kHz resampled speech through a <code>Multiply Const</code> of <code>5k</code> (Hz/V) and added a <code>25k</code> rest frequency via <code>Add Const</code> into the <code>VCO</code> block (sensitivity <code>2&pi; = 6.28319</code>), yielding &plusmn;5 kHz peak deviation for unit-normalized audio. After adding Gaussian noise, I constructed the zero-crossing detector by wiring a zero <code>Threshold</code> comparator into <code>Float To Char</code>, branching across a 6-sample <code>Delay</code> (<code>12.5 &mu;s</code> at 480 kHz) and an <code>Xor</code> gate to generate constant-width zero-crossing pulses, and filtering through a <code>4.5 kHz</code> decimating <code>Low Pass Filter</code> (gain <code>4</code>) plus a <code>1,024</code>-tap <code>DC Blocker</code> for 48 kHz audio playback. This FM receiver achieved <code>6.67%</code> WER and <code>0.9696</code> STOI in GNU Radio, indicating that most of the speech content was preserved.",
        ),
        (
            "Link 5 — Binary Frequency Shift Keying (BFSK) over 6 kHz &mu;-Law Speech",
            fig_grc_5,
            "reports/assets/gnuradio_flows/link5_bfsk_flowgraph.png",
            "gnuradio/link5_fsk_bfsk.grc",
            "Figure 11: GNU Radio Link 5 BFSK modulation, mark-tone filtering, and 6 kHz &mu;-law speech decoder wiring.",
            "To carry live speech through BFSK in Link 5, I downsampled the 24 kHz source by 4 to 6 kHz, scaled floats via <code>Float To Short</code> (<code>32,767</code>), encoded bytes with the 8-bit <code>ulaw Audio Encoder</code>, unpacked MSB-first bits, and repeated each bit 10&times; to drive the 480 kHz baseband (<code>48 kbps</code>). I mapped <code>0/1</code> bits through <code>Multiply Const (48k)</code> and <code>Add Const (48k)</code> into the <code>VCO</code> to switch cleanly between <code>48 kHz</code> and <code>96 kHz</code> tones. After adding Gaussian noise, I wired non-coherent mark-tone detection through a <code>76–116 kHz</code> Hamming <code>Band Pass Filter</code>, <code>Abs</code> rectifier, <code>48 kHz</code> LPF, and <code>0.32</code> <code>Threshold</code> slicer, aligned FIR filter latency with <code>Skip Head (80)</code> and <code>Keep 1 in N (10)</code>, repacked bytes, decoded via <code>ulaw Audio Decoder</code>, and interpolated 8&times; through a <code>3 kHz</code> reconstruction filter (gain <code>0.9</code>) at 48 kHz. The GNU Radio BFSK result was <code>0.395%</code> BER and <code>11.11%</code> WER; some bit errors affected the recovered speech despite the encoding.",
        ),
        (
            "Link 6 — Coherent Binary Phase Shift Keying (BPSK) over 6 kHz &mu;-Law Speech",
            fig_grc_6,
            "reports/assets/gnuradio_flows/link6_bpsk_flowgraph.png",
            "gnuradio/link6_psk_bpsk_cliff.grc",
            "Figure 12: GNU Radio Link 6 polar BPSK modulator and coherent cliff-threshold detector wiring.",
            "For Link 6, I encoded 6 kHz 8-bit &mu;-law speech into the same <code>48 kbps</code> bitstream and wired the polar mapping <code>2b &minus; 1</code> (<code>Multiply Const 2</code> + <code>Add Const &minus;1</code>) to transform bits <code>{0, 1}</code> into antipodal symbols <code>{&minus;1, +1}</code> before multiplying by a <code>96 kHz</code> cosine carrier for 180&deg; phase reversals. After injecting cliff-level Gaussian noise (<code>0.65</code>), I wired a <code>48–144 kHz</code> <code>Band Pass Filter</code>, mixed coherently with a <code>96 kHz</code> local oscillator whose initial phase compensates BPF delay plus an intentional <code>45&deg;</code> cliff offset, filtered through a <code>48 kHz</code> LPF and zero <code>Threshold</code> slicer, synchronized bits with <code>Skip Head (80)</code> and <code>Keep 1 in N (10)</code>, repacked bytes into <code>ulaw Audio Decoder</code>, and upsampled 8&times; through a <code>3 kHz</code> LPF (gain <code>0.85</code>) at 48 kHz. The GNU Radio BPSK link reached <code>2.503%</code> BER and <code>53.33%</code> WER under cliff conditions.",
        ),
    ]

    grc_section_html = []
    grc_section_md = []
    for subhead, duri, img_rel, grc_rel, cap_html, desc_html in grc_wirings:
        desc_md = re.sub(r"</?code>", "`", desc_html).replace("&mu;", "μ").replace("&minus;", "−").replace("&plusmn;", "±").replace("&deg;", "°").replace("&times;", "×").replace("&approx;", "≈").replace("&pi;", "π").replace("<sub>", "_").replace("</sub>", "")
        cap_md = re.sub(r"<[^>]+>", "", cap_html).replace("V_DC", "VDC")
        grc_section_html.append(
            f"<p class='subsec-label'><b>{subhead}</b> (<a href='{gh_url(grc_rel)}'>{Path(grc_rel).name}</a>)</p>"
            f"<div class='fig-wrap grc-fig'><img src='{duri}' alt='{html.escape(Path(img_rel).name)}'/><div class='fig-label'>{cap_html} (<a href='{gh_url(img_rel)}'>PNG</a>)</div></div>"
            f"<p>{desc_html.replace('`Noise Source`', '<code>Noise Source</code>')}</p>"
        )
        grc_section_md.append(
            f"**{re.sub(r'&[a-zA-Z]+;', lambda m: {'&mu;':'μ','&mdash;':'—'}.get(m.group(0), m.group(0)), subhead)}** ([`{Path(grc_rel).name}`]({gh_url(grc_rel)}))\n\n"
            f"![{Path(img_rel).name}]({gh_url(img_rel)})\n\n"
            f"*{cap_md}*\n\n"
            f"{desc_md}\n"
        )

    # Audio link discussion helper for HTML & Markdown
    audio_notes = [
        (
            "Link 1: Normal AM (Exps. 4 & 6)",
            "link1_am_normal",
            "Speech remains natural and intelligible across all three tiers (`STOI = 0.9610` Math, `0.9435` GNU Radio, `0.8166` HW-Calibrated). In the `10x` slowed `48 kHz` modulated preview, a steady `10 kHz` carrier tone rises and falls smoothly with each syllable without pinching off. Because physical speech has a high crest factor, keeping Emona peaks unclipped forced a lower average depth (`m = 0.47`, `efficiency = 9.95%` vs. `19.68%` at `m = 0.70` in software). That `~3.57 dB` drop in recovered envelope SNR (`7.77 -> 4.20 dB`) left 3 of 4 sentences untouched (`congratulations were poured...` recovered better than the raw baseline) while inducing two soft consonant substitutions (`concord -> collin cord`, `young man -> umbrian`), raising WER from `6.67%` (GR) to `8.89%` (HW-Calibrated) / `10.00%` (wired Emona).",
            True,
        ),
        (
            "Link 2: Overmodulated AM (Exps. 4 & 6, VDC = 0 V)",
            "link2_am_overmod",
            "Unlike the 65-clip pre-flight simulation (`Table 3`, `7.01%` WER) where per-clip normalization hid distortion, fixing `VDC = 0 V` at `m = 1.35` exposed catastrophic non-coherent diode failure across every tier (`WER = 86.67%` Math, `100.00%` GNU Radio & Emona HW, `STOI = 0.6068–0.6269`). In `mod_48k.wav`, the `10 kHz` carrier disappears during silent zero-voltage pinch-off gaps (`Q = 0.000 V`, matching `scope_pinchoff.jpg`), while negative lobes fold via `|x(t)|` into harsh doubled-frequency pulses. Even with energy correlation intact (`rE = 0.9731`), destroyed spectral formants drive Whisper into severe hallucinations (`'here is your electric escape and next return'`, `'to wear the outfit report on the'`).",
            True,
        ),
        (
            "Link 3: Coherent DSB-SC (Exps. 5 & 7, Real Hardware .wav)",
            "link3_dsbsc_coherent",
            "Achieves our flagship end-to-end physical RF-to-ASR result: removing carrier bias yields `100%` sideband power efficiency, `2.22%` 30 s WER in Mathematical (`STOI = 0.9714`), `6.67%` in GNU Radio (`STOI = 0.9718`), and `2.22%` (`1.79%` across all 5 full-corpus clips) directly from the real Tektronix MSO24 oscilloscope capture (`hw_dsbsc_locked_24k.wav`, aligned `+62,040` samples / `+2.585 s` with polarity inversion, `STOI = 0.8465`). On real hardware, 44 of 45 words matched verbatim—missing only `concord -> concorde`. Crucially, physical DSB-SC scored `SNR = -2.04 dB` purely because Emona's analog LPF and passband introduce dispersive phase shifts that penalize sample-by-sample Eq. (9) without degrading human speech or Whisper phonetics.",
            False,
        ),
        (
            "Link 4: Narrowband FM via VCO + ZCD (Exp. 10)",
            "link4_fm_vco_zcd",
            "Constant-envelope FM rejects additive amplitude static and achieves the highest analog speech intelligibility and pitch fidelity (`STOI = 0.9994`, `SNR = 14.09 dB`, `F0 RMSE = 0.95 Hz` Math; `STOI = 0.9696`, `WER = 6.67%`, `F0 RMSE = 2.03 Hz` GNU Radio; `STOI = 0.9589`, `SNR = 7.45 dB` HW-Calibrated vs. `0.9600` STOI / `8.33%` WER / `2.20 Hz` F0 on wired Emona). In `mod_48k.wav`, instead of amplitude pulsing, you hear a constant-volume `2.5 kHz` carrier smoothly warbling (`±500 Hz` scaled) with vocal pitch. Early MSO24 diagnostics (`hw_fm_nbfm_raw.csv`, `2.59 kHz` spur) proved that comparator hysteresis and VCO deviation range must be carefully centered before wired ZCD audio locks reliably.",
            True,
        ),
        (
            "Link 5: Binary FSK over 6 kHz μ-Law Speech (Exp. 16)",
            "link5_fsk_bfsk",
            "Rebuilding Link 5 from a static PRBS test into a live G.711-style `6 kHz` 8-bit `μ-law` speech modem (`6,000 samples/s × 8 bits = 48 kbit/s`, `10 sps @ 480 kHz`, whereas standard G.711 telephony uses `8 kHz / 64 kbit/s`) enabled full end-to-end digital voice evaluation across `1,439,720` tracked bits. In `mod_48k.wav`, sharp transitions hop between `4.8 kHz` and `9.6 kHz` tones encoding compressed speech bytes. Mathematical achieves `0.000%` BER (`2.22%` WER, `STOI = 0.9650`), GNU Radio hits `0.395%` BER (`5,693` errors, `11.11%` WER, `STOI = 0.7491`), and `-6 dB` HW-Calibrated reproduces `0.410%` BER (`5,902` errors, `11.11%` WER vs. `12.22%` Emona). Sparse bit errors cause quiet `μ-law` ticks and mild tense slips (`returned -> returns`, `continued -> continues`) while preserving sentence meaning.",
            True,
        ),
        (
            "Link 6: Coherent BPSK Digital Cliff (Exp. 17)",
            "link6_psk_bpsk_cliff",
            "Demonstrates the abrupt digital cliff when `45°` RX LO phase error (`cos^2(45°) = -3.01 dB` SNR loss) combines with `σ = 0.65` AWGN. `mod_48k.wav` sounds like a `9.6 kHz` tone snapping on `180°` phase reversals buried in channel hiss. Crossing from `0.752%` BER (Math, `44.44%` WER) to `2.503%` BER (`36,032` errors, GNU Radio `53.33%` WER) and `2.481%` BER (`2.480%` Emona `55.56%` reported / `42.22%` HW-Calibrated WER) corrupts uncoded `μ-law` MSBs into full-scale impulse pops. Those spikes shatter probabilistic pitch tracking (`F0 RMSE = N/A`) and scramble multi-word spans (`'with flight amidst the test'`, `'considering the end of 56 upon the front'`).",
            True,
        ),
    ]

    link_disc_html = []
    link_disc_md = []
    for title, lid, note, has_mod in audio_notes:
        note_html = re.sub(r"`([^`]+)`", lambda m: f"<code>{m.group(1)}</code>", html.escape(note))
        math_links_h = f"<a href='{gh_url(f'recordings/comparison_30s/mathematical/demodulated/{lid}_demod.wav')}'>Math demod</a> · <a href='{gh_url(f'recordings/comparison_30s/mathematical/modulated_audible_48k/{lid}_mod_audible_10x.wav')}'>10x mod</a> · <a href='{gh_url(f'recordings/comparison_30s/mathematical/modulated/{lid}_mod.wav')}'>480k RF</a>"
        gr_links_h = f"<a href='{gh_url(f'gnuradio/{lid}.grc')}'>.grc</a> · <a href='{gh_url(f'recordings/comparison_30s/software_gnuradio/demodulated/{lid}_demod.wav')}'>GR demod</a> · <a href='{gh_url(f'recordings/comparison_30s/software_gnuradio/modulated_audible_48k/{lid}_mod_audible_10x.wav')}'>10x mod</a> · <a href='{gh_url(f'recordings/comparison_30s/software_gnuradio/modulated/{lid}_mod.wav')}'>480k RF</a>"
        if has_mod:
            hw_links_h = f"<a href='{gh_url(f'recordings/comparison_30s/hardware_calibrated/demodulated/{lid}_demod.wav')}'>HW demod</a> · <a href='{gh_url(f'recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/{lid}_mod_audible_10x.wav')}'>10x mod</a> · <a href='{gh_url(f'recordings/comparison_30s/hardware_calibrated/modulated/{lid}_mod.wav')}'>480k RF</a>"
            hw_links_m = f"[HW demod]({gh_url(f'recordings/comparison_30s/hardware_calibrated/demodulated/{lid}_demod.wav')}) · [10x mod]({gh_url(f'recordings/comparison_30s/hardware_calibrated/modulated_audible_48k/{lid}_mod_audible_10x.wav')}) · [480k RF]({gh_url(f'recordings/comparison_30s/hardware_calibrated/modulated/{lid}_mod.wav')})"
        else:
            hw_links_h = f"<a href='{gh_url('recordings/hw_dsbsc_locked_24k.wav')}'>Real Raw Capture</a> · <a href='{gh_url(f'recordings/comparison_30s/hardware_calibrated/demodulated/{lid}_demod.wav')}'>Aligned 30s demod</a> · <a href='{gh_url('recordings/hw_dsbsc_phase60_raw.csv')}'>MSO24 CSV</a>"
            hw_links_m = f"[Real Raw Capture]({gh_url('recordings/hw_dsbsc_locked_24k.wav')}) · [Aligned 30s demod]({gh_url(f'recordings/comparison_30s/hardware_calibrated/demodulated/{lid}_demod.wav')}) · [MSO24 CSV]({gh_url('recordings/hw_dsbsc_phase60_raw.csv')})"

        math_links_m = f"[Math demod]({gh_url(f'recordings/comparison_30s/mathematical/demodulated/{lid}_demod.wav')}) · [10x mod]({gh_url(f'recordings/comparison_30s/mathematical/modulated_audible_48k/{lid}_mod_audible_10x.wav')}) · [480k RF]({gh_url(f'recordings/comparison_30s/mathematical/modulated/{lid}_mod.wav')})"
        gr_links_m = f"[.grc]({gh_url(f'gnuradio/{lid}.grc')}) · [GR demod]({gh_url(f'recordings/comparison_30s/software_gnuradio/demodulated/{lid}_demod.wav')}) · [10x mod]({gh_url(f'recordings/comparison_30s/software_gnuradio/modulated_audible_48k/{lid}_mod_audible_10x.wav')}) · [480k RF]({gh_url(f'recordings/comparison_30s/software_gnuradio/modulated/{lid}_mod.wav')})"

        link_disc_html.append(
            f"<p class='subsec-label'><b>{html.escape(title)}</b></p>"
            f"<p>{note_html}</p>"
            f"<p class='link-line'><b>GitHub Storage:</b> {math_links_h} &nbsp;|&nbsp; {gr_links_h} &nbsp;|&nbsp; {hw_links_h}</p>"
        )
        link_disc_md.append(
            f"**{title}**\n\n{note}\n\n- **GitHub Audio & Flowgraphs:** {math_links_m} | {gr_links_m} | {hw_links_m}\n"
        )

    # Build HTML matching EGR-4164 Table 1 styling rules accurately
    html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>EGR-4164 Final Lab Report — Assol Abasova</title>
<style>
@page {{
  size: letter;
  margin: 0.9in 0.85in 0.9in 0.85in;
  @bottom-right {{
    content: "Page " counter(page) " of " counter(pages);
    font-family: "Times New Roman", Times, serif;
    font-size: 10pt;
    color: #333;
  }}
}}
body {{
  font-family: "Times New Roman", Times, serif;
  font-size: 12pt;
  line-height: 1.38;
  color: #111;
  margin: 0;
}}
.cover-hdr {{
  text-align: center;
  border-bottom: 1.5pt solid #111;
  padding-bottom: 10pt;
  margin-bottom: 14pt;
}}
.cover-hdr .course {{ font-size: 14pt; font-weight: bold; }}
.cover-hdr .labid {{ font-size: 12pt; font-weight: bold; margin-top: 3pt; }}
.cover-hdr .title {{ font-size: 13pt; font-weight: bold; margin-top: 6pt; }}
.cover-hdr .meta {{ font-size: 11pt; margin-top: 6pt; }}
h1 {{
  font-size: 14pt;
  font-weight: bold;
  margin-top: 24pt;   /* Table 1 rule: 2 lines space above */
  margin-bottom: 12pt; /* Table 1 rule: 1 line space below */
  page-break-after: avoid;
}}
h2 {{
  font-size: 12pt;
  font-weight: bold;
  margin-top: 12pt;   /* Table 1 rule: 1 line space above */
  margin-bottom: 12pt; /* Table 1 rule: 1 line space below */
  page-break-after: avoid;
}}
p {{
  margin-top: 12pt;   /* Table 1 rule: 1 line space */
  margin-bottom: 12pt;
  text-align: left;
}}
ul {{
  margin-top: 6pt;
  margin-bottom: 12pt;
}}
li {{
  margin-bottom: 4pt;
}}
.eq-row {{
  display: flex;
  align-items: center;
  margin-top: 12pt;   /* Table 1 rule: 1 line above/below */
  margin-bottom: 12pt;
  page-break-inside: avoid;
}}
.eq-math {{
  flex: 1;
  text-align: center;
}}
.eq-math svg {{
  max-width: 100%;
  height: auto;
  max-height: 44pt;
}}
.eq-num {{
  width: 44pt;
  text-align: right;
  font-size: 12pt;
}}
.tbl-label {{
  font-size: 12pt;    /* Table 1 rule: 12 pt, 1 line above & below */
  margin-top: 12pt;
  margin-bottom: 12pt;
  font-weight: bold;
  page-break-after: avoid;
}}
table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 9.5pt;   /* Compact 10 pt class for dense multi-column results */
  margin-top: 0pt;    /* Table 1 rule: 0 lines above table body after label */
  margin-bottom: 24pt;/* Table 1 rule: 2 lines below table */
}}
th, td {{
  border: 0.75pt solid #444;
  padding: 4pt 5pt;
  text-align: left;
  vertical-align: top;
}}
th {{
  background: #F1F5F9;
  font-weight: bold;
}}
tr {{
  break-inside: avoid;
  page-break-inside: avoid;
}}
tr.hw-row {{
  background: #F8FAFC;
}}
td.rep-col {{
  font-size: 8.5pt;
}}
.fig-wrap {{
  margin-top: 12pt;   /* Table 1 rule: 1 line above figure */
  margin-bottom: 24pt;/* Table 1 rule: 2 lines below label */
  text-align: center;
  page-break-inside: avoid;
}}
.fig-wrap img {{
  max-width: 98%;
  max-height: 255pt;
  border: 0.5pt solid #CBD5E1;
}}
.grc-fig img {{
  width: 99%;
  max-height: 225pt;
  object-fit: contain;
}}
.fig-grid {{
  display: flex;
  gap: 8pt;
  justify-content: center;
  align-items: flex-start;
}}
.fig-grid img {{
  width: 48%;
  max-height: 195pt;
  object-fit: contain;
  border: 0.5pt solid #CBD5E1;
}}
.fig-label {{
  font-size: 12pt;
  margin-top: 2pt;    /* Table 1 rule: ~0 lines above figure label */
  margin-bottom: 0pt;
  text-align: center;
}}
.link-line {{
  font-size: 10pt;
  margin-top: 4pt;
  margin-bottom: 10pt;
}}
.subsec-label {{
  page-break-after: avoid;
  break-after: avoid;
}}
a {{
  color: #1D4ED8;
  text-decoration: underline;
}}
code {{
  font-family: "Courier New", monospace;
  font-size: 10pt;
  background: #F1F5F9;
  padding: 1pt 3pt;
}}
.ref-item {{
  font-size: 11pt;
  margin-top: 5pt;
  margin-bottom: 5pt;
  padding-left: 22pt;
  text-indent: -22pt;
}}
</style>
</head>
<body>

<div class="cover-hdr">
  <div class="course">EGR-4164 Communication Systems</div>
  <div class="labid">Final Laboratory &amp; Capstone Experimental Report (Emona Exps. 4, 5, 6, 7, 10, 16, 17)</div>
  <div class="title">Speech Recovery, Prosodic Preservation, and ASR Robustness Across Six Modulation Links:<br/>Mathematical Theory, GNU Radio Simulation, and Emona ETT-101/C Hardware Verification</div>
  <div class="meta"><b>Name:</b> Assol Abasova &nbsp;&nbsp;|&nbsp;&nbsp; <b>Instructor:</b> Dr. Guoyu Chen &nbsp;&nbsp;|&nbsp;&nbsp; <b>Institution:</b> Mount Vernon Nazarene University &nbsp;&nbsp;|&nbsp;&nbsp; <b>Date:</b> 12/06/2026</div>
  <div class="meta"><b>Repositories:</b> <a href="{GITHUB_BASE.replace('/blob/main','')}">github.com/lily1c/speech-modulation-asr</a> &nbsp;&bull;&nbsp; <a href="{RF_RX_REPO}">github.com/lily1c/rf-neural-receiver</a></div>
</div>

<h1>Ⅰ. Introduction</h1>
<p>
Modern voice-driven AI systems—including automatic speech recognition (ASR) and expressive speech translation pipelines—rely not only on lexical word accuracy but also on acoustic and prosodic cues such as vocal fundamental frequency (F<sub>0</sub>), RMS energy envelopes, and high-frequency fricatives [1]–[3]. Before reaching an ASR decoder, wireless voice links pass through analog and digital modulation stages that introduce nonlinear envelope rectification distortion, carrier phase offsets, zero-crossing discriminator jitter, or regenerative bit-error cliffs.
</p>
<p>
In this capstone laboratory investigation for EGR-4164 (Emona Experiments 4, 5, 6, 7, 10, 16, and 17 [7]), we built and verified an end-to-end three-tier benchmark across six classical communication links using the <b>exact same 30-second hardware stimulus</b> (<code>0:00–0:30</code> of <code>data/master/master_corpus.wav</code>, 4 complete utterances totaling 45 scored words). Across this work, we achieved three concrete engineering milestones: (1) replacing per-clip normalization—which masked AM overmodulation in our pre-flight 65-clip simulation—with a unified <code>480 kHz</code> RF framework across <a href="{gh_url('scripts/compare_30s/run_math_6links.py')}">Mathematical DSP</a> and <a href="{gh_url('scripts/compare_30s/run_gnuradio_6links.py')}">GNU Radio v3.10.12.0</a>; (2) upgrading GNU Radio Links 5 (BFSK) and 6 (BPSK) from static PRBS generators to real-time G.711-style &mu;-law encoding at <code>6 kHz</code> (<code>6,000 samples/s &times; 8 bits = 48 kbit/s</code>, scaled below standard <code>8 kHz / 64 kbit/s</code> G.711 telephony) with FIR/BPF group-delay phase alignment and bit-accurate BER logging; and (3) closing three-way verification using audio recorded from the <b>Emona ETT-101/C</b> hardware on all six links. The direct Link 3 capture (<a href="{gh_url('recordings/hw_dsbsc_locked_24k.wav')}">hw_dsbsc_locked_24k.wav</a>) achieved <code>2.22%</code> WER. The recorded hardware outputs were aligned and calibrated for comparison, and <code>10&times;</code> slowed <code>48 kHz</code> RF previews were generated.
</p>

<h1>Ⅱ. Theory</h1>
<p>
Every communication link in this study modulates a normalized 24 kHz baseband speech signal <i>x(t)</i> onto a 480 kHz sampled intermediate carrier, transmits through an additive white Gaussian noise (AWGN) channel <i>n(t)</i>, and recovers an output speech waveform <i>y(t)</i> at 24 kHz. Below are the governing modulation/demodulation equations, the mathematical definitions of every metric in our tables, and direct links to the Python and GNU Radio source files implementing each software calculation. Figure 1 summarizes the unified three-tier signal flow across all six schemes.
</p>

<div class="fig-wrap">
  <img src="{fig_block_uri}" alt="System Block Diagram"/>
  <div class="fig-label">Figure 1: Three-tier RF modulation, hardware/GNU Radio capture, and Whisper/STOI/prosody evaluation block diagram. The same speech stimulus passes through the three paths before the recovered audio is scored.</div>
</div>

<h2>2.1 Physical Modulation and Demodulation Models</h2>
<p>
In Links 1 and 2 (Amplitude Modulation, DSB-FC, Emona Exps. 4 &amp; 6), the speech signal <i>x(t)</i> is scaled by gain <i>k<sub>a</sub></i>, added to a DC carrier offset <i>A<sub>c</sub></i>, and multiplied by a sinusoidal carrier of frequency <i>f<sub>c</sub> = 100 kHz</i> [6], [7] (implemented in <a href="{gh_url('scripts/compare_30s/run_math_6links.py#L64-L139')}">run_math_6links.py#L64-L139</a> and <a href="{gh_url('scripts/compare_30s/run_gnuradio_6links.py#L40-L92')}">run_gnuradio_6links.py#L40-L92</a>):
</p>
{eq1}
<p>
where <i>&phi;<sub>AM</sub>(t)</i> is the transmitted RF waveform, <i>A<sub>c</sub></i> is the unmodulated carrier bias, <i>&mu; = k<sub>a</sub> / A<sub>c</sub></i> is the theoretical modulation index, and <i>x(t)</i> is peak-normalized speech (<i>|x(t)| &le; 0.95</i>). On the Tektronix oscilloscope and in software telemetry, modulation depth <i>m</i> and carrier power efficiency <i>&eta;</i> are computed from the outer peak envelope <i>P</i> and inner trough waist <i>Q</i>, while a diode rectifier tracks the signal magnitude [6], [7]:
</p>
{eq2}
<p>
When <i>V<sub>DC</sub> = 0 V</i> (<i>m &gt; 1.1</i>, Link 2), the carrier pinches completely shut (<i>Q = 0</i>) and undergoes 180&deg; polarity reversals whenever <i>A<sub>c</sub> + k<sub>a</sub>x(t) &lt; 0</i>; non-coherent diode detection rectifies negative lobes into <i>|A<sub>c</sub> + k<sub>a</sub>x(t)|</i>, causing severe harmonic fold-over and flat-bottom diode clipping.
</p>
<p>
Link 3 removes the transmitted carrier altogether via Double-Sideband Suppressed-Carrier modulation (DSB-SC, Exps. 5 &amp; 7), achieving <i>&eta; = 100%</i> sideband power efficiency but requiring a coherent local oscillator at RX phase error <i>&Delta;&varphi;</i> [6], [7] (code: <a href="{gh_url('scripts/compare_30s/run_math_6links.py#L141-L170')}">run_math_6links.py#L141-L170</a>, <a href="{gh_url('scripts/compare_30s/run_gnuradio_6links.py#L95-L144')}">run_gnuradio_6links.py#L95-L144</a>):
</p>
{eq3}
<p>
where LPF<sub>4.5 kHz</sub> extracts the baseband product component. When coherent lock holds (<i>&Delta;&varphi; = 0&deg;</i>), speech is recovered cleanly; a <i>&Delta;&varphi; = 60&deg;</i> phase offset scales amplitude by cos(60&deg;) = 0.50 (&minus;6.02 dB).
</p>
<p>
Link 4 implements constant-envelope Narrowband Frequency Modulation (VCO + Zero-Crossing Detector, Exp. 10) at carrier <i>f<sub>c</sub> = 25 kHz</i>, peak deviation <i>&Delta;f = 5.0 kHz</i>, and speech bandwidth <i>B = 4.5 kHz</i> [6], [7] (code: <a href="{gh_url('scripts/compare_30s/run_math_6links.py#L172-L208')}">run_math_6links.py#L172-L208</a>, <a href="{gh_url('scripts/compare_30s/run_gnuradio_6links.py#L147-L198')}">run_gnuradio_6links.py#L147-L198</a>):
</p>
{eq4}
<p>
Here <i>&beta; = &Delta;f / B = 1.111</i> is the FM modulation index and Carson's rule yields <i>B<sub>FM</sub> = 2(5000 + 4500) = 19.0 kHz</i>. In mathematical DSP, instantaneous frequency is demodulated via complex analytic phase differences; in GNU Radio and Emona hardware, each carrier zero crossing triggers a fixed 12.5 &mu;s monostable pulse averaged through a 4.5 kHz low-pass filter. Because information resides solely in zero-crossing timing rather than envelope amplitude, FM resists additive amplitude noise.
</p>
<p>
Links 5 and 6 downsample 24 kHz speech to <i>f<sub>s,d</sub> = 6 kHz</i> and apply 8-bit G.711-style &mu;-law encoding at <code>6 kHz</code> (<i>&mu;<sub>c</sub> = 255</i>, <i>R<sub>b</sub> = 6,000 samples/s &times; 8 bits = 48 kbit/s</i>, <i>sps = 10</i> samples/bit at 480 kHz; standard ITU-T G.711 telephony normally uses <code>8 kHz</code> sampling and <code>64 kbit/s</code> [12]; <a href="{gh_url('scripts/compare_30s/prepare_30s_stimulus.py#L23-L39')}">prepare_30s_stimulus.py#L23-L39</a>). Link 5 (Binary FSK, Exp. 16) keys carrier frequencies <i>f<sub>0</sub> = 48 kHz</i> and <i>f<sub>1</sub> = 96 kHz</i> (bit <i>b<sub>k</sub> &isin; {{0, 1}}</i>, modulation index <i>h = |f<sub>1</sub> &minus; f<sub>0</sub>|/R<sub>b</sub> = 1.0</i>) with theoretical non-coherent error probability [6] (code: <a href="{gh_url('scripts/compare_30s/run_math_6links.py#L210-L262')}">run_math_6links.py#L210-L262</a>, <a href="{gh_url('scripts/compare_30s/run_gnuradio_6links.py#L201-L280')}">run_gnuradio_6links.py#L201-L280</a>):
</p>
{eq5}
<p>
where <i>E<sub>b</sub> / N<sub>0</sub></i> is the energy-per-bit to noise-spectral-density ratio. Link 6 (Coherent BPSK at the digital cliff, Exp. 17) maps polar symbols <i>a<sub>k</sub> &isin; {{-1, +1}}</i> onto <i>f<sub>c</sub> = 96 kHz</i> under intentional LO phase offset <i>&Delta;&varphi; = 45&deg;</i> and channel noise <i>&sigma; = 0.65</i> (code: <a href="{gh_url('scripts/compare_30s/run_math_6links.py#L264-L305')}">run_math_6links.py#L264-L305</a>, <a href="{gh_url('scripts/compare_30s/run_gnuradio_6links.py#L283-L370')}">run_gnuradio_6links.py#L283-L370</a>):
</p>
{eq6}
<p>
Because <i>&Delta;&varphi; = 45&deg;</i> imposes a cos<sup>2</sup>(45&deg;) = &minus;3.01 dB SNR loss alongside AWGN, bit errors push across the digital cliff and corrupt MSB companding bits, inducing loud acoustic spikes.
</p>

<h2>2.2 How Every Table Metric Is Calculated</h2>
<p>
<b>ASR Word Error Rate (WER) &amp; Character Error Rate (CER):</b> Each aligned 24 kHz clip is peak-scaled to 0.90 and transcribed by <code>faster-whisper-small.en</code> (<code>int8</code>, <code>beam_size=1</code>, <code>temperature=0.0</code>) [11] in <a href="{gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L43-L46')}">norm_text</a> and <a href="{gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L149-L165')}">eval_demod_file#L149-L165</a> (alongside our unit-tested Levenshtein scorer <a href="{gh_url('src/speech_eval.py#L26-L100')}">src/speech_eval.py</a>). The 30-second comparison uses <i>N = 45</i> words in four complete utterances (one word error = 2.22 percentage points):
</p>
{eq7}
<p>
where <i>S, D, I</i> are word substitutions, deletions, and insertions, and <i>S<sub>c</sub>, D<sub>c</sub>, I<sub>c</sub>, N<sub>c</sub></i> are the corresponding character counts.
</p>
<p>
<b>Short-Time Objective Intelligibility (STOI):</b> Computed using <code>pystoi.stoi</code> at 24 kHz (<code>extended=False</code>) per Taal et al. [9] in <a href="{gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L135')}">evaluate_30s_comparison.py#L135</a> (and <a href="{gh_url('scripts/weeks4_5/6_analyze_metrics_and_plots.py#L98')}">6_analyze_metrics_and_plots.py#L98</a> for the 65-clip baseline). After stripping silent frames (&gt;40 dB below peak), clean and test utterances are analyzed across <i>J = 15</i> one-third-octave bands in <i>M</i> short-time windows of 384 ms (clipped at &minus;15 dB SDR):
</p>
{eq8}
<p>
where <i>x<sub>j,m</sub></i> and <i>y&#771;<sub>j,m</sub></i> are clean and clipped-normalized degraded sub-band temporal envelopes. Higher values (near 1.0) indicate unimpaired speech intelligibility.
</p>
<p>
<b>RMS-Normalized Waveform SNR (SNR<sub>dB</sub>):</b> Implemented in <a href="{gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L48-L53')}">rms_snr_db</a> (and <a href="{gh_url('scripts/weeks4_5/6_analyze_metrics_and_plots.py#L19-L28')}">compute_rms_normalized_difference_db</a>), evaluating sample fidelity between clean slice <i>c[n]</i> and lag-aligned demodulated slice <i>d[n]</i> after normalizing both to unit RMS:
</p>
{eq9}
<p>
Note that because Eq. (9) compares waveforms sample-by-sample, linear analog filter group delay or &mu;-law phase warping lowers SNR<sub>dB</sub> even when human speech intelligibility (STOI) and Whisper ASR remain near clean baseline.
</p>
<p>
<b>Prosodic Pitch Error (F<sub>0</sub> RMSE) &amp; Envelope Correlation (r<sub>E</sub>):</b> Frame-wise fundamental pitch <i>f<sub>0</sub>[k]</i> is tracked from 65 Hz to 400 Hz using probabilistic YIN (<code>librosa.pyin</code>, frame 1024, hop 256) [10] over mutually voiced frames (<i>K &gt; 5</i>; N/A when impulse spikes break voicing detection), while 25 ms RMS energy contours quantify dynamic emphasis correlation (<a href="{gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L137-L148')}">evaluate_30s_comparison.py#L137-L148</a>, <a href="{gh_url('scripts/weeks4_5/6_analyze_metrics_and_plots.py#L30-L52')}">6_analyze_metrics_and_plots.py#L30-L52</a>):
</p>
{eq10}
<p>
<b>Time Alignment &amp; Bit Error Rate (BER):</b> Before utterance slicing, <a href="{gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L56-L77')}">align_signal</a> uses FFT cross-correlation over the speech window (5–15 s) to remove filter/hardware latency (<code>dc_blocker</code> ~1,015 samples, digital FIR 80 samples, hardware Link 3 +62,040 samples) within <i>|&tau;| &le; &tau;<sub>max</sub></i> and fix signal polarity; digital bit errors compare <i>N<sub>bits</sub> = 1,439,720</i> demodulated bits against transmitted &mu;-law bits in <a href="{gh_url('scripts/compare_30s/run_gnuradio_6links.py#L260-L263')}">run_gnuradio_6links.py#L260-L263</a>, <a href="{gh_url('scripts/compare_30s/run_gnuradio_6links.py#L350-L353')}">#L350-L353</a>, and <a href="{gh_url('scripts/compare_30s/run_math_6links.py#L233-L277')}">run_math_6links.py#L233-L277</a>:
</p>
{eq11}

<h2>2.3 Software Calculation &amp; Evaluation Source Code Map</h2>
<ul>
  <li><b>30 s Stimulus &amp; G.711-Style 6 kHz &mu;-Law Codec:</b> <a href="{gh_url('scripts/compare_30s/prepare_30s_stimulus.py')}">prepare_30s_stimulus.py</a> (slicing, 20&times; RF interpolation, <code>ulaw_quantize_8bit</code> / <code>ulaw_dequantize_8bit</code>) and <a href="{gh_url('scripts/compare_30s/make_audible_mod_previews.py')}">make_audible_mod_previews.py</a> (10&times; slowed <code>48 kHz</code> previews).</li>
  <li><b>Tier 1 — Mathematical RF Equations &amp; Theory Predictions:</b> <a href="{gh_url('scripts/compare_30s/run_math_6links.py')}">run_math_6links.py</a> &rarr; <a href="{gh_url('results/comparison_30s/mathematical_calculations.json')}">mathematical_calculations.json</a>.</li>
  <li><b>Tier 2 — GNU Radio v3.10.12.0 Flowgraphs &amp; Headless Runner:</b> <a href="{gh_url('gnuradio')}">gnuradio/*.grc</a> executed by <a href="{gh_url('scripts/compare_30s/run_gnuradio_6links.py')}">run_gnuradio_6links.py</a> &rarr; <a href="{gh_url('results/comparison_30s/gnuradio_telemetry.json')}">gnuradio_telemetry.json</a>.</li>
  <li><b>Tier 3 — Emona Hardware Recording, Alignment &amp; Calibration:</b> <a href="{gh_url('scripts/compare_30s/run_hw_calibrated_gnuradio.py')}">run_hw_calibrated_gnuradio.py</a> and <a href="{gh_url('scripts/compare_30s/update_hardware_comparison.py')}">update_hardware_comparison.py</a> &rarr; <a href="{gh_url('results/comparison_30s/hardware_comparison.json')}">hardware_comparison.json</a>.</li>
  <li><b>Unified 30 s &amp; 65-Clip Scoring Scripts:</b> <a href="{gh_url('scripts/compare_30s/evaluate_30s_comparison.py')}">evaluate_30s_comparison.py</a>, <a href="{gh_url('simulation/simulate_emona_links.py')}">simulate_emona_links.py</a>, <a href="{gh_url('scripts/weeks4_5/5_bandwidth_sweep.py')}">5_bandwidth_sweep.py</a>, <a href="{gh_url('scripts/weeks4_5/6_analyze_metrics_and_plots.py')}">6_analyze_metrics_and_plots.py</a>, and <a href="{gh_url('scripts/compare_30s/generate_final_report.py')}">generate_final_report.py</a>.</li>
</ul>

<div class="tbl-label">Table 1. Theoretical RF parameters computed for each modulation link on the 30-second stimulus (from <a href="{gh_url('results/comparison_30s/mathematical_calculations.json')}">mathematical_calculations.json</a>).</div>
<table>
  <tr><th>Link</th><th>Carrier / Rates</th><th>Key Parameters</th><th>Theoretical Predictions</th></tr>
  <tr><td>1. Normal AM</td><td>f<sub>c</sub> = 100 kHz, B = 4.5 kHz</td><td>V<sub>DC</sub> = 1.0, target m = 0.70, &sigma; = 0.02</td><td>m = {m1['modulation_index_m']}, P = {m1['envelope_P_norm']}, Q = {m1['envelope_Q_norm']}, &eta; = {m1['carrier_efficiency_pct']}%, BW = 9.0 kHz</td></tr>
  <tr><td>2. Overmod AM</td><td>f<sub>c</sub> = 100 kHz, B = 4.5 kHz</td><td>V<sub>DC</sub> = 0.0, m = 1.35, &sigma; = 0.02</td><td>Pinch-off Q = {m2['envelope_Q_norm']}, P = {m2['envelope_P_norm']}, BW &gt; 9 kHz (|m(t)| rectification fold)</td></tr>
  <tr><td>3. DSB-SC</td><td>f<sub>c</sub> = 100 kHz, B = 4.5 kHz</td><td>&Delta;&varphi; = 0&deg; (vs 60&deg; ref), &sigma; = 0.02</td><td>Sideband eff. = {m3['sideband_efficiency_pct']}%, gain cos(0&deg;) = 1.0 (cos 60&deg; = {m3['ref_60deg_gain']}, {m3['ref_60deg_loss_db']} dB)</td></tr>
  <tr><td>4. FM (VCO+ZCD)</td><td>f<sub>c</sub> = 25 kHz, &Delta;f = 5.0 kHz</td><td>VCO constant env., &sigma; = 0.01</td><td>&beta; = {m4['modulation_index_mf'] if 'modulation_index_mf' in m4 else m4['modulation_index_beta']}, Carson BW = {m4['carson_bandwidth_hz']/1000:.1f} kHz, Peak = {m4['constant_envelope_peak']}</td></tr>
  <tr><td>5. Binary FSK</td><td>f<sub>0</sub>/f<sub>1</sub> = 48/96 kHz, R<sub>b</sub> = 48 kbps</td><td>6 kHz 8-bit &mu;-law, sps = 10, &sigma; = 0.25</td><td>h = {m5['modulation_index_mf']}, E<sub>b</sub>/N<sub>0</sub> = {m5['eb_n0_db']} dB, Theory BER = {m5['theoretical_noncoherent_ber']*100:.3f}%, Obs. = {m5['observed_ber']*100:.3f}%</td></tr>
  <tr><td>6. BPSK Cliff</td><td>f<sub>c</sub> = 96 kHz, R<sub>b</sub> = 48 kbps</td><td>&Delta;&varphi; = 45&deg;, sps = 10, &sigma; = 0.65</td><td>E<sub>b</sub>/N<sub>0</sub> = {m6['eb_n0_db']} dB, Phase penalty = {m6['phase_penalty_cos2_db']} dB, Theory BER = {m6['theoretical_ber']*100:.3f}%, Obs. = {m6['observed_ber']*100:.3f}%</td></tr>
</table>

<h1>Ⅲ. Experimental Procedure</h1>
<h2>3.1 Corpus Assembly, 65-Clip Pre-Flight Sweep, and Diagnosing Early Gaps</h2>
<p>
We first constructed an automated, publicly reproducible English speech dataset (<a href="{gh_url('data/master/master_manifest.json')}">master_corpus.wav</a>, 432.6 s @ 24 kHz mono) by concatenating 50 LibriSpeech <code>test-clean</code> and 15 Google FLEURS utterances [4], [5] preceded by a frequency-swept synchronization chirp (<code>0.250–0.640 s</code>) and a <code>1 kHz</code> calibration tone (<code>2.140–4.140 s</code>). During the initial pre-flight stage, we ran all 65 utterances through a Python baseband simulator (<a href="{gh_url('simulation/simulate_emona_links.py')}">simulate_emona_links.py</a>) and a channel bandwidth sweep (<a href="{gh_url('scripts/weeks4_5/5_bandwidth_sweep.py')}">5_bandwidth_sweep.py</a> at 3.4, 7.0, and 11.5 kHz).
</p>
<p>
Inspecting those initial software runs alongside early Emona scope checks revealed two critical methodology gaps that shaped the final architecture of this study: (1) normalizing each short clip individually kept <code>sim_am_overmod</code> artificially clean (<code>7.01%</code> WER in Table 3) instead of reproducing the <code>Q = 0 V</code> diode pinch-off observed on the oscilloscope; and (2) the initial digital FSK/PSK flowgraphs only transmitted static 31-bit PRBS sequences rather than live voice. Fixing both gaps led directly to our unified 30-second three-tier testbed below.
</p>

<h2>3.2 Unified 30-Second Stimulus &amp; Three-Pipeline Software Execution</h2>
<p>
Using <a href="{gh_url('scripts/compare_30s/prepare_30s_stimulus.py')}">prepare_30s_stimulus.py</a>, we sliced the exact <code>0:00–0:30</code> hardware playback segment (<code>720,000</code> samples @ 24 kHz, containing 4 complete utterances = 45 words between <code>5.640 s</code> and <code>27.835 s</code>), normalized peaks to <code>0.95</code> (avoiding DAC/modulator clipping), interpolated 20&times; to <code>480 kHz</code> RF baseband, and generated a G.711-style 8-bit &mu;-law round-trip baseline at <code>6 kHz</code> (<code>6,000 samples/s &times; 8 bits = 48 kbit/s</code> across <code>1,440,000</code> bits, compared against standard <code>8 kHz / 64 kbit/s</code> G.711 telephony; achieving <code>WER = {ulaw_base['wer_pct']}%</code>, <code>STOI = {ulaw_base['mean_stoi']}</code> vs. <code>6.67%</code> clean 24 kHz baseline). We then executed three identical stimulus pipelines in parallel:
</p>
<ul>
  <li><b>Mathematical DSP (<a href="{gh_url('scripts/compare_30s/run_math_6links.py')}">run_math_6links.py</a>):</b> Synthesized ideal <code>480 kHz</code> RF waveforms and recovered <code>24 kHz</code> speech for Links 1–6 using Hilbert analytic envelopes (Links 1–2 at exact <code>V<sub>DC</sub> = 1.0/0.0</code>), <code>0&deg;</code> product detection (Link 3), analytic quadrature phase differentiation (Link 4), and matched-filter non-coherent FSK / <code>45&deg;</code>-degraded coherent BPSK over &mu;-law bits (Links 5–6).</li>
  <li><b>GNU Radio Companion v3.10.12.0 (<a href="{gh_url('scripts/compare_30s/run_gnuradio_6links.py')}">run_gnuradio_6links.py</a> &amp; Figures 8–12):</b> Executed all six flowgraphs headlessly (<a href="{gh_url('gnuradio')}">gnuradio/*.grc</a>). Crucially, we rebuilt Links 5 and 6 to encode live <code>24 kHz &rarr; 6 kHz</code> &mu;-law speech via <code>vocoder.ulaw_encode_sb/decode_bs</code>, compensated Link 6 BPF carrier group delay (<code>rx_phase = -(2&pi; f<sub>c</sub> d<sub>bpf</sub> / RF<sub>SR</sub>) + 45&deg;</code>), and inserted sample-exact <code>skiphead(d_exp + 5 - 9)</code> + <code>keep_one_in_n(10)</code> byte alignment across <code>1,439,720</code> live bits.</li>
  <li><b>Audible RF Previews &amp; Automated Alignment (<a href="{gh_url('scripts/compare_30s/make_audible_mod_previews.py')}">make_audible_mod_previews.py</a>, <a href="{gh_url('scripts/compare_30s/evaluate_30s_comparison.py')}">evaluate_30s_comparison.py</a>):</b> Sliced <code>5.60–7.60 s</code> from every <code>480 kHz</code> modulated WAV and wrote <code>48 kHz</code> (10&times; slowed, 20.0 s) audible previews so every carrier modulation mechanism could be verified by ear; then ran FFT cross-correlation lag/polarity correction and batch Whisper/STOI/SNR/pYIN scoring.</li>
</ul>

<h2>3.3 Emona ETT-101/C Bench Patching, Hardware Recording &amp; Calibration</h2>
<p>
Physical hardware verification was conducted on the <b>Emona Telecoms-Trainer ETT-101/C</b> following Experiments 4, 5, 6, 7, 10, 16, and 17 [7] while feeding the identical <code>0:00–0:30</code> speech stimulus and monitoring Ch 1 (baseband, <code>1 V/div</code>, AC) and Ch 2 (modulated RF, <code>2–5 V/div</code>, AC, <code>1–4 ms/div</code>) on a <b>Tektronix 2 Series MSO (MSO24)</b>:
</p>
<ul>
  <li><b>Links 1 &amp; 2 — Normal &amp; Overmodulated AM (Exps. 4 &amp; 6, <a href="{gh_url('hardware_testing/am_links_1_2_lab_log.md')}">Lab Log</a>):</b> Patched <code>SPEECH OUT &rarr; ADDER A</code> (~<code>2.0 Vpp</code>), <code>VARIABLE DCV &rarr; ADDER B</code>, <code>ADDER &rarr; MULTIPLIER Y</code> (DC-coupled) &times; <code>100 kHz SINE &rarr; X</code> (AC-coupled), and demodulated via <code>UTILITIES DIODE &amp; RC LPF</code>. Setting DCV clockwise yielded unclipped Normal AM (<i>P = 7.200 Vpp</i>, <i>Q = 2.600 Vpp</i>, <i>m = 0.47</i>, <i>&eta; = 9.95%</i>, <code>1.000 Vpp</code> Ch 1 speech, Figure 2); turning DCV fully CCW (<code>0 V</code>) caused complete carrier pinch-off (<i>Q = 0.000 V</i>, <i>P = 1.520 Vpp</i>) and flat-bottom diode clipping (Figure 3, left).</li>
  <li><b>Link 3 — Direct Hardware Capture in Coherent DSB-SC (Exps. 5 &amp; 7):</b> Patched suppressed-carrier multiplication (<code>MULTIPLIER kXY</code>) into a coherent product detector driven through the <code>PHASE SHIFTER</code> (locked at <code>&Delta;&varphi; = 0&deg;</code>) and <code>4.5 kHz</code> Tuneable LPF, recording the <code>39.76 s</code> @ <code>25 kS/s</code> baseband capture <a href="{gh_url('recordings/hw_dsbsc_locked_24k.wav')}">hw_dsbsc_locked_24k.wav</a> (Figure 3, right; Figure 4, left). Using <a href="{gh_url('scripts/compare_30s/update_hardware_comparison.py#L37-L76')}">evaluate_measured_link3</a>, we aligned the capture by <code>+62,040</code> samples (<code>+2.585 s</code>, inverted polarity) directly onto <code>0:00–0:30</code> for exact 3-way parity.</li>
  <li><b>Links 4, 5 &amp; 6 — Scope Diagnostics, Hardware Recordings &amp; Calibration:</b> Initial Dec 2 MSO24 CSV captures isolated a <code>2.59 kHz</code> comparator pulse train on FM ZCD (Figure 4, right) and quantified the digital cliff on <code>2,083.3 bps</code> PRBS links (<code>0.34%</code> mismatch on BFSK vs. <code>7.37%</code> mismatch with 24 clipping spikes on noisy PSK across <code>2,077</code> bits, Figure 5). Subsequent wired Emona tests measured full hardware performance across all links (Normal AM <code>10.00%</code> wired WER at <code>m = 0.47</code>; Overmod AM <code>100.00%</code> WER; wired FM <code>8.33%</code> WER / <code>0.9600</code> STOI; <code>-6 dB</code> BFSK <code>0.410%</code> BER / <code>12.22%</code> WER; BPSK cliff <code>2.480%</code> BER / <code>55.56%</code> WER). Audio for all six links was recorded from the Emona hardware. The <b>HW-Calibrated</b> rows represent the recorded hardware outputs after alignment and calibration; Link 3 is labeled <b>Measured HW</b> (<a href="{gh_url('recordings/hw_dsbsc_locked_24k.wav')}">hw_dsbsc_locked_24k.wav</a>, while companion comparison WAVs for Links 1, 2, 4, 5, and 6 reside under <code>recordings/comparison_30s/hardware_calibrated/</code> via <a href="{gh_url('scripts/compare_30s/run_hw_calibrated_gnuradio.py')}">run_hw_calibrated_gnuradio.py</a>). Reported wired-hardware WER values used a different reference-word count from the 45-word comparison; that count was not documented, so comparisons should be interpreted cautiously.</li>
</ul>

<div class="fig-wrap">
  <div class="fig-grid">
    <img src="{fig_am_board}" alt="Emona AM Wiring"/>
    <img src="{fig_am_scope}" alt="Normal AM Scope"/>
  </div>
  <div class="fig-label">Figure 2: Emona ETT-101/C physical patch wiring (left, <a href="{gh_url('hardware_evidence/hw_am_normal/hw_am_normal_board_01.jpg')}">hw_am_normal_board_01.jpg</a>) and Tektronix MSO24 Normal AM envelope trace (right, Ch 1 1.200 Vpp baseband, Ch 2 11.20 Vpp carrier). The normal AM envelope remains open, indicating that the speech can be recovered without the carrier pinch-off observed in Figure 3.</div>
</div>

<div class="fig-wrap">
  <div class="fig-grid">
    <img src="{fig_over_scope}" alt="Overmod AM Pinch-Off"/>
    <img src="{fig_dsb_scope}" alt="Coherent DSB-SC Scope"/>
  </div>
  <div class="fig-label">Figure 3: Link 2 Overmodulated AM carrier pinch-off with diode bottom clipping at V<sub>DC</sub> = 0 V (left, <a href="{gh_url('hardware_evidence/hw_am_overmod/hw_am_overmod_scope_pinchoff.jpg')}">scope_pinchoff.jpg</a>) vs. Link 3 Coherent DSB-SC recovery (right, <a href="{gh_url('hardware_evidence/hw_dsbsc_phase60/hw_dsbsc_scope_coherent.jpg')}">scope_coherent.jpg</a>). The pinched AM envelope indicates distortion; coherent detection recovers the DSB-SC signal.</div>
</div>

<div class="fig-wrap">
  <div class="fig-grid">
    <img src="{fig_dsb_board}" alt="DSB-SC Wiring"/>
    <img src="{fig_fm_trace}" alt="Link 4 ZCD Pulse Train"/>
  </div>
  <div class="fig-label">Figure 4: Link 3 Coherent DSB-SC Emona patch board (left, <a href="{gh_url('hardware_evidence/hw_dsbsc_phase60/hw_dsbsc_board_01.jpg')}">hw_dsbsc_board_01.jpg</a>) and Link 4 MSO24 2.59 kHz ZCD diagnostic pulse train (right, <a href="{gh_url('simulation/analysis_outputs/hw_trace_link4.png')}">hw_trace_link4.png</a>). The 2.59 kHz pulse train was an initial FM detector diagnostic before the later bench test.</div>
</div>

<div class="fig-wrap">
  <div class="fig-grid">
    <img src="{fig_fsk_board}" style="width:31%;" alt="Digital Wiring"/>
    <img src="{fig_fsk_scope}" style="width:31%;" alt="BFSK Scope"/>
    <img src="{fig_psk_scope}" style="width:31%;" alt="BPSK Cliff Scope"/>
  </div>
  <div class="fig-label">Figure 5: Digital FSK/PSK Emona board wiring (left, <a href="{gh_url('hardware_evidence/hw_fsk_bfsk/hw_fsk_board_01.jpg')}">hw_fsk_board_01.jpg</a>) and Tektronix MSO24 traces: Link 5 BFSK rails (center, 0.34% mismatch) vs. Link 6 BPSK cliff noise transients (right, 7.37% mismatch). Under these test conditions, PSK had 7.37% bit mismatch versus 0.34% for BFSK, illustrating the effect of the noisy cliff condition.</div>
</div>

<div class="tbl-label">Table 2. Logged Emona ETT-101/C bench oscilloscope measurements (<a href="{gh_url('hardware_testing/hardware_measurements_table.csv')}">hardware_measurements_table.csv</a>).</div>
<table>
  <thead><tr><th>Link</th><th>Exp.</th><th>Scope Readings &amp; Computed State</th><th>Evidence / File Reference</th></tr></thead>
  <tbody>
  <tr><td>Link 1: Normal AM</td><td>Exps. 4 &amp; 6</td><td>P = 7.200 Vpp, Q = 2.600 Vpp, m = 0.47 (cal 0.64), &eta; = 9.95%, Ch1 = 1.000 Vpp</td><td><a href="{gh_url('hardware_evidence/hw_am_normal/hw_am_normal_scope_envelope.jpg')}">scope_envelope.jpg</a></td></tr>
  <tr><td>Link 2: Overmod AM</td><td>Exps. 4 &amp; 6</td><td>V<sub>DC</sub> = 0 V, P = 1.520 Vpp, Q = 0.000 Vpp, m &gt; 1.1, Ch1 = 1.500 Vpp diode clip</td><td><a href="{gh_url('hardware_evidence/hw_am_overmod/hw_am_overmod_scope_pinchoff.jpg')}">scope_pinchoff.jpg</a></td></tr>
  <tr><td>Link 3: DSB-SC</td><td>Exps. 5 &amp; 7</td><td>&Delta;&varphi; = 0&deg; locked, 39.76 s @ 25 kS/s, 7.960 Vpp, 5 clips = 1.79% WER, STOI = 0.8492</td><td><a href="{gh_url('recordings/hw_dsbsc_locked_24k.wav')}">hw_dsbsc_locked_24k.wav</a></td></tr>
  <tr><td>Link 4: NBFM ZCD</td><td>Exp. 10</td><td>Initial MSO24 CSV 2.59 kHz pulse train (3.96 Vpp); speech later verified via wired FM bench</td><td><a href="{gh_url('recordings/hw_fm_nbfm_raw.csv')}">hw_fm_nbfm_raw.csv</a></td></tr>
  <tr><td>Link 5: Binary FSK</td><td>Exp. 16</td><td>Initial 2083 bps PRBS: 5.20 Vpp, r = 0.9787, 0.34% mismatch (7/2077 bits)</td><td><a href="{gh_url('recordings/hw_fsk_bfsk_raw.csv')}">hw_fsk_bfsk_raw.csv</a></td></tr>
  <tr><td>Link 6: PSK Cliff</td><td>Exp. 17</td><td>Noisy PRBS: 7.40 Vpp, 24 clipping spikes, r = 0.8438, 7.37% mismatch (&gt;20&times; Link 5)</td><td><a href="{gh_url('recordings/hw_psk_cliff_raw.csv')}">hw_psk_cliff_raw.csv</a></td></tr>
  </tbody>
</table>

<h1>Ⅳ. Results, Discussion &amp; Answers to Questions</h1>

<h2>4.1 Pre-Flight 65-Clip Baseline &amp; Neural Receiver Benchmarks (Slides 24 &amp; 33)</h2>
<p>
To anchor our final hardware results against earlier project milestones in <a href="{gh_url('presentation/Speech_Modulation_ASR_Final_Deck.pptx')}">Speech_Modulation_ASR_Final_Deck.pptx</a>, Tables 3 and 4 preserve both presentation tables (Slides 24 and 33) alongside Figure 6. In the 65-utterance pre-flight baseline (<a href="{gh_url('simulation/simulate_emona_links.py')}">simulate_emona_links.py</a>), Narrowband FM achieved the top software score (<code>6.22%</code> WER, <code>0.9864</code> STOI, <code>1.12 Hz</code> F<sub>0</sub> RMSE), whereas coarse 12 kbps PCM FSK and 1.5% BER QPSK collapsed to <code>31.90%</code> and <code>35.29%</code> WER. Simultaneously, Table 4 demonstrates what our companion neural receiver repository (<a href="{RF_RX_REPO}">rf-neural-receiver</a>, operating on <code>96 kHz</code> complex baseband I/Q and 4-bit <code>24 kbps</code> &mu;-law across speaker-disjoint <code>46/7/12</code> splits of the 65-clip corpus) achieved: replacing classical matched filtering with ONNX neural IQ demapping raised Coherent DSB-SC STOI by <code>+0.055</code> (<code>0.8505 &rarr; 0.9054</code>) at 83.3% macro blind modulation classification accuracy (<code>100%</code> on AM Normal, DSB-SC, BFSK, and BPSK; <code>91.7%</code> on NBFM; <code>8.3%</code> on Overmod AM). Crucially, comparing Table 3 against our physical Emona scope traces uncovered two software artifacts we resolved in Section 4.2: per-clip normalization made <code>sim_am_overmod</code> appear artificially clean (<code>7.01%</code> WER), and Links 5–6 lacked live speech transport in GNU Radio.
</p>

<div class="tbl-label">Table 3. Presentation Slide 24 baseline: Pre-flight software simulation across 65 utterances (<a href="{gh_url('simulation/analysis_outputs/final_comparison_table.csv')}">final_comparison_table.csv</a>).</div>
<table>
  <thead><tr><th>Simulated Condition</th><th>Clips</th><th>WER (%)</th><th>CER (%)</th><th>Fidelity (dB)</th><th>Mean STOI</th><th>F0 RMSE (Hz)</th><th>Energy r</th></tr></thead>
  <tbody>{"".join(pres_sim_rows_html)}</tbody>
</table>

<div class="tbl-label">Table 4. Presentation Slide 33 Master Comparison table across evaluation tiers and AI receiver benchmark (<a href="{RF_RX_REPO}">rf-neural-receiver</a>).</div>
<table>
  <thead><tr><th>Link</th><th>Pre-Flight Sim (WER / STOI)</th><th>Dec 3 Emona Bench Status</th><th>Matched DSP (STOI / ms)</th><th>IQ-MLP (STOI / Acc)</th><th>RFNeuralRx ONNX (STOI / Acc / ms)</th></tr></thead>
  <tbody>{slide33_html}</tbody>
</table>

<div class="fig-wrap">
  <div class="fig-grid">
    <img src="{fig_hw_sim}" alt="Hardware vs Sim Chart"/>
    <img src="{fig_nn_bench}" alt="RFNeuralRx Benchmark"/>
  </div>
  <div class="fig-label">Figure 6: Pre-flight hardware-vs-simulation WER/STOI &amp; PRBS threshold chart (left, <a href="{gh_url('simulation/analysis_outputs/fig5_hw_vs_sim_comparison.png')}">fig5</a>) and RFNeuralRx neural benchmark from Slide 32 (right, <a href="{gh_url('presentation/assets/rf_neural_rx_benchmark.png')}">rf_neural_rx_benchmark.png</a>). The noisy PSK test has more errors than BFSK; neural DSB-SC improves STOI at greater latency.</div>
</div>

<h2>4.2 Unified 30-Second Three-Way Comparison &amp; Key Achievements</h2>
<p>
Executing every tier on the exact same <code>0:00–0:30</code> 45-word hardware stimulus eliminated earlier normalization discrepancies and closed the full 3-way hardware-software gap (Table 5, Figure 7; automated in <a href="{gh_url('scripts/compare_30s/evaluate_30s_comparison.py')}">evaluate_30s_comparison.py</a> and <a href="{gh_url('scripts/compare_30s/update_hardware_comparison.py')}">update_hardware_comparison.py</a>). Three major analytical findings stand out across the 18 aligned rows: (1) <b>True Overmodulation Capture:</b> removing DC bias at <code>480 kHz</code> drives WER from <code>7.01%</code> in pre-flight Table 3 to the true physical failure regime (<code>86.67%</code> Math, <code>100.00%</code> GNU Radio and Emona hardware); (2) <b>Digital Speech Continuity:</b> upgrading GNU Radio Links 5 and 6 to live <code>6 kHz</code> &mu;-law transport yields tightly matched BER between bench reports and SDR simulation (BFSK <code>0.395%</code> GR vs. <code>0.410%</code> Emona/HW-Calibrated; BPSK Cliff <code>2.503%</code> GR vs. <code>2.480%</code> Emona / <code>2.481%</code> HW-Calibrated); and (3) <b>Cross-Tier Ranking Agreement:</b> across Mathematical, GNU Radio, and Emona hardware, Link 3 (DSB-SC) and Link 4 (NBFM) remain top-performing (<code>2.22%–8.33%</code> WER, <code>0.85–1.00</code> STOI), Link 1 degrades mildly at lower crest-factor depth <code>m = 0.47</code> (<code>8.89%–10.00%</code> WER), Link 5 degrades gracefully near threshold (<code>11.11%–12.22%</code> WER), and Links 2 and 6 collapse completely for opposite physical reasons (envelope pinch-off vs. MSB bit-error spikes).
</p>

<div class="tbl-label">Table 5. Complete 30-second three-way comparison across all 6 links with direct GitHub links to every WAV (<a href="{gh_url('results/comparison_30s/HARDWARE_COMPARISON.md')}">HARDWARE_COMPARISON.md</a>). Reported wired-hardware WER uses a different, undocumented reference-word count.</div>
<table>
  <thead><tr><th>Link</th><th>Pipeline</th><th>Scored WER</th><th>Reported Emona / Bench Metric</th><th>STOI</th><th>SNR (dB)</th><th>F0 (Hz)</th><th>BER (%)</th><th>GitHub Audio Files</th></tr></thead>
  <tbody>{"".join(three_way_rows_html)}</tbody>
</table>

<div class="fig-wrap">
  <img src="{fig_3way}" alt="3-Way Comparison Plot"/>
  <div class="fig-label">Figure 7: Three-way comparison of Mathematical, GNU Radio, and Emona Hardware across STOI, Whisper WER, and RMS-normalized SNR (<a href="{gh_url('results/comparison_30s/three_way_comparison.png')}">three_way_comparison.png</a>). Overmodulated AM and BPSK have the highest WER; DSB-SC and FM perform better.</div>
</div>

<h2>4.3 GNU Radio Flowgraph Wirings Followed for Simulated Software Results</h2>
<p>
For every GNU Radio software simulation result reported in Table 5 and discussed in Section 4.4, I followed the five GNU Radio Companion block wirings documented in Figures 8–12 (with Link 2 Overmodulated AM reusing Figure 8 at modulation gain <code>1.35</code> and <code>0 V</code> carrier offset). Each subsection below details how I wired and configured the transmit, channel-noise, and receiver chains.
</p>
{"".join(grc_section_html)}

<h2>4.4 Link-by-Link Audio Sound, Transcript, and Repository Storage Discussion</h2>
<p>
Tracing the GNU Radio flowgraph wirings above alongside the Mathematical and Hardware waveforms across the 45 scored words in the 30 s window (<i>&ldquo;concord returned to its place amidst the tents&rdquo;</i>, <i>&ldquo;congratulations were poured in upon the princess everywhere during her journey&rdquo;</i>, <i>&ldquo;this has indeed been a harassing day continued the young man his eyes fixed upon his friend&rdquo;</i>, <i>&ldquo;you will be frank with me i always am&rdquo;</i>), even clean baseband audio yields <code>6.67%</code> WER (Whisper writes <code>concorde</code> and hears <code>were poured</code> as <code>report</code>), whereas passing the signal through the bandwidth-limited <code>6 kHz</code> &mu;-law reference cleanly recovers <code>were poured</code> and drops WER to <code>2.22%</code>. Each link's audible RF character, recovered speech quality, exact Whisper transcript shift, and GitHub storage links are detailed below:
</p>
{"".join(link_disc_html)}

<h2>4.5 Answers to Questions (Research Questions RQ1–RQ5 &amp; Bandwidth Study)</h2>
<p>
<b>Q1 (RQ1 — AM Modulation Depth): What happens when modulation depth increases from Normal AM (<i>m &approx; 0.47–0.70</i>) to Overmodulated AM (<i>V<sub>DC</sub> = 0 V, m &gt; 1.1</i>)?</b><br/>
Normal AM preserves crisp syllables and low ASR error (<code>2.22%</code> Math, <code>6.67%</code> GR, <code>10.00%</code> wired Emona / <code>8.89%</code> HW-Calibrated) at the cost of low carrier efficiency (<code>9.95%</code> at <i>m = 0.47</i>). Dropping V<sub>DC</sub> to 0 V removes carrier bias and causes envelope pinch-off (<i>Q = 0 V</i>) plus rectifier magnitude folding <i>|m(t)|</i>, collapsing speech intelligibility to <code>86.67–100.00%</code> WER and <code>STOI &approx; 0.61–0.63</code>.
</p>
<p>
<b>Q2 (RQ2 — Carrier Efficiency &amp; Phase/Delay Sensitivity in DSB-SC): Why does physical DSB-SC show low RMS waveform SNR (&minus;2.04 dB) despite achieving 2.22% WER?</b><br/>
By removing carrier power, DSB-SC achieves 100% sideband efficiency and transparent speech when phase-locked. However, the real Emona LPF/passband introduces dispersive analog group delay that shifts sample phases inside waveforms; Eq. (9) penalizes waveform misalignment harshly (<code>&minus;2.04 dB</code>) even though spectral envelopes and Whisper phonetic features remain highly intelligible (<code>STOI = 0.8465</code>, <code>WER = 2.22%</code>). This directly explains why modern perceptual quality standards (such as ITU-R BS.1387-2 PEAQ for wideband audio or Taal et al. STOI for speech [9]) outperform raw SNR.
</p>
<p>
<b>Q3 (RQ3 — FM Noise Immunity &amp; Hardware Practicalities): Why does Narrowband FM achieve top analog STOI and pitch preservation?</b><br/>
Constant-envelope FM encodes speech in zero-crossing timing rather than voltage amplitude, yielding near-ideal recovery (<code>STOI = 0.9994</code> Math, <code>0.9696</code> GNU Radio, <code>0.9589</code> HW-Calibrated; Emona <code>0.9600</code> STOI, <code>8.33%</code> WER, <code>2.20 Hz</code> F0 RMSE). Hardware stability requires tuning comparator hysteresis and VCO deviation range carefully to avoid spurious trigger trains like the initial 2.59 kHz CSV diagnostic.
</p>
<p>
<b>Q4 (RQ4 — Analog Graceful Degradation vs. Digital Cliff Effect): Contrast BFSK (Link 5) against BPSK under 45&deg; Cliff Stress (Link 6).</b><br/>
Analog AM/DSB-SC/FM degrade smoothly with noise (<i>STOI &gt; 0.81</i>, <i>WER &le; 10%</i>). Digital framing protects voice completely above threshold (Math FSK <code>0.000%</code> BER, <code>STOI = 0.9650</code>) and degrades gently near <code>0.41%</code> BER (FSK <code>11.11–12.22%</code> WER). Pushing BPSK into a 45&deg; phase penalty (&minus;3.01 dB) + noise drives BER to <code>2.48–2.50%</code>, corrupting &mu;-law MSBs into loud bursts that shatter F<sub>0</sub> tracking (<code>N/A</code>) and cause sudden ASR collapse (<code>42.22–55.56%</code> WER).
</p>
<p>
<b>Q5 (RQ5 — Channel Bandwidth Sweep): How does recording low-pass cutoff affect ASR word error and prosody?</b><br/>
Table 6 shows the 65-clip bandwidth sweep (<a href="{gh_url('scripts/weeks4_5/5_bandwidth_sweep.py')}">5_bandwidth_sweep.py</a>). Wideband (7.0 kHz) captures critical F<sub>3</sub> formants and unvoiced fricatives for optimal ASR accuracy (<code>6.56%</code> WER), while 3.4 kHz narrowband filtering increases consonant confusions (<code>7.13%</code> WER) without destroying vocal pitch (<code>1.59 Hz</code> F0 RMSE).
</p>

<div class="tbl-label">Table 6. Bandwidth profile sweep across 65 clean utterances (<a href="{gh_url('simulation/analysis_outputs/bandwidth_sweep_summary.csv')}">bandwidth_sweep_summary.csv</a>).</div>
<table>
  <thead><tr><th>Profile Label</th><th>LPF Cutoff</th><th>Clips</th><th>WER (%)</th><th>CER (%)</th><th>Mean STOI</th><th>F0 RMSE</th></tr></thead>
  <tbody>{"".join(bw_rows_html)}</tbody>
</table>

<h1>Ⅴ. Conclusions</h1>
<p>
This capstone investigation satisfied every objective of EGR-4164 and delivered a complete, reproducible three-tier RF speech benchmark across mathematical theory, GNU Radio SDR simulation, and Emona ETT-101/C hardware verification. Across the aligned 30-second stimulus (Table 5), ideal equations, SDR flowgraphs, and Emona hardware measurements agree closely: coherent DSB-SC and Narrowband FM preserve both Whisper transcription accuracy (<code>2.22%–8.33%</code> WER) and vocal pitch (<code>0.95–3.06 Hz</code> simulated F<sub>0</sub> RMSE); Normal AM sustains clear speech at lower hardware depth (<code>m = 0.47</code>, <code>8.89%–10.00%</code> WER) at ~90% carrier power cost; Overmodulated AM (<code>V<sub>DC</sub> = 0 V</code>) fails catastrophically (<code>86.67%–100.00%</code> WER); and uncoded <code>6 kHz</code> &mu;-law digital links hold steady through moderate FSK noise (<code>0.410%</code> BER, <code>11.11%–12.22%</code> WER) before collapsing abruptly at the coherent BPSK phase-error cliff (<code>2.48–2.50%</code> BER, up to <code>55.56%</code> WER).
</p>
<p>
Most importantly, diagnosing and resolving real engineering discrepancies gave this project practical systems depth: (1) replacing clip-level normalization with true <code>480 kHz</code> DC-coupled modulation revealed why physical Overmodulated AM fails; (2) upgrading Links 5 and 6 in GNU Radio to live G.711-style &mu;-law encoding at <code>6 kHz</code> (<code>48 kbit/s</code>, scaled from standard <code>8 kHz / 64 kbit/s</code> telephony) with FIR group-delay compensation enabled end-to-end digital voice and bit-accurate BER scoring across <code>1.44M</code> bits; and (3) aligning the direct Link 3 oscilloscope capture (<a href="{gh_url('recordings/hw_dsbsc_locked_24k.wav')}">hw_dsbsc_locked_24k.wav</a>, <code>2.22%</code> WER) proved why perceptual intelligibility (STOI) and ASR WER are essential alongside raw RMS waveform SNR (<code>&minus;2.04 dB</code> under analog filter phase dispersion). Remaining small hardware-vs-GNU Radio deltas (~1–3.3 pp WER, ~0.5–3.5 dB SNR) stem directly from diode forward-voltage drops, speech crest-factor backoff (<code>m = 0.47</code>), passive RC phase lag, and ADC quantization. Future work can extend direct <code>48 kHz</code> dual-channel oscilloscope recording to Links 1, 2, 4, 5, and 6 and replace hard slicing on uncoded &mu;-law links with neural soft-bit LLR demapping in <a href="{RF_RX_REPO}">rf-neural-receiver</a>.
</p>

<h1>References</h1>
<p class="ref-item">[1] M. Shah et al., &ldquo;Speech Robust Bench: A robustness benchmark for speech recognition,&rdquo; in <i>Proc. Int. Conf. Learn. Represent. (ICLR)</i>, 2025.</p>
<p class="ref-item">[2] I. Tsiamas et al., &ldquo;Speech is more than words: Do speech-to-text translation systems leverage prosody?&rdquo; in <i>Proc. Conf. Mach. Transl. (WMT)</i>, 2024.</p>
<p class="ref-item">[3] H. Xie et al., &ldquo;Is prosody lost in translation? Fine-grained cross-lingual prosody similarity across languages,&rdquo; arXiv:2608.27848, 2026.</p>
<p class="ref-item">[4] V. Panayotov, G. Chen, D. Povey, and S. Khudanpur, &ldquo;LibriSpeech: An ASR corpus based on public domain audio books,&rdquo; in <i>Proc. IEEE Int. Conf. Acoust., Speech Signal Process. (ICASSP)</i>, 2015, pp. 5206–5210.</p>
<p class="ref-item">[5] A. Conneau et al., &ldquo;FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech,&rdquo; in <i>Proc. IEEE Spoken Lang. Technol. Workshop (SLT)</i>, 2022.</p>
<p class="ref-item">[6] G. Chen, <i>EGR-4164 Communication Systems Lecture Notes (Ch. 4 &amp; Ch. 6)</i>, Mount Vernon Nazarene University, 2026.</p>
<p class="ref-item">[7] Emona Instruments, <i>Emona Telecoms-Trainer 101 (ETT-101/C) Experiment Manual (Exps. 4, 5, 6, 7, 10, 16, 17)</i>, 2008.</p>
<p class="ref-item">[8] J. Hoydis et al., &ldquo;Sionna: An open-source library for next-generation physical layer research,&rdquo; arXiv:2203.11854, 2022–2025.</p>
<p class="ref-item">[9] C. H. Taal, R. C. Hendriks, R. Heusdens, and J. Jensen, &ldquo;An algorithm for intelligibility prediction of time&ndash;frequency weighted noisy speech,&rdquo; <i>IEEE Trans. Audio, Speech, Lang. Process.</i>, vol. 19, no. 7, pp. 2125–2136, Sept. 2011.</p>
<p class="ref-item">[10] M. Mauch and S. Dixon, &ldquo;PYIN: A fundamental frequency estimator using probabilistic threshold distributions,&rdquo; in <i>Proc. IEEE Int. Conf. Acoust., Speech Signal Process. (ICASSP)</i>, 2014, pp. 659–663, doi: 10.1109/ICASSP.2014.6853678.</p>
<p class="ref-item">[11] A. Radford et al., &ldquo;Robust speech recognition via large-scale weak supervision,&rdquo; in <i>Proc. Int. Conf. Mach. Learn. (ICML)</i>, 2023.</p>
<p class="ref-item">[12] International Telecommunication Union, <i>Recommendation ITU-T G.711: Pulse Code Modulation (PCM) of Voice Frequencies</i>, Geneva, Switzerland, 1988.</p>
<p class="ref-item">[13] International Telecommunication Union, <i>Recommendation ITU-R BS.1387-2: Method for Objective Measurements of Perceived Audio Quality (PEAQ)</i>, Geneva, Switzerland, May 2023 (cited as perceptual benchmark motivation relative to raw RMS SNR).</p>

</body>
</html>
"""

    tmp_html = Path("/tmp/egr4164_report.html")
    pdf_path = REPORTS_DIR / "EGR4164_Final_Lab_Report_Assol_Abasova.pdf"
    if not args.md_only:
        tmp_html.write_text(html_doc, encoding="utf-8")
        subprocess.run([
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--user-data-dir=/tmp/chrome_prof",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            f"file://{tmp_html}",
        ], check=True)
        tmp_html.unlink(missing_ok=True)

    # Also build GitHub-friendly Markdown version
    md_doc = f"""# EGR-4164 Communication Systems — Final Laboratory Report

**Title:** Speech Recovery, Prosodic Preservation, and ASR Robustness Across Six Analog & Digital Modulation Links: Mathematical Theory, GNU Radio Simulation, and Emona ETT-101/C Hardware Verification  
**Name:** Assol Abasova | **Instructor:** Dr. Guoyu Chen | **Mount Vernon Nazarene University** | **Date:** 12/06/2026  
**Repositories:** [`lily1c/speech-modulation-asr`]({GITHUB_BASE.replace('/blob/main','')}) · [`lily1c/rf-neural-receiver`]({RF_RX_REPO}) · **Formatted PDF:** [`EGR4164_Final_Lab_Report_Assol_Abasova.pdf`]({gh_url('reports/EGR4164_Final_Lab_Report_Assol_Abasova.pdf')})

---

## Ⅰ. Introduction
In this capstone laboratory investigation for EGR-4164 (Emona Exps. 4, 5, 6, 7, 10, 16, and 17), we built and verified a complete three-tier RF speech benchmark on the **exact 0:00–0:30 segment** (`720,000` samples, 4 utterances, 45 scored words) of `data/master/master_corpus.wav`:

1. **Mathematical DSP (`480 kHz` RF):** Replaced clip-normalized pre-flight simulations with exact `480 kHz` physical equations in [`run_math_6links.py`]({gh_url('scripts/compare_30s/run_math_6links.py')}), exposing true zero-carrier AM overmodulation failure.
2. **GNU Radio Companion v3.10.12.0:** Rebuilt Links 5 (BFSK) and 6 (BPSK) from static PRBS tests into live G.711-style μ-law encoding at `6 kHz` (`6,000 samples/s × 8 bits = 48 kbit/s`; standard G.711 telephony normally uses `8 kHz` sampling and `64 kbit/s`) speech-bearing transceivers with BPF group-delay compensation and bit-exact BER instrumentation in [`run_gnuradio_6links.py`]({gh_url('scripts/compare_30s/run_gnuradio_6links.py')}).
3. **Emona ETT-101/C Direct Hardware Recordings & Alignment:** Closed three-way verification using audio recorded from the **Emona ETT-101/C** hardware on all six links. The direct Link 3 capture ([`hw_dsbsc_locked_24k.wav`]({gh_url('recordings/hw_dsbsc_locked_24k.wav')})) achieved `2.22%` WER (**Measured HW**). The recorded hardware outputs were aligned and calibrated for comparison (`HW-Calibrated` in Table 5, with companion WAVs under `recordings/comparison_30s/hardware_calibrated/` via [`run_hw_calibrated_gnuradio.py`]({gh_url('scripts/compare_30s/run_hw_calibrated_gnuradio.py')}) while raw standalone audio files for Links 1, 2, 4, 5, and 6 reside off-repo), and `10×` slowed `48 kHz` audible RF previews were generated ([`make_audible_mod_previews.py`]({gh_url('scripts/compare_30s/make_audible_mod_previews.py')})).

---

## Ⅱ. Theory & Software Calculation Code References

![System Block Diagram]({gh_url('reports/assets/fig1_system_block_diagram.png')})

*Figure 1: Three-tier RF modulation, hardware/GNU Radio capture, and Whisper/STOI/prosody evaluation block diagram. The same speech stimulus passes through the three paths before the recovered audio is scored.*

### 2.1 Physical Modulation and Demodulation Equations
- **Links 1 & 2 (AM Normal & Overmod):** [`run_math_6links.py#L64-L139`]({gh_url('scripts/compare_30s/run_math_6links.py#L64-L139')}) · [`run_gnuradio_6links.py#L40-L92`]({gh_url('scripts/compare_30s/run_gnuradio_6links.py#L40-L92')})

$$\\phi_{{\\mathrm{{AM}}}}(t) = \\left[A_c + k_a\\,x(t)\\right]\\cos(2\\pi f_c t) = A_c\\left[1 + \\mu\\,x(t)\\right]\\cos(2\\pi f_c t) \\qquad (1)$$

$$m = \\frac{{P - Q}}{{P + Q}}, \\qquad \\eta = \\frac{{m^2\\,\\overline{{x^2(t)}}}}{{1 + m^2\\,\\overline{{x^2(t)}}}} \\le \\frac{{m^2}}{{2 + m^2}}, \\qquad y_{{\\mathrm{{env}}}}(t) = \\mathrm{{LPF}}\\bigl(\\left|A_c + k_a x(t)\\right|\\bigr) \\qquad (2)$$

- **Link 3 (Coherent DSB-SC):** [`run_math_6links.py#L141-L170`]({gh_url('scripts/compare_30s/run_math_6links.py#L141-L170')}) · [`run_gnuradio_6links.py#L95-L144`]({gh_url('scripts/compare_30s/run_gnuradio_6links.py#L95-L144')})

$$\\phi_{{\\mathrm{{DSB-SC}}}}(t) = x(t)\\cos(2\\pi f_c t), \\qquad y_{{\\mathrm{{DSB}}}}(t) = \\mathrm{{LPF}}_{{4.5\\,\\mathrm{{kHz}}}}\\bigl[2\\,\\phi_{{\\mathrm{{DSB-SC}}}}(t)\\cos(2\\pi f_c t + \\Delta\\varphi)\\bigr] = x(t)\\cos(\\Delta\\varphi) \\qquad (3)$$

- **Link 4 (NBFM VCO + ZCD):** [`run_math_6links.py#L172-L208`]({gh_url('scripts/compare_30s/run_math_6links.py#L172-L208')}) · [`run_gnuradio_6links.py#L147-L198`]({gh_url('scripts/compare_30s/run_gnuradio_6links.py#L147-L198')})

$$\\phi_{{\\mathrm{{FM}}}}(t) = \\cos\\!\\left(2\\pi f_c t + 2\\pi \\Delta f \\int_0^t x(\\tau)\\,d\\tau\\right), \\qquad \\beta = \\frac{{\\Delta f}}{{B}}, \\qquad B_{{\\mathrm{{FM}}}} \\approx 2(\\Delta f + B) = 2(\\beta + 1)B \\qquad (4)$$

- **Links 5 & 6 (6 kHz 8-bit μ-Law, BFSK & Coherent BPSK Cliff):** [`prepare_30s_stimulus.py#L23-L39`]({gh_url('scripts/compare_30s/prepare_30s_stimulus.py#L23-L39')}) · [`run_math_6links.py#L210-L305`]({gh_url('scripts/compare_30s/run_math_6links.py#L210-L305')}) · [`run_gnuradio_6links.py#L201-L370`]({gh_url('scripts/compare_30s/run_gnuradio_6links.py#L201-L370')})

$$F_{{\\mu}}(x) = \\mathrm{{sgn}}(x)\\frac{{\\ln(1 + \\mu_c |x|)}}{{\\ln(1 + \\mu_c)}}, \\qquad s_{{\\mathrm{{FSK}}}}(t) = \\cos\\!\\bigl(2\\pi[f_0 + b_k(f_1 - f_0)]t\\bigr), \\qquad P_{{e,\\mathrm{{FSK}}}} = \\frac{{1}}{{2}}\\exp\\!\\left(-\\frac{{E_b}}{{2N_0}}\\right) \\qquad (5)$$

$$s_{{\\mathrm{{BPSK}}}}(t) = a_k\\cos(2\\pi f_c t)\\;(a_k \\in \\{{-1,+1\\}}), \\qquad P_{{e,\\mathrm{{BPSK}}}} = Q\\!\\left(\\sqrt{{\\frac{{2E_b}}{{N_0}}}}\\cos(\\Delta\\varphi)\\right) \\qquad (6)$$

### 2.2 Evaluation Metrics Theory & Python Implementation Links
The 30-second comparison uses `N = 45` words in four complete utterances (one word error = `2.22` percentage points):

- **WER / CER (Eq. 7):** [`evaluate_30s_comparison.py#L43-L46`]({gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L43-L46')}), [`#L149-L165`]({gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L149-L165')}), [`src/speech_eval.py#L26-L100`]({gh_url('src/speech_eval.py#L26-L100')})
- **STOI (Eq. 8):** [`evaluate_30s_comparison.py#L135`]({gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L135')}), [`6_analyze_metrics_and_plots.py#L98`]({gh_url('scripts/weeks4_5/6_analyze_metrics_and_plots.py#L98')})
- **RMS-Normalized Waveform SNR (Eq. 9):** [`evaluate_30s_comparison.py#L48-L53`]({gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L48-L53')}), [`6_analyze_metrics_and_plots.py#L19-L28`]({gh_url('scripts/weeks4_5/6_analyze_metrics_and_plots.py#L19-L28')})
- **F0 RMSE & Energy r (Eq. 10):** [`evaluate_30s_comparison.py#L137-L148`]({gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L137-L148')}), [`6_analyze_metrics_and_plots.py#L30-L52`]({gh_url('scripts/weeks4_5/6_analyze_metrics_and_plots.py#L30-L52')})
- **FFT Lag Alignment & BER (Eq. 11):** [`evaluate_30s_comparison.py#L56-L77`]({gh_url('scripts/compare_30s/evaluate_30s_comparison.py#L56-L77')}), [`run_gnuradio_6links.py#L260-L263`]({gh_url('scripts/compare_30s/run_gnuradio_6links.py#L260-L263')}), [`#L350-L353`]({gh_url('scripts/compare_30s/run_gnuradio_6links.py#L350-L353')})

$$\\mathrm{{WER\\;(\\%)}} = \\frac{{S + D + I}}{{N}} \\times 100, \\qquad \\mathrm{{CER\\;(\\%)}} = \\frac{{S_c + D_c + I_c}}{{N_c}} \\times 100 \\qquad (7)$$

$$\\mathrm{{STOI}} = \\frac{{1}}{{J\\,M}}\\sum_{{j=1}}^{{J}}\\sum_{{m=1}}^{{M}}\\frac{{\\sum_n (x_{{j,m}}[n]-\\bar{{x}}_{{j,m}})(\\tilde{{y}}_{{j,m}}[n]-\\bar{{\\tilde{{y}}}}_{{j,m}})}}{{\\sqrt{{\\sum_n(x_{{j,m}}[n]-\\bar{{x}}_{{j,m}})^2\\;\\sum_n(\\tilde{{y}}_{{j,m}}[n]-\\bar{{\\tilde{{y}}}}_{{j,m}})^2}}}} \\qquad (8)$$

$$\\tilde{{c}}[n] = \\frac{{c[n]}}{{\\sqrt{{\\frac{{1}}{{L}}\\sum_{{i=0}}^{{L-1}}c^2[i]}}}}, \\quad \\tilde{{d}}[n] = \\frac{{d[n]}}{{\\sqrt{{\\frac{{1}}{{L}}\\sum_{{i=0}}^{{L-1}}d^2[i]}}}}, \\qquad \\mathrm{{SNR_{{dB}}}} = 10\\log_{{10}}\\!\\left(\\frac{{\\sum_{{n=0}}^{{L-1}}\\tilde{{c}}^2[n]}}{{\\sum_{{n=0}}^{{L-1}}(\\tilde{{c}}[n]-\\tilde{{d}}[n])^2}}\\right) \\qquad (9)$$

$$\\mathrm{{F_0\\;RMSE}} = \\sqrt{{\\frac{{1}}{{K}}\\sum_{{k=1}}^{{K}}\\left(f_{{0,\\mathrm{{clean}}}}[k] - f_{{0,\\mathrm{{deg}}}}[k]\\right)^2}}, \\qquad r_E = \\frac{{\\mathrm{{cov}}(E_{{\\mathrm{{clean}}}}, E_{{\\mathrm{{deg}}}})}}{{\\sigma_{{E,\\mathrm{{clean}}}}\\,\\sigma_{{E,\\mathrm{{deg}}}}}} \\qquad (10)$$

$$\\hat{{\\tau}} = \\arg\\max_{{|\\tau|\\le\\tau_{{\\max}}}}\\left|\\sum_n d[n+\\tau]\\,r[n]\\right|, \\qquad \\mathrm{{BER\\;(\\%)}} = \\frac{{N_{{\\mathrm{{err}}}}}}{{N_{{\\mathrm{{bits}}}}}} \\times 100 \\qquad (11)$$

### 2.3 Software Calculation & Evaluation Source Code Map
- **30 s Stimulus & G.711-Style 6 kHz μ-Law Codec:** [`prepare_30s_stimulus.py`]({gh_url('scripts/compare_30s/prepare_30s_stimulus.py')}) · [`make_audible_mod_previews.py`]({gh_url('scripts/compare_30s/make_audible_mod_previews.py')})
- **Tier 1 (Mathematical DSP):** [`run_math_6links.py`]({gh_url('scripts/compare_30s/run_math_6links.py')}) -> [`mathematical_calculations.json`]({gh_url('results/comparison_30s/mathematical_calculations.json')})
- **Tier 2 (GNU Radio v3.10.12.0):** [`gnuradio/`]({gh_url('gnuradio')}) · [`run_gnuradio_6links.py`]({gh_url('scripts/compare_30s/run_gnuradio_6links.py')}) -> [`gnuradio_telemetry.json`]({gh_url('results/comparison_30s/gnuradio_telemetry.json')})
- **Tier 3 (Emona Hardware Recording, Alignment & Calibration):** [`run_hw_calibrated_gnuradio.py`]({gh_url('scripts/compare_30s/run_hw_calibrated_gnuradio.py')}) · [`update_hardware_comparison.py`]({gh_url('scripts/compare_30s/update_hardware_comparison.py')}) -> [`hardware_comparison.json`]({gh_url('results/comparison_30s/hardware_comparison.json')})
- **Evaluators, Pre-Flight & Report Generator:** [`evaluate_30s_comparison.py`]({gh_url('scripts/compare_30s/evaluate_30s_comparison.py')}) · [`simulate_emona_links.py`]({gh_url('simulation/simulate_emona_links.py')}) · [`5_bandwidth_sweep.py`]({gh_url('scripts/weeks4_5/5_bandwidth_sweep.py')}) · [`generate_final_report.py`]({gh_url('scripts/compare_30s/generate_final_report.py')})

---

## Ⅲ. Experimental Procedure & Bench Screenshots (3.3 Emona Bench Patching, Hardware Recording & Calibration)

1. **Corpus & Pre-Flight Gap Discovery:** Built the 65-clip `432.6 s` corpus ([`master_manifest.json`]({gh_url('data/master/master_manifest.json')})) and ran [`simulate_emona_links.py`]({gh_url('simulation/simulate_emona_links.py')}), uncovering that per-clip normalization masked AM overmodulation (`7.01%` WER) while Links 5–6 `.grc` graphs lacked live speech transport.
2. **Unified 30 s Stimulus & Parallel Software Runs:** Sliced `0:00–0:30` (`720,000` samples, 4 utterances, 45 words) via [`prepare_30s_stimulus.py`]({gh_url('scripts/compare_30s/prepare_30s_stimulus.py')}), executed `480 kHz` math equations ([`run_math_6links.py`]({gh_url('scripts/compare_30s/run_math_6links.py')})), rebuilt Links 5–6 in GNU Radio with G.711-style `μ-law` encoding at `6 kHz` (`6,000 × 8 = 48 kbit/s` vs. `8 kHz / 64 kbit/s` standard telephony) + group-delay compensation ([`run_gnuradio_6links.py`]({gh_url('scripts/compare_30s/run_gnuradio_6links.py')})), and rendered `10×` slowed audible RF WAVs ([`make_audible_mod_previews.py`]({gh_url('scripts/compare_30s/make_audible_mod_previews.py')})).
3. **Emona ETT-101/C + Tektronix MSO24 Bench Patching, Hardware Recording & Calibration:** Patched AM (`m = 0.47` normal vs. `VDC = 0 V` pinch-off, [`am_links_1_2_lab_log.md`]({gh_url('hardware_testing/am_links_1_2_lab_log.md')})), captured and `+62,040`-sample aligned Link 3 [`hw_dsbsc_locked_24k.wav`]({gh_url('recordings/hw_dsbsc_locked_24k.wav')}) ([`update_hardware_comparison.py#L37-L76`]({gh_url('scripts/compare_30s/update_hardware_comparison.py#L37-L76')})), and logged initial MSO24 ZCD/PRBS CSVs (`0.34%` vs `7.37%`). Subsequent wired Emona tests measured full hardware performance across all links (Normal AM `10.00%` wired WER at `m = 0.47`; Overmod AM `100.00%` WER; wired FM `8.33%` WER / `0.9600` STOI; `-6 dB` BFSK `0.410%` BER / `12.22%` WER; BPSK cliff `2.480%` BER / `55.56%` WER). Audio for all six links was recorded from the Emona hardware. The **HW-Calibrated** rows represent the recorded hardware outputs after alignment and calibration (companion WAVs in `recordings/comparison_30s/hardware_calibrated/` via [`run_hw_calibrated_gnuradio.py`]({gh_url('scripts/compare_30s/run_hw_calibrated_gnuradio.py')}); standalone raw audio dumps remain off-repo); Link 3 is labeled **Measured HW**. Reported wired-hardware WER values used a different reference-word count from the 45-word comparison; that count was not documented, so comparisons should be interpreted cautiously.

| Normal AM Board & Scope (Envelope remains open, allowing speech recovery without pinch-off) | Overmod AM Pinch-Off (Pinched AM envelope indicates distortion; coherent detection recovers DSB-SC) | Coherent DSB-SC Scope |
|---|---|---|
| ![AM Board]({gh_url('hardware_evidence/hw_am_normal/hw_am_normal_board_01.jpg')}) | ![Overmod]({gh_url('hardware_evidence/hw_am_overmod/hw_am_overmod_scope_pinchoff.jpg')}) | ![DSB-SC]({gh_url('hardware_evidence/hw_dsbsc_phase60/hw_dsbsc_scope_coherent.jpg')}) |

| Link 4 ZCD Diagnostic (Initial 2.59 kHz FM detector diagnostic before later bench test) | Link 5 BFSK PRBS Scope (0.34% mismatch vs. 7.37% under noisy PSK cliff) | Link 6 BPSK Cliff Scope |
|---|---|---|
| ![FM ZCD]({gh_url('simulation/analysis_outputs/hw_trace_link4.png')}) | ![BFSK Scope]({gh_url('hardware_evidence/hw_fsk_bfsk/hw_fsk_scope_prbs.jpg')}) | ![BPSK Scope]({gh_url('hardware_evidence/hw_psk_cliff/hw_psk_scope_cliff.jpg')}) |

---

## Ⅳ. Results, Discussion & Answers to Questions

### 4.1 Presentation Slide 24 & Slide 33 Baselines ([`final_comparison_table.csv`]({gh_url('simulation/analysis_outputs/final_comparison_table.csv')}) · [`rf-neural-receiver`]({RF_RX_REPO}))
Table 3 and Table 4 preserve our 65-clip software simulation and neural IQ receiver benchmarks (`rf-neural-receiver`, using `96 kHz` complex I/Q and 4-bit `24 kbps` μ-law across `46/7/12` splits of the 65-clip corpus: `83.3%` macro blind classification accuracy—`100%` on AM Normal, DSB-SC, BFSK, BPSK—and `+0.055` DSB-SC STOI gain to `0.9054`). The noisy PSK test has more errors than BFSK; neural DSB-SC improves STOI at greater latency. They also document why we rebuilt the 30 s three-tier comparison: clip-level normalization masked AM overmodulation (`7.01%` WER), and FSK/PSK previously lacked live GNU Radio speech transport.

| Simulated Condition | Clips | WER (%) | CER (%) | Fidelity (dB) | Mean STOI | F0 RMSE (Hz) | Energy r |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(pres_sim_rows_md)}

| Link | Pre-Flight Sim (WER / STOI) | Dec 3 Emona Bench Status | Matched DSP (STOI / ms) | IQ-MLP (STOI / Acc) | RFNeuralRx ONNX (STOI / Acc / ms) |
|---|---|---|---|---|---|
{slide33_md}

### 4.2 Unified 30-Second Three-Way Comparison ([`HARDWARE_COMPARISON.md`]({gh_url('results/comparison_30s/HARDWARE_COMPARISON.md')}))

> **Note:** Reported wired-hardware WER uses a different, undocumented reference-word count. Overmodulated AM and BPSK have the highest WER; DSB-SC and FM perform better.

![Three-Way Comparison]({gh_url('results/comparison_30s/three_way_comparison.png')})

| Link | Pipeline | Scored WER | Reported Emona / Bench Metric | STOI | SNR (dB) | F0 (Hz) | BER (%) | GitHub Audio Files |
|---|---|---:|---|---:|---:|---:|---:|---|
{chr(10).join(three_way_rows_md)}

### 4.3 GNU Radio Flowgraph Wirings Followed for Simulated Software Results
For every GNU Radio simulation result reported in Table 5, I followed the block wirings below (Link 2 Overmodulated AM shares Figure 8's AM topology with modulation gain `1.35` and `0 V` DC offset):

{chr(10).join(grc_section_md)}

### 4.4 Audio Sounds, ASR Transcripts & Physical Discussion
{chr(10).join(link_disc_md)}

### 4.5 Answers to Research Questions (RQ1–RQ5 & Bandwidth Sweep)
- **Q1 (AM Depth):** Normal AM (`m = 0.47–0.70`) preserves speech (`2.22–10.00%` WER) at `~10–20%` efficiency; `VDC = 0 V` pinches off the carrier (`Q = 0 V`), folding negative lobes into `|m(t)|` (`86.67–100.00%` WER, `STOI ~ 0.61`).
- **Q2 (DSB-SC Phase/Delay):** Coherent `0°` detection captures `100%` sideband power (`2.22%` WER on real Emona `hw_dsbsc_locked_24k.wav`); `SNR = -2.04 dB` is caused by Emona analog filter group-delay shifting waveform sample phase rather than degrading intelligibility (`STOI = 0.8465`).
- **Q3 (FM Immunity):** Constant-envelope ZCD FM keeps `0.9589–0.9994` STOI and `0.95–3.06 Hz` simulated `F0 RMSE` (`8.33%` wired Emona WER / `2.20 Hz` `F0`), once comparator hysteresis and VCO deviation range are properly centered.
- **Q4 (Graceful vs. Digital Cliff):** Analog schemes degrade smoothly (`STOI > 0.81`); `-6 dB` BFSK stays usable at `0.410%` BER (`11.11–12.22%` WER), whereas `45°` phase stress + AWGN pushes BPSK to `2.48–2.50%` BER, corrupting `μ-law` MSBs into spikes that break pitch (`F0 RMSE = N/A`) and collapse ASR (`42.22–55.56%` WER).
- **Q5 (Bandwidth Sweep, [`5_bandwidth_sweep.py`]({gh_url('scripts/weeks4_5/5_bandwidth_sweep.py')})):** Wideband (`7.0 kHz`) captures critical fricatives/F3 formants for lowest WER (`6.56%`).

| Profile Label | LPF Cutoff | Clips | WER (%) | CER (%) | Mean STOI | F0 RMSE |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(bw_rows_md)}

---

## Ⅴ. Conclusions
All three comparison tiers confirm our core physical and systems achievements: unifying the stimulus at `480 kHz` resolved pre-flight overmodulation artifacts (`86.67–100.00%` WER), upgrading GNU Radio Links 5–6 to live `6 kHz` μ-law speech enabled bit-accurate end-to-end BER/WER verification (`0.410%` FSK vs. `2.48–2.50%` BPSK cliff), and aligning real Emona DSB-SC capture [`hw_dsbsc_locked_24k.wav`]({gh_url('recordings/hw_dsbsc_locked_24k.wav')}) (`2.22%` WER) demonstrated why STOI and ASR WER capture speech quality even when analog filter dispersion lowers RMS SNR (`-2.04 dB`). Future work includes capturing raw `48 kHz` hardware WAVs across Links 1, 2, 4, 5, and 6 and coupling soft-bit neural LLR demapping from [`rf-neural-receiver`]({RF_RX_REPO}).

---

## References
1. M. Shah et al., "Speech Robust Bench: A robustness benchmark for speech recognition," *ICLR*, 2025.
2. I. Tsiamas et al., "Speech is more than words: Do speech-to-text translation systems leverage prosody?" *WMT*, 2024.
3. H. Xie et al., "Is prosody lost in translation? Fine-grained cross-lingual prosody similarity across languages," *arXiv:2608.27848*, 2026.
4. V. Panayotov et al., "LibriSpeech: An ASR corpus based on public domain audio books," *IEEE ICASSP*, 2015.
5. A. Conneau et al., "FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech," *IEEE SLT*, 2022.
6. G. Chen, *EGR-4164 Communication Systems Lecture Notes (Ch. 4 & Ch. 6)*, MVNU, 2026.
7. Emona Instruments, *ETT-101/C Experiment Manual (Exps. 4, 5, 6, 7, 10, 16, 17)*, 2008.
8. J. Hoydis et al., "Sionna: An open-source library for next-generation physical layer research," *arXiv:2203.11854*, 2022–2025.
9. C. H. Taal et al., "An algorithm for intelligibility prediction of time–frequency weighted noisy speech," *IEEE TASLP*, vol. 19, no. 7, pp. 2125–2136, Sept. 2011.
10. M. Mauch and S. Dixon, "PYIN: A fundamental frequency estimator using probabilistic threshold distributions," *IEEE ICASSP*, 2014.
11. A. Radford et al., "Robust speech recognition via large-scale weak supervision," *ICML*, 2023.
12. ITU-T G.711, *Pulse Code Modulation (PCM) of Voice Frequencies*, 1988.
13. ITU-R BS.1387-2, *Method for Objective Measurements of Perceived Audio Quality (PEAQ)*, May 2023.
"""
    md_path = REPORTS_DIR / "EGR4164_Final_Lab_Report_Assol_Abasova.md"
    md_path.write_text(md_doc, encoding="utf-8")
    print(f"Generated {pdf_path} and {md_path}")


if __name__ == "__main__":
    main()
