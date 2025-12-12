from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import QWidget, QLabel, QPushButton, QVBoxLayout

from src.worker import Communicator, WebSocketWorker


class MainWindow(QWidget):
    def __init__(self, comm: Communicator, ws_worker: WebSocketWorker):
        super().__init__()
        self.comm = comm
        self.ws_worker = ws_worker

        self.setWindowTitle("Headset Poller Demo")
        self.resize(400, 150)

        self.status_label = QLabel("Status: disconnected")
        self.device_label = QLabel("Device: (none)")
        self.device_label.setStyleSheet("font-weight: bold; font-size: 16px;")

        self.quit_btn = QPushButton("Quit")
        self.quit_btn.clicked.connect(self.handle_quit)

        layout = QVBoxLayout(self)
        layout.addWidget(self.status_label)
        layout.addWidget(self.device_label)
        layout.addWidget(self.quit_btn)

        # Connect signals
        self.comm.device_found.connect(self.on_device_found)
        self.comm.connection_status.connect(self.on_connection_status)

    def on_device_found(self, label: str):
        # Update the device label in the UI thread
        if label:
            self.device_label.setText(f"Device: {label}")
        else:
            self.device_label.setText("Device: (none)")

    def on_connection_status(self, status: str):
        self.status_label.setText(f"Status: {status}")

    def handle_quit(self):
        # Trigger app quit; this will fire aboutToQuit which calls cleanup registered there.
        QCoreApplication.quit()