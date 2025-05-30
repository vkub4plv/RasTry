# filters/filter_treshold.py

"""
ThresholdFilter: Fixed-level thresholding.

Patterns Used:
- Strategy: Implements thresholding.
- Factory Method: Registered with FilterFactory.
"""

import cv2
from core.filter_base import Filter, FilterFactory

class ThresholdFilter(Filter):
    """
    Fixed-level thresholding filter.
    """

    def apply(self, image, thresh=128, maxval=255, type=0):
        """
        Apply thresholding.

        Args:
            image (np.ndarray): Input image.
            thresh (int): Threshold value.
            maxval (int): Maximum value.
            type (int): Threshold type.

        Returns:
            np.ndarray: Thresholded image (BGR if input is BGR).
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image
        _, dst = cv2.threshold(gray, thresh, maxval, type)
        return cv2.cvtColor(dst, cv2.COLOR_GRAY2BGR) if image.ndim == 3 else dst

    def get_name(self):
        return "Threshold"

    def get_params_schema(self):
        return [
            {"name": "thresh", "type": "int", "default": 128, "min": 0, "max": 255, "label": "Threshold"},
            {"name": "maxval", "type": "int", "default": 255, "min": 1, "max": 255, "label": "Max Value"},
            {"name": "type", "type": "enum", "default": 0, "label": "Type",
             "choices": [
                 (0, "BINARY"), (1, "BINARY_INV"), (2, "TRUNC"),
                 (3, "TOZERO"), (4, "TOZERO_INV")
             ]}
        ]

FilterFactory.register_filter(ThresholdFilter)
