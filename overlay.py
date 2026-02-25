from PySide6.QtWidgets import QWidget, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QImage


class OverlayWindow(QWidget):

    def __init__(self, config):
        super().__init__()
        self.config = config

        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.WindowStaysOnTopHint
        )

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        overlay_cfg = config["overlay"]

        if overlay_cfg["fullscreen"]:
            self.showFullScreen()
        else:
            self.setGeometry(
                overlay_cfg["x"],
                overlay_cfg["y"],
                overlay_cfg["width"],
                overlay_cfg["height"]
            )
            self.setWindowOpacity(overlay_cfg["opacity"])
            self.show()

    def update_frame(self, frame):
        h, w, ch = frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(frame.data, w, h, bytes_per_line, QImage.Format.Format_BGR888)
        pixmap = QPixmap.fromImage(qt_image)
        self.label.setPixmap(pixmap)
        self.label.resize(self.size())