# gui/widgets.py

"""
Custom widgets for the GUI.

Patterns Used:
- Adapter: ScaledLabel adapts QLabel to handle dynamic pixmap scaling.
"""

from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt

class ScaledLabel(QLabel):
    """
    QLabel subclass that automatically rescales its pixmap to fit the widget.

    Pattern:
        - Adapter: Adapts QLabel for custom scaling behavior.
    """

    def __init__(self, *args, **kwargs):
        """
        Initialize the ScaledLabel.

        Args:
            *args: Passed to QLabel.
            **kwargs: Passed to QLabel.
        """
        super().__init__(*args, **kwargs)
        self._orig_pixmap = None

    def setPixmap(self, pixmap):
        """
        Store the full-size pixmap and display a scaled version.

        Args:
            pixmap (QPixmap): The image to display.
        """
        self._orig_pixmap = pixmap
        self._rescale()

    def resizeEvent(self, event):
        """
        Rescale the pixmap when the widget is resized.

        Args:
            event (QResizeEvent): Resize event.
        """
        self._rescale()
        super().resizeEvent(event)

    def _rescale(self):
        """
        Internal: Rescales the pixmap to fit current label size.
        """
        if self._orig_pixmap:
            scaled = self._orig_pixmap.scaled(
                self.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            super().setPixmap(scaled)
