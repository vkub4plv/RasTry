from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt

class ScaledLabel(QLabel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._orig_pixmap = None

    def setPixmap(self, pixmap):
        # store the full-size pixmap
        self._orig_pixmap = pixmap
        self._rescale()

    def resizeEvent(self, event):
        # whenever the label itself is resized, rescale
        self._rescale()
        super().resizeEvent(event)

    def _rescale(self):
        if self._orig_pixmap:
            scaled = self._orig_pixmap.scaled(
                self.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            super().setPixmap(scaled)