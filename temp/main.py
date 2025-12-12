import random
import sys
import queue

from pylsl import StreamInlet
from pylsl.resolve import resolve_stream  
from PySide6.QtCore import Qt, Slot, QTimer 
from PySide6.QtCharts import QChart, QChartView, QLineSeries, QDateTimeAxis, QValueAxis
from PySide6.QtGui import QAction, QKeySequence, QPainter
from PySide6.QtWidgets import QApplication, QPushButton, QMainWindow, QWidget, QHBoxLayout, QSizePolicy


stream_name = "EEG"
BUFFER_SIZE = 512
eeg_queue = queue.Queue(maxsize=100)

class MainWindow(QMainWindow):
    def __init__(self, widget):
        QMainWindow.__init__(self)
        self.setWindowTitle("EEG Reads")
        self.setCentralWidget(widget)

        geometry = self.screen().availableGeometry()
        self.setFixedSize(geometry.width() * 0.8, geometry.height() * 0.7)
                               

class EegVisualizer(QWidget):
    
    def __init__(self):
        QWidget.__init__(self)

        self.chart = QChart()
        self.chart.setAnimationOptions(QChart.AllAnimations)
        self.button = QPushButton("start")
        self.button.clicked.connect(self.start_stream)
        self.series = QLineSeries()
        self.series.setName("example_channel")
        
        # Creating QChartView
        self.chart_view = QChartView(self.chart)
        self.chart_view.setRenderHint(QPainter.Antialiasing)

        # QWidget Layout
        self.main_layout = QHBoxLayout()
        size = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)

        # Left layout
        size.setHorizontalStretch(1)
        self.button.setSizePolicy(size)
        self.main_layout.addWidget(self.button)

        # Right Layout
        size.setHorizontalStretch(4)
        self.chart_view.setSizePolicy(size)
        self.main_layout.addWidget(self.chart_view)

        self.setLayout(self.main_layout)
        
        self.axis_x = QDateTimeAxis()
        self.axis_x.setTickCount(10)
        self.axis_x.setFormat("dd.MM (h:mm)")
        self.axis_x.setTitleText("Date")
        self.chart.addAxis(self.axis_x, Qt.AlignBottom)
        self.series.attachAxis(self.axis_x)
        # Setting Y-axis
        self.axis_y = QValueAxis()
        self.axis_y.setTickCount(10)
        self.axis_y.setLabelFormat("%.2f")
        self.axis_y.setTitleText("Read Value")
        self.chart.addAxis(self.axis_y, Qt.AlignLeft)
        self.series.attachAxis(self.axis_y)
        
        self.chart.addSeries(self.series)
    
    def init_inlet(self):
        self.inlet = StreamInlet(resolve_stream('type', stream_name)[0])
        info = self.inlet.info()
        print(f"\nThe manufacturer is: {info.desc().child_value('manufacturer')}")
        print("The channel labels are listed below:")
        ch = info.desc().child("channels").child("channel")
        labels = []
        for _ in range(info.channel_count()):
            labels.append(ch.child_value('label'))
            ch = ch.next_sibling()
        print(f"  {', '.join(labels)}") 

        print("Now pulling samples...")
    
    @Slot()    
    def update_plot(self):
        """Pull data from the queue and update plot."""
        updated = False
        
        while not eeg_queue.empty():
            sample = eeg_queue.get()
            self.data = np.roll(self.data, -1)
            self.data[-1] = sample
            updated = True
        
        if updated:
            self.curve.setData(self.data)
        
    @Slot()
    def update_plot(self):
        self.series.clear()
        while count < BUFFER_SIZE:
            sample, timestamp = self.inlet.pull_sample()
            if timestamp == None:
                continue
            # print(timestamp, sample)
    
            x = int(sample[0])
            y = sample[3]
            self.series.append(x, y)
        print('samples processed')
        count += 1
     
    @Slot()
    def start_stream(self):
        self.init_inlet() 
        timer = QTimer(self)        
        timer.timeout.connect(self.update_plot)
        timer.start(2000)
        

if __name__ == "__main__":
    app = QApplication([])

    # websocket query the headset
    # print the headset id and name if available

    visualizer = EegVisualizer()
    window = MainWindow(visualizer)
    window.show()

    sys.exit(app.exec())