from PySide6.QtCore import Slot
from PySide6.QtWidgets import QWidget, QVBoxLayout

from src.ui.brain_widget import BrainWidget
from src.worker.inlet_worker import InletPollerWorker, InletPollerCommunicator


class EegVisualizerWindow(QWidget):

    def __init__(self, comm: InletPollerCommunicator):
        super().__init__()
        self.comm = comm

        self.setWindowTitle(f"BrainAge Prediction")
        layout = QVBoxLayout(self)

        self.brain_widget = BrainWidget()
        layout.addWidget(self.brain_widget)

        self.poller = InletPollerWorker(comm)
        self.poller.start()
        self.comm.batch_acquired.connect(self.update_prediction)

    @Slot()
    def update_prediction(self, prediction: dict[str, int]):
        print(prediction)
        self.brain_widget.update_visualization(prediction)

    def cleanup(self):
        self.poller.stop()