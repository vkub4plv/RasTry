import pytest
from PyQt5.QtWidgets import QApplication
from gui.main_window import MainWindow
import sys

@pytest.fixture
def app():
    """PyQt5 QApplication fixture for testing."""
    app = QApplication.instance()
    if not app:
        app = QApplication(sys.argv)
    yield app

def test_mainwindow_basic_smoke(qtbot, app):
    """Smoke test: can create and close the window."""
    window = MainWindow()
    qtbot.addWidget(window)
    window.close()

def test_add_filter_to_queue_logic(qtbot, app):
    """Test adding a filter through the MainWindow logic (not real UI clicks)."""
    window = MainWindow()
    qtbot.addWidget(window)
    # Pretend an image is loaded
    import numpy as np
    from core.image_document import ImageDocument
    img = np.random.randint(0, 255, (20, 20, 3), dtype=np.uint8)
    window.image_doc.set_image(img)
    window._committed_image = img.copy()
    window.filter_combo.setCurrentText("Blur")
    # Manually set default params if needed (simulate the user clicking OK)
    if window.param_widgets:
        for widget in window.param_widgets.values():
            if hasattr(widget, 'setValue'):
                widget.setValue(3)
    # Simulate clicking 'add to queue'
    window.add_filter_to_queue()
    assert len(window.filter_queue) == 1
    # Now apply filters
    window.apply_queue()
    assert window.history.can_undo()
    window.close()