import argparse
import ssl

from PySide6.QtWidgets import QApplication

from src import WebSocketWorker, Communicator
from src.main_window import MainWindow



def main():
    app = QApplication([])

    comm = Communicator()

    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--client-id", type=str, required=True)
    parser.add_argument("-s", "--client-secret", type=str, required=True)
    args = parser.parse_args()
    client_id = args.client_id
    client_secret = args.client_secret


    url = "wss://localhost:6868"
    ws_worker = WebSocketWorker(comm=comm, url=url, client_id=client_id, client_secret=client_secret, sslopt={"cert_reqs": ssl.CERT_NONE})
    ws_worker.start()

    window = MainWindow(comm, ws_worker)
    window.show()

    def cleanup():
        ws_worker.stop()
        ws_worker.join(timeout=3.0)

    app.aboutToQuit.connect(cleanup)
    app.exec()


if __name__ == "__main__":
    main()