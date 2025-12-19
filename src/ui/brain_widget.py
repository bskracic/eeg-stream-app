from typing import Dict

from PySide6.QtWidgets import (
    QWidget,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsEllipseItem,
    QGraphicsTextItem,
    QVBoxLayout,
)
from PySide6.QtGui import QPixmap, QColor
from PySide6.QtCore import Qt, Slot

EEG_COORDS = {
    "AF4": (-0.15, 0.7), "AF3": (0.15, 0.7),
    "F8": (-0.5, 0.45), "F7": (0.5, 0.45),
    "F4": (-0.2, 0.4), "F3": (0.2, 0.4),
    "FC6": (-0.4, 0.2), "FC5": (0.4, 0.2),
    "T8": (-0.6, 0.05), "T7": (0.6, 0.05),
    "P8": (-0.55, -0.4), "P7": (0.55, -0.4),
    "O2": (-0.15, -0.7), "O1": (0.15, -0.7),
}


class ChannelNode(QGraphicsEllipseItem):
    def __init__(self, x, y, radius, channel):
        super().__init__(-radius / 2, -radius / 2, radius, radius)
        self.setPos(x, y)
        self.setBrush(Qt.darkBlue)
        self.setPen(Qt.NoPen)
        self.radius = radius

        self.channel = channel

        self.text = QGraphicsTextItem(self)
        self.text.setDefaultTextColor(Qt.white)
        self.text.setScale(1.5)

        self.update_value(0)

    def update_value(self, value: int):
        self.text.setPlainText(f"{self.channel}\n{value}")
        rect = self.rect()
        text_rect = self.text.boundingRect()
        self.text.setPos(
            rect.width() / 2 - text_rect.width() / 2 - self.radius / 2 - 10,
            rect.height() / 2 - text_rect.height() / 2 - self.radius / 2 - 10,
        )

        value = max(1, min(100, value))
        t = (value - 1) / 99.0

        r = int(144 + t * (139 - 144))
        g = int(238 + t * (0 - 238))
        b = int(144 + t * (0 - 144))

        color = QColor(r, g, b)
        self.setBrush(color)



BRAIN_IMAGE_PATH = 'resources/brain.png'
HEIGHT = 900
WIDTH = 972

class BrainWidget(QWidget):
    def __init__(self):
        super().__init__()

        pixmap = QPixmap(BRAIN_IMAGE_PATH).scaled(
            WIDTH,
            HEIGHT,
            Qt.IgnoreAspectRatio,
            Qt.SmoothTransformation
        )

        self.scene = QGraphicsScene()
        self.bg_item = self.scene.addPixmap(pixmap)
        self.bg_item.setZValue(-1)

        # Scene matches scaled image exactly
        self.scene.setSceneRect(0, 0, WIDTH, HEIGHT)

        self.view = QGraphicsView(self.scene)
        self.view.setSceneRect(self.scene.sceneRect())

        # Disable scrollbars
        self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.view.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        # Fix sizes everywhere
        self.view.setFixedSize(WIDTH, HEIGHT)
        self.setFixedSize(WIDTH, HEIGHT)

        self.nodes = {}
        self._create_nodes()

        layout = QVBoxLayout(self)
        layout.addWidget(self.view)

    def _create_nodes(self):
        rect = self.view.sceneRect()
        radius = 75

        for channel, (xn, yn) in EEG_COORDS.items():
            x = ((xn + 1) * rect.width() + 2 * rect.left()) / 2
            y = ((yn + 1) * rect.height() + 2 * rect.top()) / 2

            node = ChannelNode(x, y, radius, channel)
            self.scene.addItem(node)
            self.nodes[channel] = node

    @Slot()
    def update_visualization(self, data: Dict[str, float]):
        for channel, value in data.items():
            node = self.nodes.get(channel)
            if node is not None:
                node.update_value(value)
