# filters/filter_gaussian_blur.py

"""
GaussianBlurFilter: Gaussian blur using OpenCV.

Patterns Used:
- Strategy: Concrete filter.
- Factory Method: Registered with FilterFactory.
"""

import cv2
from core.filter_base import Filter, FilterFactory

class GaussianBlurFilter(Filter):
    """
    Gaussian blur filter.
    """

    def apply(self, image, ksize=5):
        """
        Apply Gaussian blur.

        Args:
            image (np.ndarray): Input image.
            ksize (int): Kernel size (odd).

        Returns:
            np.ndarray: Blurred image.
        """
        ksize = max(1, int(ksize))
        if ksize % 2 == 0:
            ksize += 1
        return cv2.GaussianBlur(image, (ksize, ksize), 0)

    def get_name(self):
        return "Gaussian Blur"

    def get_params_schema(self):
        return [
            {'name': 'ksize', 'type': 'int', 'default': 5, 'min': 1, 'max': 99, 'step': 2, 'label': 'Kernel size'}
        ]

FilterFactory.register_filter(GaussianBlurFilter)
