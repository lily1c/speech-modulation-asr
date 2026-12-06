#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: Link 6: Emona BPSK Noise Cliff Speech (Exp 17)
# Author: Assol Abasova
# Description: 30s Speech -> 6 kHz 8-bit u-law (48 kbps) -> Polar 96 kHz BPSK -> BPF -> Coherent Product Detector -> u-law Decode -> Audio Sink
# GNU Radio version: 3.10.12.0

from PyQt5 import Qt
from gnuradio import qtgui
from PyQt5 import QtCore
from gnuradio import analog
from gnuradio import audio
from gnuradio import blocks
from gnuradio import filter
from gnuradio.filter import firdes
from gnuradio import gr
from gnuradio.fft import window
import sys
import signal
from PyQt5 import Qt
from argparse import ArgumentParser
from gnuradio.eng_arg import eng_float, intx
from gnuradio import eng_notation
from gnuradio import vocoder
import math
import sip
import threading



class link6_psk_bpsk_cliff(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "Link 6: Emona BPSK Noise Cliff Speech (Exp 17)", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("Link 6: Emona BPSK Noise Cliff Speech (Exp 17)")
        qtgui.util.check_set_qss()
        try:
            self.setWindowIcon(Qt.QIcon.fromTheme('gnuradio-grc'))
        except BaseException as exc:
            print(f"Qt GUI: Could not set Icon: {str(exc)}", file=sys.stderr)
        self.top_scroll_layout = Qt.QVBoxLayout()
        self.setLayout(self.top_scroll_layout)
        self.top_scroll = Qt.QScrollArea()
        self.top_scroll.setFrameStyle(Qt.QFrame.NoFrame)
        self.top_scroll_layout.addWidget(self.top_scroll)
        self.top_scroll.setWidgetResizable(True)
        self.top_widget = Qt.QWidget()
        self.top_scroll.setWidget(self.top_widget)
        self.top_layout = Qt.QVBoxLayout(self.top_widget)
        self.top_grid_layout = Qt.QGridLayout()
        self.top_layout.addLayout(self.top_grid_layout)

        self.settings = Qt.QSettings("gnuradio/flowgraphs", "link6_psk_bpsk_cliff")

        try:
            geometry = self.settings.value("geometry")
            if geometry:
                self.restoreGeometry(geometry)
        except BaseException as exc:
            print(f"Qt GUI: Could not restore geometry: {str(exc)}", file=sys.stderr)
        self.flowgraph_started = threading.Event()

        ##################################################
        # Variables
        ##################################################
        self.sps = sps = 10
        self.rf_rate = rf_rate = 480000
        self.phase_deg = phase_deg = 45.0
        self.out_rate = out_rate = 48000
        self.noise_amp = noise_amp = 0.65
        self.fc = fc = 96000
        self.audio_rate = audio_rate = 24000

        ##################################################
        # Blocks
        ##################################################

        self._phase_deg_range = qtgui.Range(0.0, 180.0, 5.0, 45.0, 200)
        self._phase_deg_win = qtgui.RangeWidget(self._phase_deg_range, self.set_phase_deg, "RX Phase Error (deg)", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._phase_deg_win, 0, 0, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.wav_src = blocks.wavfile_source('/Users/assabasova/speech-modulation-asr/recordings/comparison_30s/stimulus/master_0_30s_24k_norm.wav', True)
        self.upsample_ref = filter.rational_resampler_fff(
                interpolation=2,
                decimation=1,
                taps=[],
                fractional_bw=0)
        self.up_out = filter.rational_resampler_fff(
                interpolation=8,
                decimation=1,
                taps=[],
                fractional_bw=0)
        self.unpack_bits = blocks.packed_to_unpacked_bb(1, gr.GR_MSB_FIRST)
        self.ulaw_enc = vocoder.ulaw_encode_sb()
        self.ulaw_dec = vocoder.ulaw_decode_bs()
        self.tx_carrier = analog.sig_source_f(rf_rate, analog.GR_COS_WAVE, fc, 1, 0, 0)
        self.to_polar_sub = blocks.add_const_ff((-1.0))
        self.to_polar_2x = blocks.multiply_const_ff(2.0)
        self.throttle = blocks.throttle( gr.sizeof_float*1, audio_rate, True, 0 if "auto" == "auto" else max( int(float(0.1) * audio_rate) if "auto" == "time" else int(0.1), 1) )
        self.sync_skip = blocks.skiphead(gr.sizeof_char*1, 80)
        self.s2f = blocks.short_to_float(1, 32767.0)
        self.rx_lo = analog.sig_source_f(rf_rate, analog.GR_COS_WAVE, fc, 2.0, 0, (-(2.0 * math.pi * fc * 48.0 / rf_rate) + (phase_deg * math.pi / 180.0)))
        self.repeat_bits = blocks.repeat(gr.sizeof_float*1, sps)
        self.psk_spec = qtgui.freq_sink_f(
            2048, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            0, #fc
            rf_rate, #bw
            "Link 6 BPSK Channel Spectrum", #name
            2,
            None # parent
        )
        self.psk_spec.set_update_time(0.10)
        self.psk_spec.set_y_axis((-120), 10)
        self.psk_spec.set_y_label('Relative Gain', 'dB')
        self.psk_spec.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.psk_spec.enable_autoscale(False)
        self.psk_spec.enable_grid(True)
        self.psk_spec.set_fft_average(1.0)
        self.psk_spec.enable_axis_labels(True)
        self.psk_spec.enable_control_panel(False)
        self.psk_spec.set_fft_window_normalized(False)


        self.psk_spec.set_plot_pos_half(not True)

        labels = ['BPSK + Noise', 'After Channel BPF', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(2):
            if len(labels[i]) == 0:
                self.psk_spec.set_line_label(i, "Data {0}".format(i))
            else:
                self.psk_spec.set_line_label(i, labels[i])
            self.psk_spec.set_line_width(i, widths[i])
            self.psk_spec.set_line_color(i, colors[i])
            self.psk_spec.set_line_alpha(i, alphas[i])

        self._psk_spec_win = sip.wrapinstance(self.psk_spec.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._psk_spec_win, 2, 0, 1, 2)
        for r in range(2, 3):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.psk_scope = qtgui.time_sink_f(
            2048, #size
            out_rate, #samp_rate
            "Link 6 BPSK: Recovered Speech vs Clean Reference", #name
            2, #number of inputs
            None # parent
        )
        self.psk_scope.set_update_time(0.05)
        self.psk_scope.set_y_axis(-1.2, 1.2)

        self.psk_scope.set_y_label('Voltage (V)', "")

        self.psk_scope.enable_tags(False)
        self.psk_scope.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.psk_scope.enable_autoscale(False)
        self.psk_scope.enable_grid(True)
        self.psk_scope.enable_axis_labels(True)
        self.psk_scope.enable_control_panel(False)
        self.psk_scope.enable_stem_plot(False)


        labels = ['Recovered BPSK Speech', 'Clean Reference', 'Signal 3', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [2, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'cyan',
            'magenta', 'yellow', 'dark red', 'dark green', 'dark blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(2):
            if len(labels[i]) == 0:
                self.psk_scope.set_line_label(i, "Data {0}".format(i))
            else:
                self.psk_scope.set_line_label(i, labels[i])
            self.psk_scope.set_line_width(i, widths[i])
            self.psk_scope.set_line_color(i, colors[i])
            self.psk_scope.set_line_style(i, styles[i])
            self.psk_scope.set_line_marker(i, markers[i])
            self.psk_scope.set_line_alpha(i, alphas[i])

        self._psk_scope_win = sip.wrapinstance(self.psk_scope.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._psk_scope_win, 1, 0, 1, 2)
        for r in range(1, 2):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.prod_det = blocks.multiply_vff(1)
        self.pack_bits = blocks.unpacked_to_packed_bb(1, gr.GR_MSB_FIRST)
        self.out_lpf = filter.fir_filter_fff(
            1,
            firdes.low_pass(
                0.85,
                out_rate,
                3000,
                600,
                window.WIN_HAMMING,
                6.76))
        self._noise_amp_range = qtgui.Range(0.0, 2.0, 0.05, 0.65, 200)
        self._noise_amp_win = qtgui.RangeWidget(self._noise_amp_range, self.set_noise_amp, "Channel Noise (Cliff Test)", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._noise_amp_win, 0, 1, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.noise = analog.noise_source_f(analog.GR_GAUSSIAN, noise_amp, 42)
        self.lpf_rx = filter.fir_filter_fff(
            1,
            firdes.low_pass(
                1.0,
                rf_rate,
                48000,
                16000,
                window.WIN_HAMMING,
                6.76))
        self.f2s = blocks.float_to_short(1, 32767.0)
        self.f2b = blocks.float_to_char(1, 1)
        self.decim_6k = filter.rational_resampler_fff(
                interpolation=1,
                decimation=4,
                taps=[],
                fractional_bw=0)
        self.comparator = blocks.threshold_ff(0.0, 0.0, 0)
        self.chan_bpf = filter.fir_filter_fff(
            1,
            firdes.band_pass(
                1.0,
                rf_rate,
                48000,
                144000,
                12000,
                window.WIN_HAMMING,
                6.76))
        self.chan_add = blocks.add_vff(1)
        self.bpsk_mod = blocks.multiply_vff(1)
        self.bit_sample = blocks.keep_one_in_n(gr.sizeof_char*1, sps)
        self.b2f_tx = blocks.uchar_to_float()
        self.audio_out = audio.sink(out_rate, '', True)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.b2f_tx, 0), (self.repeat_bits, 0))
        self.connect((self.bit_sample, 0), (self.pack_bits, 0))
        self.connect((self.bpsk_mod, 0), (self.chan_add, 0))
        self.connect((self.chan_add, 0), (self.chan_bpf, 0))
        self.connect((self.chan_add, 0), (self.psk_spec, 0))
        self.connect((self.chan_bpf, 0), (self.prod_det, 0))
        self.connect((self.chan_bpf, 0), (self.psk_spec, 1))
        self.connect((self.comparator, 0), (self.f2b, 0))
        self.connect((self.decim_6k, 0), (self.f2s, 0))
        self.connect((self.f2b, 0), (self.sync_skip, 0))
        self.connect((self.f2s, 0), (self.ulaw_enc, 0))
        self.connect((self.lpf_rx, 0), (self.comparator, 0))
        self.connect((self.noise, 0), (self.chan_add, 1))
        self.connect((self.out_lpf, 0), (self.audio_out, 0))
        self.connect((self.out_lpf, 0), (self.psk_scope, 0))
        self.connect((self.pack_bits, 0), (self.ulaw_dec, 0))
        self.connect((self.prod_det, 0), (self.lpf_rx, 0))
        self.connect((self.repeat_bits, 0), (self.to_polar_2x, 0))
        self.connect((self.rx_lo, 0), (self.prod_det, 1))
        self.connect((self.s2f, 0), (self.up_out, 0))
        self.connect((self.sync_skip, 0), (self.bit_sample, 0))
        self.connect((self.throttle, 0), (self.decim_6k, 0))
        self.connect((self.throttle, 0), (self.upsample_ref, 0))
        self.connect((self.to_polar_2x, 0), (self.to_polar_sub, 0))
        self.connect((self.to_polar_sub, 0), (self.bpsk_mod, 0))
        self.connect((self.tx_carrier, 0), (self.bpsk_mod, 1))
        self.connect((self.ulaw_dec, 0), (self.s2f, 0))
        self.connect((self.ulaw_enc, 0), (self.unpack_bits, 0))
        self.connect((self.unpack_bits, 0), (self.b2f_tx, 0))
        self.connect((self.up_out, 0), (self.out_lpf, 0))
        self.connect((self.upsample_ref, 0), (self.psk_scope, 1))
        self.connect((self.wav_src, 0), (self.throttle, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("gnuradio/flowgraphs", "link6_psk_bpsk_cliff")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_sps(self):
        return self.sps

    def set_sps(self, sps):
        self.sps = sps
        self.repeat_bits.set_interpolation(self.sps)
        self.bit_sample.set_n(self.sps)

    def get_rf_rate(self):
        return self.rf_rate

    def set_rf_rate(self, rf_rate):
        self.rf_rate = rf_rate
        self.tx_carrier.set_sampling_freq(self.rf_rate)
        self.chan_bpf.set_taps(firdes.band_pass(1.0, self.rf_rate, 48000, 144000, 12000, window.WIN_HAMMING, 6.76))
        self.rx_lo.set_sampling_freq(self.rf_rate)
        self.rx_lo.set_phase((-(2.0 * math.pi * self.fc * 48.0 / self.rf_rate) + (self.phase_deg * math.pi / 180.0)))
        self.lpf_rx.set_taps(firdes.low_pass(1.0, self.rf_rate, 48000, 16000, window.WIN_HAMMING, 6.76))
        self.psk_spec.set_frequency_range(0, self.rf_rate)

    def get_phase_deg(self):
        return self.phase_deg

    def set_phase_deg(self, phase_deg):
        self.phase_deg = phase_deg
        self.rx_lo.set_phase((-(2.0 * math.pi * self.fc * 48.0 / self.rf_rate) + (self.phase_deg * math.pi / 180.0)))

    def get_out_rate(self):
        return self.out_rate

    def set_out_rate(self, out_rate):
        self.out_rate = out_rate
        self.out_lpf.set_taps(firdes.low_pass(0.85, self.out_rate, 3000, 600, window.WIN_HAMMING, 6.76))
        self.psk_scope.set_samp_rate(self.out_rate)

    def get_noise_amp(self):
        return self.noise_amp

    def set_noise_amp(self, noise_amp):
        self.noise_amp = noise_amp
        self.noise.set_amplitude(self.noise_amp)

    def get_fc(self):
        return self.fc

    def set_fc(self, fc):
        self.fc = fc
        self.tx_carrier.set_frequency(self.fc)
        self.rx_lo.set_frequency(self.fc)
        self.rx_lo.set_phase((-(2.0 * math.pi * self.fc * 48.0 / self.rf_rate) + (self.phase_deg * math.pi / 180.0)))

    def get_audio_rate(self):
        return self.audio_rate

    def set_audio_rate(self, audio_rate):
        self.audio_rate = audio_rate
        self.throttle.set_sample_rate(self.audio_rate)




def main(top_block_cls=link6_psk_bpsk_cliff, options=None):

    qapp = Qt.QApplication(sys.argv)

    tb = top_block_cls()

    tb.start()
    tb.flowgraph_started.set()

    tb.show()

    def sig_handler(sig=None, frame=None):
        tb.stop()
        tb.wait()

        Qt.QApplication.quit()

    signal.signal(signal.SIGINT, sig_handler)
    signal.signal(signal.SIGTERM, sig_handler)

    timer = Qt.QTimer()
    timer.start(500)
    timer.timeout.connect(lambda: None)

    qapp.exec_()

if __name__ == '__main__':
    main()
