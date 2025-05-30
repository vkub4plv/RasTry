# filters/filter_morphology.py

"""
MorphologyExFilter: Morphological transforms using OpenCV.

Patterns Used:
- Strategy: Concrete operation.
- Factory Method: Registered with FilterFactory.
"""

import cv2
from core.filter_base import Filter, FilterFactory

class MorphologyExFilter(Filter):
    """
    Morphological operations filter (open, close, gradient, etc.).
    """

    def apply(self, image, op=2, kernel_size=3, shape=0, iterations=1):
        """
        Apply a selected morphological transformation.

        Args:
            image (np.ndarray): Input image.
            op (int): Operation type.
            kernel_size (int): Kernel size (odd).
            shape (int): Kernel shape.
            iterations (int): Number of times.

        Returns:
            np.ndarray: Result image.
        """
        op_map = {0: cv2.MORPH_ERODE, 1: cv2.MORPH_DILATE, 2: cv2.MORPH_OPEN,
                  3: cv2.MORPH_CLOSE, 4: cv2.MORPH_GRADIENT, 5: cv2.MORPH_TOPHAT, 6: cv2.MORPH_BLACKHAT}
        shape_map = {0: cv2.MORPH_RECT, 1: cv2.MORPH_CROSS, 2: cv2.MORPH_ELLIPSE}
        k = max(1, int(kernel_size))
        if k % 2 == 0:
            k += 1
        kernel = cv2.getStructuringElement(shape_map.get(shape, cv2.MORPH_RECT), (k, k))
        return cv2.morphologyEx(
            image,
            op_map.get(op, cv2.MORPH_OPEN),
            kernel,
            iterations=int(iterations)
        )

    def get_name(self):
        return "MorphologyEx"

    def get_params_schema(self):
        return [
            {"name": "op", "type": "enum", "default": 2, "label": "Operation",
             "choices": [
                 (0, "Erode"), (1, "Dilate"), (2, "Open"),
                 (3, "Close"), (4, "Gradient"), (5, "TopHat"), (6, "BlackHat")
             ]},
            {"name": "kernel_size", "type": "int", "default": 3, "min": 1, "max": 99, "step": 2, "label": "Kernel Size (odd)"},
            {"name": "shape", "type": "enum", "default": 0, "label": "Shape",
             "choices": [(0, "Rect"), (1, "Cross"), (2, "Ellipse")]},
            {"name": "iterations", "type": "int", "default": 1, "min": 1, "max": 10, "label": "Iterations"}
        ]

FilterFactory.register_filter(MorphologyExFilter)
