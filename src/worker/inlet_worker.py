import threading

from PySide6.QtCore import QObject, Signal
from pylsl import StreamInlet
from pylsl.resolve import resolve_stream

from src.inference_utils import get_brain_age, STREAM_NAME, BATCH_SIZE
from .websocket_server import inference_queue

class InletPollerCommunicator(QObject):
    batch_acquired = Signal(dict)


class InletPollerWorker:
    def __init__(self, comm: InletPollerCommunicator):
        self._stop_event = threading.Event()
        self._thread = threading.Thread(target=self._run)
        self.batch = []
        self.comm = comm
        self.inlet = None

    def start(self):
        if not self._thread.is_alive():
            self._thread.start()

    def stop(self):
        self._stop_event.set()
        self._thread.join()
        print('[InletPoller] stopped')

    def _run(self):
        self.inlet = self._init_inlet()

        while not self._stop_event.is_set():
            sample, timestamp = self.inlet.pull_sample()
            if timestamp is None:
                return
            timestamp = int(sample[0])
            sample_read = sample[3:17]

            self.batch.append(sample_read)
            if len(self.batch) == BATCH_SIZE:
                print('batch acquired')
                result = get_brain_age(self.batch)
                print(f'prediction: {result}')
                self.comm.batch_acquired.emit(result)
                inference_queue.put_nowait(result)
                self.batch = []

    @staticmethod
    def _init_inlet() -> StreamInlet:
        # TODO make the status visible in the label
        inlet = None
        while True:
            stream_data = resolve_stream('type', STREAM_NAME)
            if len(stream_data) == 0:
                continue
            inlet = StreamInlet(stream_data[0])
            break

        info = inlet.info()
        print(f"\nThe manufacturer is: {info.desc().child_value('manufacturer')}")
        print("The channel labels are listed below:")
        ch = info.desc().child("channels").child("channel")
        labels = []
        for _ in range(info.channel_count()):
            labels.append(ch.child_value('label'))
            ch = ch.next_sibling()
        print(f"  {', '.join(labels)}")

        print("Now pulling samples...")
        return inlet
