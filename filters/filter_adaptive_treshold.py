# filters/filter_adaptive_treshold.py

"""
AdaptiveThresholdFilter: Adaptive thresholding using OpenCV.

Patterns Used:
- Strategy: Concrete filter operation.
- Factory Method: Registered with FilterFactory for dynamic creation.
"""

import cv2
from core.filter_base import Filter, FilterFactory

class AdaptiveThresholdFilter(Filter):
    """
    Concrete filter for adaptive thresholding using OpenCV's cv2.adaptiveThreshold.
    """

    def apply(self, image, maxval=255, adaptive_method=0, threshold_type=0, block_size=11, C=2):
        """
        Apply adaptive thresholding to the input image.

        Args:
            image (np.ndarray): Input image (expects BGR or grayscale).
            maxval (int): Maximum value for thresholded pixels.
            adaptive_method (int): 0 for mean, 1 for Gaussian.
            threshold_type (int): 0 for binary, 1 for binary inverse.
            block_size (int): Odd window size (>=3).
            C (float): Constant subtracted from the mean.

        Returns:
            np.ndarray: Thresholded image (BGR).
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        methods = [cv2.ADAPTIVE_THRESH_MEAN_C, cv2.ADAPTIVE_THRESH_GAUSSIAN_C]
        types = [cv2.THRESH_BINARY, cv2.THRESH_BINARY_INV]
        bs = int(block_size)
        if bs % 2 == 0:
            bs += 1  # Ensure odd
        dst = cv2.adaptiveThreshold(gray, maxval, methods[adaptive_method],
                                    types[threshold_type], bs, C)
        return cv2.cvtColor(dst, cv2.COLOR_GRAY2BGR)

    def get_name(self):
        """Return the display name for this filter."""
        return "Adaptive Threshold"

    def get_params_schema(self):
        """Describe UI for this filter's parameters."""
        return [
            {"name": "maxval", "type": "int", "default": 255, "min": 1, "max": 255, "label": "Max Value"},
            {"name": "adaptive_method", "type": "enum", "default": 0,
             "label": "Method", "choices": [(0, "Mean"), (1, "Gaussian")]},
            {"name": "threshold_type", "type": "enum", "default": 0,
             "label": "Type", "choices": [(0, "Binary"), (1, "Binary Inv")]},
            {"name": "block_size", "type": "int", "default": 11, "min": 3, "max": 99, "step": 2, "label": "Block Size (odd)"},
            {"name": "C", "type": "float", "default": 2, "min": -50, "max": 50, "label": "C"}
        ]

# Register with the factory
FilterFactory.register_filter(AdaptiveThresholdFilter)
