# filters/filter_brightness_contrast.py

"""
BrightnessContrastFilter: Adjusts brightness and contrast.

Patterns Used:
- Strategy: Concrete filter.
- Factory Method: Registered with FilterFactory.
"""

import cv2
from core.filter_base import Filter, FilterFactory

class BrightnessContrastFilter(Filter):
    """
    Adjusts brightness and contrast of an image.
    """

    def apply(self, image, brightness=0, contrast=0):
        """
        Apply brightness and contrast adjustment.

        Args:
            image (np.ndarray): Input image.
            brightness (int): Shift (-127 to 127).
            contrast (int): Scale (-127 to 127).

        Returns:
            np.ndarray: Adjusted image.
        """
        beta = brightness
        alpha = (contrast + 127) / 127 if contrast >= 0 else 1.0 + (contrast / 127)
        return cv2.convertScaleAbs(image, alpha=alpha, beta=beta)

    def get_name(self):
        return "Brightness/Contrast"

    def get_params_schema(self):
        return [
            {'name': 'brightness', 'type': 'int', 'default': 0, 'min': -127, 'max': 127, 'label': 'Brightness'},
            {'name': 'contrast', 'type': 'int', 'default': 0, 'min': -127, 'max': 127, 'label': 'Contrast'},
        ]

FilterFactory.register_filter(BrightnessContrastFilter)
