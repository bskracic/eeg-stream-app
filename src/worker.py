import json
import ssl
import threading
import time
from typing import Optional

from PySide6.QtCore import QObject, Signal
import websocket

TOKEN = None
HEADSET_ID = None

def send(ws, obj):
    ws.send(json.dumps(obj))

class Communicator(QObject):
    device_found = Signal(str)
    connection_status = Signal(str)

class WebSocketWorker(threading.Thread):
    def __init__(self, comm: Communicator, url: str, client_id: str, client_secret: str, sslopt=None,  poll_interval: float = 1.0):
        super().__init__(daemon=True)
        self.comm = comm
        self.url = url
        self.client_id = client_id
        self.client_secret = client_secret
        self.sslopt = sslopt or {"cert_reqs": ssl.CERT_NONE}
        self.poll_interval = poll_interval

        self._stop_event = threading.Event()
        self._ws: Optional[websocket.WebSocketApp] = None

    def stop(self):
        """Signal the thread to stop and close the websocket if it's open."""
        self._stop_event.set()
        if self._ws:
            try:
                self._ws.close()
            except Exception:
                pass

    def _on_open(self, ws):
        self.comm.connection_status.emit("connected")

        send(ws, {
            "id": 1,
            "jsonrpc": "2.0",
            "method": "requestAccess",
            "params": {
                "clientId": self.client_id,
                "clientSecret": self.client_secret
            }
        })

        send(ws, {
            "id": 2,
            "jsonrpc": "2.0",
            "method": "authorize",
            "params": {
                "clientId": self.client_id,
                "clientSecret": self.client_secret
            }
        })

    def _on_close(self, ws, close_status_code, close_msg):
        self.comm.connection_status.emit(f"disconnected ({close_status_code})")

    def _on_error(self, ws, error):
        # relay error, but keep reconnecting
        self.comm.connection_status.emit(f"error: {error}")

    def _on_message(self, ws, message):
        """
        Handle incoming message. We assume messages contain JSON describing headset/device state.
        Modify parsing logic to match your actual message format.
        Example expected messages:
          {"type": "device_update", "found": true, "label": "Headset_123"}
          {"type": "device_update", "found": false}
        """
        try:
            data = json.loads(message)
        except Exception:
            return

        print(f'WS - received {data}')
        # AUTH RESPONSE
        if data.get("id") == 2 and "result" in data:
            global TOKEN
            TOKEN = data["result"]["cortexToken"]
            print(f"TOKEN acquired: {TOKEN}")
            # query headsets
            send(ws, {"id": 3, "jsonrpc": "2.0", "method": "queryHeadsets"})

        # QUERY HEADSETS RESPONSE
        if data.get("id") == 3 and "result" in data:
            global HEADSET_ID
            if len(data["result"]) != 0:
                HEADSET_ID = data["result"][0]["id"]
                self.comm.device_found.emit(HEADSET_ID)

    def run(self):
        """Main thread loop: connect, run_forever, reconnect on errors."""
        backoff = 1.0
        while not self._stop_event.is_set():
            try:
                self._ws = websocket.WebSocketApp(
                    self.url,
                    on_open=self._on_open,
                    on_message=self._on_message,
                    on_error=self._on_error,
                    on_close=self._on_close,
                )

                # run_forever blocks — runs in this background thread
                self._ws.run_forever(sslopt=self.sslopt)
                # If run_forever returns, connection closed. Clear ws ref.
                self._ws = None

                if self._stop_event.is_set():
                    break

                # simple reconnect/backoff strategy
                self.comm.connection_status.emit(f"reconnecting in {backoff:.0f}s...")
                time.sleep(backoff)
                backoff = min(backoff * 2, 30.0)  # cap backoff

            except Exception as exc:
                # Unexpected exception — emit and backoff then retry
                self.comm.connection_status.emit(f"exception: {exc}")
                time.sleep(backoff)
                backoff = min(backoff * 2, 30.0)
        # exiting
        self.comm.connection_status.emit("worker stopped.")