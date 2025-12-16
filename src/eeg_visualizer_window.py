import numpy as np
from PySide6.QtCore import Slot, QTimer
from PySide6.QtWidgets import QWidget, QVBoxLayout
import pyqtgraph as pg

from src import InletPoller


class EegVisualizerWindow(QWidget):

    def __init__(self, channel_name="AF3", buffer_size=512):
        super().__init__()
        self.setWindowTitle(f"Realtime EEG – {channel_name}")

        self.buffer_size = buffer_size
        self.data = np.zeros(buffer_size)

        layout = QVBoxLayout(self)

        self.plot_widget = pg.PlotWidget()
        self.curve = self.plot_widget.plot(self.data, pen='y')
        layout.addWidget(self.plot_widget)

        self.poller = InletPoller()
        self.poller.start()

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_plot)
        self.timer.start(50)

    @Slot()
    def update_plot(self):
        updated = False
        while not self.poller.eeg_queue.empty():
            _, sample = self.poller.eeg_queue.get()
            self.data = np.roll(self.data, -1)
            self.data[-1] = sample[0] # or any other channel?
            updated = True

        if updated:
            self.curve.setData(self.data)

    def cleanup(self):
        self.poller.stop()