# filters/filter_dilate.py

"""
DilateFilter: Morphological dilation.

Patterns Used:
- Strategy: Concrete morphological operation.
- Factory Method: Registered with FilterFactory.
"""

import cv2
from core.filter_base import Filter, FilterFactory

class DilateFilter(Filter):
    """
    Morphological dilation filter.
    """

    def apply(self, image, kernel_size=3, shape=0, iterations=1):
        """
        Apply dilation.

        Args:
            image (np.ndarray): Input image.
            kernel_size (int): Kernel size (odd).
            shape (int): 0=Rect, 1=Cross, 2=Ellipse.
            iterations (int): Number of times.

        Returns:
            np.ndarray: Dilated image.
        """
        k = max(1, int(kernel_size))
        if k % 2 == 0:
            k += 1
        shape_map = {0: cv2.MORPH_RECT, 1: cv2.MORPH_CROSS, 2: cv2.MORPH_ELLIPSE}
        kernel = cv2.getStructuringElement(shape_map.get(shape, cv2.MORPH_RECT), (k, k))
        return cv2.dilate(image, kernel, iterations=int(iterations))

    def get_name(self):
        return "Dilate"

    def get_params_schema(self):
        return [
            {"name": "kernel_size", "type": "int", "default": 3, "min": 1, "max": 99, "step": 2, "label": "Kernel Size"},
            {"name": "shape", "type": "enum", "default": 0, "label": "Shape", "choices": [(0, "Rect"), (1, "Cross"), (2, "Ellipse")]},
            {"name": "iterations", "type": "int", "default": 1, "min": 1, "max": 10, "label": "Iterations"}
        ]

FilterFactory.register_filter(DilateFilter)
