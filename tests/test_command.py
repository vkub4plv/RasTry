from core.command import CompositeFilterStackCommand
from core.image_document import ImageDocument
from core.filter_preset import FilterPreset
import numpy as np

def test_command_exec_undo():
    img_doc = ImageDocument()
    img = np.zeros((5,5,3), dtype=np.uint8)
    img[2,2] = 255  # set center pixel to white
    img_doc.set_image(img)
    old = img_doc.get_image().copy()
    presets = [FilterPreset("Blur", {"ksize": 3})]
    cmd = CompositeFilterStackCommand(img_doc, presets)
    cmd.execute()
    assert not np.array_equal(img_doc.get_image(), old)
    cmd.undo()
    assert np.array_equal(img_doc.get_image(), old)

