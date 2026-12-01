# Weeks 4-5 Offline Analysis & Plotting Toolkit

## 1. Setup
```bash
pip install -r requirements_analysis.txt
```

## 2. Step-by-Step Workflow
1. **Run Bandwidth Downsampling Sweep:**
   ```bash
   python 5_bandwidth_sweep.py
   ```
   This creates narrowband (`3.4 kHz`), wideband (`7.0 kHz`), and fullband (`11.5 kHz`) filtered copies of every condition in `recordings/`.

2. **Transcribe Filtered Variants (Using Week 1 Script 4):**
   ```bash
   python 4_evaluate_baseline_wer.py recordings/week2_am_normal_narrowband_3k4
   python 4_evaluate_baseline_wer.py recordings/week2_am_normal_wideband_7k0
   ```

3. **Compute All Acoustic, Prosodic, and ASR Metrics + Generate IEEE Plots:**
   ```bash
   python 6_analyze_metrics_and_plots.py
   ```
   Outputs generated inside `analysis_outputs/`:
   - `final_comparison_table.csv` (WER, CER, SNR, STOI, F0 RMSE, Energy Correlation)
   - `fig1_wer_and_stoi_comparison.png`
   - `fig2_prosody_f0_preservation.png`
   - `fig3_psd_spectral_comparison.png`
