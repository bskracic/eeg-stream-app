import json
import queue
from websockets.sync.server import serve

inference_queue = queue.Queue()

def echo(websocket):

    peer = websocket.remote_address
    print(f"[WebSocket] client connected from {peer}")

    try:
        while True:
            msg = inference_queue.get()  # BLOCKS
            websocket.send(json.dumps(msg))
    except Exception as e:
        print(f"[WebSocket] client {peer} disconnected: {e}")

def start_server():
    with serve(echo, "localhost", 8765) as server:
        print('serving inference on ws://localhost:8765')
        # threading.Event().wait()
        server.serve_forever()