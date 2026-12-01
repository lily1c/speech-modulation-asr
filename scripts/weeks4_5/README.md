# Weeks 4–5 offline analysis

This folder contains the supplied Weeks 4–5 analysis toolkit: bandwidth sweeps, signal and speech metrics, and plots. See [README_ANALYSIS.md](README_ANALYSIS.md) for the original usage notes and [requirements_analysis.txt](requirements_analysis.txt) for dependencies.

These scripts have not yet been tested against the revised Week 1 manifest, actual recordings, or the installed analysis dependencies. Verify input paths, sample rates, alignment, and output values on a small known test before running the complete corpus. Do not treat missing or failed measurements as zero. A 12 kHz audio band requires a sufficiently high source, capture, and model bandwidth; resampling cannot restore missing frequencies. Keep real recordings, transcripts, and generated results local unless you decide to publish them.
