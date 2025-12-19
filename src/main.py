import argparse
import ssl
import threading

from PySide6.QtWidgets import QApplication

from src.worker.emotiv_config_worker import EmotivConfigPollerWorker, EmotivConfigPollerCommunicator
from src.worker.websocket_server import start_server
from src.ui.main_window import MainWindow

EMOTIV_WEBSOCKET_URL = "wss://localhost:6868"


def main():
    app = QApplication([])

    comm = EmotivConfigPollerCommunicator()

    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--client-id", type=str, required=True)
    parser.add_argument("-s", "--client-secret", type=str, required=True)
    args = parser.parse_args()
    client_id = args.client_id
    client_secret = args.client_secret

    ws_worker = EmotivConfigPollerWorker(comm=comm, url=EMOTIV_WEBSOCKET_URL, client_id=client_id, client_secret=client_secret, sslopt={"cert_reqs": ssl.CERT_NONE})
    ws_worker.start()

    threading.Thread(target=start_server, daemon=True).start()

    window = MainWindow(comm, ws_worker)
    window.show()


    def cleanup():
        for child in window.child_windows:
            child.cleanup()
            child.close()
        ws_worker.stop()
        ws_worker.join(timeout=3.0)
        print('application cleaned up')

    app.aboutToQuit.connect(cleanup)
    app.exec()


if __name__ == "__main__":
    main()