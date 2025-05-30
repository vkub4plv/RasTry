# filters/filter_canny_edge.py

"""
CannyEdgeFilter: Edge detection with Canny.

Patterns Used:
- Strategy: Encapsulates Canny edge operation.
- Factory Method: Registered with FilterFactory.
"""

import cv2
from core.filter_base import Filter, FilterFactory

class CannyEdgeFilter(Filter):
    """
    Canny edge detection filter.
    """

    def apply(self, image, threshold1=100, threshold2=200):
        """
        Apply Canny edge detection.

        Args:
            image (np.ndarray): Input image.
            threshold1 (int): Lower threshold.
            threshold2 (int): Upper threshold.

        Returns:
            np.ndarray: Edge image in BGR format.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, threshold1, threshold2)
        return cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)

    def get_name(self):
        return "Canny Edge"

    def get_params_schema(self):
        return [
            {'name': 'threshold1', 'type': 'int', 'default': 100, 'min': 0, 'max': 500, 'label': 'Threshold 1'},
            {'name': 'threshold2', 'type': 'int', 'default': 200, 'min': 0, 'max': 500, 'label': 'Threshold 2'},
        ]

FilterFactory.register_filter(CannyEdgeFilter)
