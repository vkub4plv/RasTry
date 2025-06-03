# core/image_document.py

"""
ImageDocument: Proxy and DTO for image file and data management.

Patterns Used:
- Proxy: Encapsulates access and modification to the underlying image resource.
- Data Transfer Object (DTO): Holds data, file path, and operations.
"""

import cv2
import os
import numpy as np
from PIL import Image

class ImageDocument:
    """
    Encapsulates an image (as a NumPy array), its file path, and provides IO methods.

    Patterns:
        - Proxy: Hides complexity of file IO and image conversion.
        - DTO: Simple container for image data.
    """

    def __init__(self):
        """Initialize with no image loaded."""
        self._image = None
        self._file_path = None

    def load_image(self, file_path):
        """
        Load an image from disk and store it.

        Args:
            file_path (str): Path to the image file.
        """
        ext = os.path.splitext(file_path)[1].lower()
        # OpenCV handles most formats; Pillow for TIFF/GIF
        if ext in ('.tiff', '.tif', '.gif'):
            pil = Image.open(file_path)
            # If GIF, just grab the first frame and convert to RGB
            pil = pil.convert("RGB")
            arr = np.array(pil)
            # Convert RGB→BGR for consistency with OpenCV
            self._image = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
        else:
            # cv2.IMREAD_UNCHANGED preserves alpha if present
            self._image = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)
        self._file_path = file_path

    def save_image(self, file_path=None):
        """
        Save the currently loaded image to disk.

        Args:
            file_path (str): Optional output path. Uses last loaded path if None.
        """
        if self._image is None:
            raise ValueError("No image loaded.")
        out_path = file_path or self._file_path
        ext = os.path.splitext(out_path)[1].lower()
        img_to_save = self._image
        if img_to_save.ndim == 3 and img_to_save.shape[2] > 3 and ext not in ['.png']:
            img_to_save = img_to_save[:, :, :3]
        # Pillow for GIF, otherwise OpenCV
        if ext in ('.gif',):
            rgb = cv2.cvtColor(img_to_save, cv2.COLOR_BGR2RGB)
            pil = Image.fromarray(rgb)
            pil.save(out_path, format='GIF')
        else:
            cv2.imwrite(out_path, img_to_save)
        self._file_path = out_path

    def get_image(self):
        """
        Get the underlying NumPy image.

        Returns:
            np.ndarray: The image, or None if not loaded.
        """
        return self._image

    def set_image(self, image):
        """
        Replace the image with a new one.

        Args:
            image (np.ndarray): The new image.
        """
        self._image = image

    def get_file_path(self):
        """
        Get the current file path.

        Returns:
            str: File path, or None if not loaded.
        """
        return self._file_path

    def to_dict(self):
        """
        Serialize the document to a dictionary.

        Returns:
            dict: Dict with file_path only (for now).
        """
        return {"file_path": self._file_path}

    def from_dict(self, d):
        """
        Deserialize and load image from dict data.

        Args:
            d (dict): Dict with 'file_path'.
        """
        if "file_path" in d:
            self.load_image(d["file_path"])
