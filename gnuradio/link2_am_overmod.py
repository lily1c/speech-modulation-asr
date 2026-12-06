#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: Link 2: Emona Overmodulated AM (Exp 4 & 6)
# Author: Assol Abasova
# Description: Overmodulated AM (VDC=0V, m>1.1) with Diode Clipping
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
import sip
import threading



class link2_am_overmod(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "Link 2: Emona Overmodulated AM (Exp 4 & 6)", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("Link 2: Emona Overmodulated AM (Exp 4 & 6)")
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

        self.settings = Qt.QSettings("gnuradio/flowgraphs", "link2_am_overmod")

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
        self.vdc = vdc = 0.0
        self.rf_rate = rf_rate = 480000
        self.out_rate = out_rate = 48000
        self.noise_amp = noise_amp = 0.02
        self.m_depth = m_depth = 1.35
        self.fc = fc = 100000
        self.audio_rate = audio_rate = 24000

        ##################################################
        # Blocks
        ##################################################

        self._vdc_range = qtgui.Range(0.0, 1.5, 0.05, 0.0, 200)
        self._vdc_win = qtgui.RangeWidget(self._vdc_range, self.set_vdc, "Carrier DC Offset (VDC)", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._vdc_win, 0, 1, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self._m_depth_range = qtgui.Range(0.0, 1.8, 0.05, 1.35, 200)
        self._m_depth_win = qtgui.RangeWidget(self._m_depth_range, self.set_m_depth, "Speech Gain (m)", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._m_depth_win, 0, 0, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.wav_src = blocks.wavfile_source('/Users/assabasova/speech-modulation-asr/recordings/comparison_30s/stimulus/master_0_30s_24k_norm.wav', True)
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
        self.rf_spec = qtgui.freq_sink_f(
            2048, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            0, #fc
            rf_rate, #bw
            "RF & Baseband Spectrum", #name
            1,
            None # parent
        )
        self.rf_spec.set_update_time(0.10)
        self.rf_spec.set_y_axis((-120), 10)
        self.rf_spec.set_y_label('Relative Gain', 'dB')
        self.rf_spec.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.rf_spec.enable_autoscale(False)
        self.rf_spec.enable_grid(True)
        self.rf_spec.set_fft_average(1.0)
        self.rf_spec.enable_axis_labels(True)
        self.rf_spec.enable_control_panel(False)
        self.rf_spec.set_fft_window_normalized(False)


        self.rf_spec.set_plot_pos_half(not False)

        labels = ['AM RF Spectrum', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.rf_spec.set_line_label(i, "Data {0}".format(i))
            else:
                self.rf_spec.set_line_label(i, labels[i])
            self.rf_spec.set_line_width(i, widths[i])
            self.rf_spec.set_line_color(i, colors[i])
            self.rf_spec.set_line_alpha(i, alphas[i])

        self._rf_spec_win = sip.wrapinstance(self.rf_spec.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._rf_spec_win, 3, 0, 1, 3)
        for r in range(3, 4):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.rf_scope = qtgui.time_sink_f(
            4096, #size
            rf_rate, #samp_rate
            "Ch.2: AM RF Waveform (100 kHz Carrier)", #name
            1, #number of inputs
            None # parent
        )
        self.rf_scope.set_update_time(0.05)
        self.rf_scope.set_y_axis(-2.5, 2.5)

        self.rf_scope.set_y_label('Voltage (V)', "")

        self.rf_scope.enable_tags(False)
        self.rf_scope.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.rf_scope.enable_autoscale(False)
        self.rf_scope.enable_grid(True)
        self.rf_scope.enable_axis_labels(True)
        self.rf_scope.enable_control_panel(False)
        self.rf_scope.enable_stem_plot(False)


        labels = ['AM RF Out', 'Signal 2', 'Signal 3', 'Signal 4', 'Signal 5',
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


        for i in range(1):
            if len(labels[i]) == 0:
                self.rf_scope.set_line_label(i, "Data {0}".format(i))
            else:
                self.rf_scope.set_line_label(i, labels[i])
            self.rf_scope.set_line_width(i, widths[i])
            self.rf_scope.set_line_color(i, colors[i])
            self.rf_scope.set_line_style(i, styles[i])
            self.rf_scope.set_line_marker(i, markers[i])
            self.rf_scope.set_line_alpha(i, alphas[i])

        self._rf_scope_win = sip.wrapinstance(self.rf_scope.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._rf_scope_win, 1, 0, 1, 3)
        for r in range(1, 2):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.rect_abs = blocks.abs_ff(1)
        self._noise_amp_range = qtgui.Range(0.0, 0.5, 0.01, 0.02, 200)
        self._noise_amp_win = qtgui.RangeWidget(self._noise_amp_range, self.set_noise_amp, "Channel Noise", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._noise_amp_win, 0, 2, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(2, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.noise = analog.noise_source_f(analog.GR_GAUSSIAN, noise_amp, 0)
        self.mod_gain = blocks.multiply_const_ff(m_depth)
        self.lpf_rx = filter.fir_filter_fff(
            10,
            firdes.low_pass(
                3.0,
                rf_rate,
                4500,
                1200,
                window.WIN_HAMMING,
                6.76))
        self.diode_sum = blocks.add_vff(1)
        self.diode_half = blocks.multiply_const_ff(0.5)
        self.dc_block = filter.dc_blocker_ff(1024, True)
        self.chan_add = blocks.add_vff(1)
        self.carrier = analog.sig_source_f(rf_rate, analog.GR_COS_WAVE, fc, 1, 0, 0)
        self.audio_scope = qtgui.time_sink_f(
            2048, #size
            out_rate, #samp_rate
            "Ch.1: Recovered Speech vs Clean Reference", #name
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


        labels = ['Recovered Speech (Ch.1)', 'Clean Reference', 'Signal 3', 'Signal 4', 'Signal 5',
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
        self.am_mod = blocks.multiply_vff(1)
        self.add_dc = blocks.add_const_ff(vdc)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.add_dc, 0), (self.am_mod, 0))
        self.connect((self.am_mod, 0), (self.chan_add, 0))
        self.connect((self.carrier, 0), (self.am_mod, 1))
        self.connect((self.chan_add, 0), (self.diode_sum, 0))
        self.connect((self.chan_add, 0), (self.rect_abs, 0))
        self.connect((self.chan_add, 0), (self.rf_scope, 0))
        self.connect((self.chan_add, 0), (self.rf_spec, 0))
        self.connect((self.dc_block, 0), (self.audio_out, 0))
        self.connect((self.dc_block, 0), (self.audio_scope, 0))
        self.connect((self.diode_half, 0), (self.lpf_rx, 0))
        self.connect((self.diode_sum, 0), (self.diode_half, 0))
        self.connect((self.lpf_rx, 0), (self.dc_block, 0))
        self.connect((self.mod_gain, 0), (self.add_dc, 0))
        self.connect((self.noise, 0), (self.chan_add, 1))
        self.connect((self.rect_abs, 0), (self.diode_sum, 1))
        self.connect((self.throttle, 0), (self.upsample_ref, 0))
        self.connect((self.throttle, 0), (self.upsample_rf, 0))
        self.connect((self.upsample_ref, 0), (self.audio_scope, 1))
        self.connect((self.upsample_rf, 0), (self.mod_gain, 0))
        self.connect((self.wav_src, 0), (self.throttle, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("gnuradio/flowgraphs", "link2_am_overmod")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_vdc(self):
        return self.vdc

    def set_vdc(self, vdc):
        self.vdc = vdc
        self.add_dc.set_k(self.vdc)

    def get_rf_rate(self):
        return self.rf_rate

    def set_rf_rate(self, rf_rate):
        self.rf_rate = rf_rate
        self.carrier.set_sampling_freq(self.rf_rate)
        self.lpf_rx.set_taps(firdes.low_pass(3.0, self.rf_rate, 4500, 1200, window.WIN_HAMMING, 6.76))
        self.rf_scope.set_samp_rate(self.rf_rate)
        self.rf_spec.set_frequency_range(0, self.rf_rate)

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

    def get_m_depth(self):
        return self.m_depth

    def set_m_depth(self, m_depth):
        self.m_depth = m_depth
        self.mod_gain.set_k(self.m_depth)

    def get_fc(self):
        return self.fc

    def set_fc(self, fc):
        self.fc = fc
        self.carrier.set_frequency(self.fc)

    def get_audio_rate(self):
        return self.audio_rate

    def set_audio_rate(self, audio_rate):
        self.audio_rate = audio_rate
        self.throttle.set_sample_rate(self.audio_rate)




def main(top_block_cls=link2_am_overmod, options=None):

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
