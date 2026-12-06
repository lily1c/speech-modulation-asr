#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: Link 4: Emona FM VCO + ZCD One-Shot (Exp 10)
# Author: Assol Abasova
# Description: VCO FM Modulator -> Comparator -> 12.5 us ZCD Pulse Generator -> LPF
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
import math
import sip
import threading



class link4_fm_vco_zcd(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "Link 4: Emona FM VCO + ZCD One-Shot (Exp 10)", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("Link 4: Emona FM VCO + ZCD One-Shot (Exp 10)")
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

        self.settings = Qt.QSettings("gnuradio/flowgraphs", "link4_fm_vco_zcd")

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
        self.rf_rate = rf_rate = 480000
        self.out_rate = out_rate = 48000
        self.noise_amp = noise_amp = 0.01
        self.fm_dev = fm_dev = 5000
        self.fc_vco = fc_vco = 25000
        self.fc = fc = 100000
        self.audio_rate = audio_rate = 24000

        ##################################################
        # Blocks
        ##################################################

        self._fm_dev_range = qtgui.Range(500, 15000, 250, 5000, 200)
        self._fm_dev_win = qtgui.RangeWidget(self._fm_dev_range, self.set_fm_dev, "VCO Deviation (Hz/V)", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._fm_dev_win, 0, 0, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        self._fc_vco_range = qtgui.Range(10000, 50000, 1000, 25000, 200)
        self._fc_vco_win = qtgui.RangeWidget(self._fc_vco_range, self.set_fc_vco, "VCO Rest Freq (Hz)", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._fc_vco_win, 0, 1, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.zcd_xor = blocks.xor_bb()
        self.zcd_delay = blocks.delay(gr.sizeof_char*1, 6)
        self.wav_src = blocks.wavfile_source('/Users/assabasova/speech-modulation-asr/recordings/comparison_30s/stimulus/master_0_30s_24k_norm.wav', True)
        self.vco = blocks.vco_f(rf_rate, (2*math.pi), 1.0)
        self.upsample_rf = filter.rational_resampler_fff(
                interpolation=20,
                decimation=1,
                taps=[],
                fractional_bw=0)
        self.upsample_ref = filter.rational_resampler_fff(
                interpolation=2,
                decimation=1,
                taps=[],
                fractional_bw=0)
        self.throttle = blocks.throttle( gr.sizeof_float*1, audio_rate, True, 0 if "auto" == "auto" else max( int(float(0.1) * audio_rate) if "auto" == "time" else int(0.1), 1) )
        self._noise_amp_range = qtgui.Range(0.0, 0.5, 0.01, 0.01, 200)
        self._noise_amp_win = qtgui.RangeWidget(self._noise_amp_range, self.set_noise_amp, "Channel Noise", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._noise_amp_win, 0, 2, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(2, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.noise = analog.noise_source_f(analog.GR_GAUSSIAN, noise_amp, 0)
        self.lpf_rx = filter.fir_filter_fff(
            10,
            firdes.low_pass(
                4.0,
                rf_rate,
                4500,
                1200,
                window.WIN_HAMMING,
                6.76))
        self.fm_spec = qtgui.freq_sink_f(
            2048, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            0, #fc
            rf_rate, #bw
            "FM Spectrum (Wideband/Narrowband)", #name
            1,
            None # parent
        )
        self.fm_spec.set_update_time(0.10)
        self.fm_spec.set_y_axis((-120), 10)
        self.fm_spec.set_y_label('Relative Gain', 'dB')
        self.fm_spec.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.fm_spec.enable_autoscale(False)
        self.fm_spec.enable_grid(True)
        self.fm_spec.set_fft_average(1.0)
        self.fm_spec.enable_axis_labels(True)
        self.fm_spec.enable_control_panel(False)
        self.fm_spec.set_fft_window_normalized(False)


        self.fm_spec.set_plot_pos_half(not False)

        labels = ['FM Spectrum', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.fm_spec.set_line_label(i, "Data {0}".format(i))
            else:
                self.fm_spec.set_line_label(i, labels[i])
            self.fm_spec.set_line_width(i, widths[i])
            self.fm_spec.set_line_color(i, colors[i])
            self.fm_spec.set_line_alpha(i, alphas[i])

        self._fm_spec_win = sip.wrapinstance(self.fm_spec.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._fm_spec_win, 3, 0, 1, 3)
        for r in range(3, 4):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.fm_scope = qtgui.time_sink_f(
            2048, #size
            rf_rate, #samp_rate
            "FM Signal & 12.5 us ZCD Pulses", #name
            2, #number of inputs
            None # parent
        )
        self.fm_scope.set_update_time(0.05)
        self.fm_scope.set_y_axis(-1.5, 1.5)

        self.fm_scope.set_y_label('Voltage (V)', "")

        self.fm_scope.enable_tags(False)
        self.fm_scope.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.fm_scope.enable_autoscale(False)
        self.fm_scope.enable_grid(True)
        self.fm_scope.enable_axis_labels(True)
        self.fm_scope.enable_control_panel(False)
        self.fm_scope.enable_stem_plot(False)


        labels = ['FM VCO Out', 'ZCD Pulses (12.5 us)', 'Signal 3', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [2, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'blue',
            'blue', 'blue', 'blue', 'blue', 'blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(2):
            if len(labels[i]) == 0:
                self.fm_scope.set_line_label(i, "Data {0}".format(i))
            else:
                self.fm_scope.set_line_label(i, labels[i])
            self.fm_scope.set_line_width(i, widths[i])
            self.fm_scope.set_line_color(i, colors[i])
            self.fm_scope.set_line_style(i, styles[i])
            self.fm_scope.set_line_marker(i, markers[i])
            self.fm_scope.set_line_alpha(i, alphas[i])

        self._fm_scope_win = sip.wrapinstance(self.fm_scope.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._fm_scope_win, 1, 0, 1, 3)
        for r in range(1, 2):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.f2b = blocks.float_to_char(1, 1)
        self.dev_gain = blocks.multiply_const_ff(fm_dev)
        self.dc_block = filter.dc_blocker_ff(1024, True)
        self.comparator = blocks.threshold_ff(0.0, 0.0, 0)
        self.chan_add = blocks.add_vff(1)
        self.b2f = blocks.char_to_float(1, 1)
        self.audio_scope = qtgui.time_sink_f(
            2048, #size
            out_rate, #samp_rate
            "Recovered FM Speech vs Clean Reference", #name
            2, #number of inputs
            None # parent
        )
        self.audio_scope.set_update_time(0.05)
        self.audio_scope.set_y_axis(-1.2, 1.2)

        self.audio_scope.set_y_label('Voltage (V)', "")

        self.audio_scope.enable_tags(False)
        self.audio_scope.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.audio_scope.enable_autoscale(False)
        self.audio_scope.enable_grid(True)
        self.audio_scope.enable_axis_labels(True)
        self.audio_scope.enable_control_panel(False)
        self.audio_scope.enable_stem_plot(False)


        labels = ['ZCD Recovered Speech', 'Clean Reference', 'Signal 3', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [2, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'blue',
            'blue', 'blue', 'blue', 'blue', 'blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(2):
            if len(labels[i]) == 0:
                self.audio_scope.set_line_label(i, "Data {0}".format(i))
            else:
                self.audio_scope.set_line_label(i, labels[i])
            self.audio_scope.set_line_width(i, widths[i])
            self.audio_scope.set_line_color(i, colors[i])
            self.audio_scope.set_line_style(i, styles[i])
            self.audio_scope.set_line_marker(i, markers[i])
            self.audio_scope.set_line_alpha(i, alphas[i])

        self._audio_scope_win = sip.wrapinstance(self.audio_scope.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._audio_scope_win, 2, 0, 1, 3)
        for r in range(2, 3):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.audio_out = audio.sink(out_rate, '', True)
        self.add_fc = blocks.add_const_ff(fc_vco)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.add_fc, 0), (self.vco, 0))
        self.connect((self.b2f, 0), (self.fm_scope, 1))
        self.connect((self.b2f, 0), (self.lpf_rx, 0))
        self.connect((self.chan_add, 0), (self.comparator, 0))
        self.connect((self.chan_add, 0), (self.fm_scope, 0))
        self.connect((self.chan_add, 0), (self.fm_spec, 0))
        self.connect((self.comparator, 0), (self.f2b, 0))
        self.connect((self.dc_block, 0), (self.audio_out, 0))
        self.connect((self.dc_block, 0), (self.audio_scope, 0))
        self.connect((self.dev_gain, 0), (self.add_fc, 0))
        self.connect((self.f2b, 0), (self.zcd_delay, 0))
        self.connect((self.f2b, 0), (self.zcd_xor, 0))
        self.connect((self.lpf_rx, 0), (self.dc_block, 0))
        self.connect((self.noise, 0), (self.chan_add, 1))
        self.connect((self.throttle, 0), (self.upsample_ref, 0))
        self.connect((self.throttle, 0), (self.upsample_rf, 0))
        self.connect((self.upsample_ref, 0), (self.audio_scope, 1))
        self.connect((self.upsample_rf, 0), (self.dev_gain, 0))
        self.connect((self.vco, 0), (self.chan_add, 0))
        self.connect((self.wav_src, 0), (self.throttle, 0))
        self.connect((self.zcd_delay, 0), (self.zcd_xor, 1))
        self.connect((self.zcd_xor, 0), (self.b2f, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("gnuradio/flowgraphs", "link4_fm_vco_zcd")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_rf_rate(self):
        return self.rf_rate

    def set_rf_rate(self, rf_rate):
        self.rf_rate = rf_rate
        self.lpf_rx.set_taps(firdes.low_pass(4.0, self.rf_rate, 4500, 1200, window.WIN_HAMMING, 6.76))
        self.fm_scope.set_samp_rate(self.rf_rate)
        self.fm_spec.set_frequency_range(0, self.rf_rate)

    def get_out_rate(self):
        return self.out_rate

    def set_out_rate(self, out_rate):
        self.out_rate = out_rate
        self.audio_scope.set_samp_rate(self.out_rate)

    def get_noise_amp(self):
        return self.noise_amp

    def set_noise_amp(self, noise_amp):
        self.noise_amp = noise_amp
        self.noise.set_amplitude(self.noise_amp)

    def get_fm_dev(self):
        return self.fm_dev

    def set_fm_dev(self, fm_dev):
        self.fm_dev = fm_dev
        self.dev_gain.set_k(self.fm_dev)

    def get_fc_vco(self):
        return self.fc_vco

    def set_fc_vco(self, fc_vco):
        self.fc_vco = fc_vco
        self.add_fc.set_k(self.fc_vco)

    def get_fc(self):
        return self.fc

    def set_fc(self, fc):
        self.fc = fc

    def get_audio_rate(self):
        return self.audio_rate

    def set_audio_rate(self, audio_rate):
        self.audio_rate = audio_rate
        self.throttle.set_sample_rate(self.audio_rate)




def main(top_block_cls=link4_fm_vco_zcd, options=None):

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
