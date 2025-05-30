from core.history_manager import HistoryManager
from core.command import CompositeFilterStackCommand
from core.image_document import ImageDocument
from core.filter_preset import FilterPreset

import numpy as np

def test_history_undo_redo():
    img_doc = ImageDocument()
    img_doc.set_image(np.ones((10,10,3), dtype=np.uint8)*127)
    history = HistoryManager()
    presets = [FilterPreset("Blur", {"ksize": 3})]
    cmd = CompositeFilterStackCommand(img_doc, presets)
    history.do(cmd)
    assert history.can_undo()
    assert not history.can_redo()
    history.undo()
    assert history.can_redo()
    history.redo()
    assert history.can_undo()
