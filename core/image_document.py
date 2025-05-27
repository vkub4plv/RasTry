import cv2
import os
import numpy as np
from PIL import Image

class ImageDocument:
    def __init__(self):
        self._image = None
        self._file_path = None

    def load_image(self, file_path):
        ext = os.path.splitext(file_path)[1].lower()
        # OpenCV handles most; Pillow for TIFF/GIF
        if ext in ('.tiff', '.tif', '.gif'):
            pil = Image.open(file_path)
            # If GIF, just grab the first frame
            pil = pil.convert("RGB")
            arr = np.array(pil)
            # convert RGB→BGR for consistency with OpenCV
            self._image = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
        else:
            # cv2.IMREAD_UNCHANGED to preserve alpha if any
            self._image = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)
        self._file_path = file_path

    def save_image(self, file_path=None):
        if self._image is None:
            raise ValueError("No image loaded.")
        out_path = file_path or self._file_path
        ext = os.path.splitext(out_path)[1].lower()

        # Pillow for formats OpenCV doesn't write well (e.g. GIF)
        if ext in ('.gif',):
            # convert BGR→RGB for Pillow
            rgb = cv2.cvtColor(self._image, cv2.COLOR_BGR2RGB)
            pil = Image.fromarray(rgb)
            pil.save(out_path, format='GIF')
        else:
            # OpenCV can handle PNG, JPG, BMP, TIFF
            cv2.imwrite(out_path, self._image)

        self._file_path = out_path

    def get_image(self):
        return self._image

    def set_image(self, image):
        self._image = image

    def get_file_path(self):
        return self._file_path

    def to_dict(self):
        return {"file_path": self._file_path}

    def from_dict(self, d):
        if "file_path" in d:
            self.load_image(d["file_path"])
