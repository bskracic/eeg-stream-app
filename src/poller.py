import queue
import threading

from pylsl import StreamInlet
from pylsl.resolve import resolve_stream

STREAM_NAME = "EEG"
COLUMNS = ["AF3", "F7", "F3", "FC5", "T7", "P7", "O1", "O2", "P8", "T8", "FC6", "F4", "F8", "AF4"]

class InletPoller:
    def __init__(self):
        self._stop_event = threading.Event()
        self._thread = threading.Thread(target=self._run)
        self.eeg_queue = queue.Queue(maxsize=512)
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
            sample_read = sample[3:16]
            print(sample)
            self.eeg_queue.put((timestamp, sample_read))

    @staticmethod
    def _init_inlet() -> StreamInlet:
        # Try to request stream (also TODO make this visualized)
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
