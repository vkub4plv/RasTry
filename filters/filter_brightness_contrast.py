import cv2
from core.filter_base import Filter, FilterFactory

class BrightnessContrastFilter(Filter):
    """Brightness and Contrast adjustment (cv2.convertScaleAbs)."""
    def apply(self, image, brightness=0, contrast=0):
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
