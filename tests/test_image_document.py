from core.image_document import ImageDocument
import numpy as np
import os

def test_set_and_get_image(tmp_path):
    img = np.ones((5,5,3), dtype=np.uint8) * 255
    doc = ImageDocument()
    doc.set_image(img)
    assert np.allclose(doc.get_image(), img)
    testfile = tmp_path / "test.png"
    doc.save_image(str(testfile))
    doc.load_image(str(testfile))
    assert doc.get_image().shape == img.shape
