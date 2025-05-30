# filters/filter_blur.py

"""
BlurFilter: Uniform blur filter using OpenCV.

Patterns Used:
- Strategy: Encapsulates a specific filter operation.
- Factory Method: Registered with FilterFactory.
"""

import cv2
from core.filter_base import Filter, FilterFactory

class BlurFilter(Filter):
    """
    Applies a uniform blur to the image.
    """

    def apply(self, image, ksize=5):
        """
        Apply a uniform blur (cv2.blur).

        Args:
            image (np.ndarray): Input image.
            ksize (int): Kernel size (must be >= 1).

        Returns:
            np.ndarray: Blurred image.
        """
        k = max(1, int(ksize))
        return cv2.blur(image, (k, k))

    def get_name(self):
        return "Blur"

    def get_params_schema(self):
        return [
            {"name": "ksize", "type": "int", "default": 5, "min": 1, "max": 99, "step": 2, "label": "Kernel Size"}
        ]

FilterFactory.register_filter(BlurFilter)
