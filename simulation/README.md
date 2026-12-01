# Simulation

## First tool: PicoScope 7 T&M Demo mode

Use PicoScope 7 T&M's **Demo mode** on the MacBook to view simulated oscilloscope signals and practise waveform measurements without connecting the trainer. In the device-selection window, choose **PicoScope Generic Demo**, then use **Demo signals** to explore the available waveforms. See the [PicoScope 7 user guide](https://www.picotech.com/download/manuals/PicoScope_7_User_s_Guide_psw7.en.pdf#page=7).

This is oscilloscope demonstration software, not an end-to-end simulation of the Emona trainer or the speech modulation and demodulation chain. Trainer detection and compatibility have not yet been verified. Any future Python modulation simulation must be implemented and validated separately.

This directory is reserved for future simulations. No modulation or channel simulation has been implemented here yet.

Label simulated outputs separately from hardware recordings. A simulation that injects random bit errors into a codec stream can study bit corruption, but it does not by itself simulate an FSK or QPSK waveform or establish a modulation-specific hardware result.
