import cv2
from core.filter_base import Filter, FilterFactory

class BlurFilter(Filter):
    """Uniform blur (cv2.blur)."""
    def apply(self, image, ksize=5):
        k = max(1, int(ksize))
        return cv2.blur(image, (k, k))

    def get_name(self):
        return "Blur"

    def get_params_schema(self):
        return [
            {
                "name": "ksize",
                "type": "int",
                "default": 5,
                "min": 1,
                "max": 99,
                "step": 2,
                "label": "Kernel Size"
            }
        ]

FilterFactory.register_filter(BlurFilter)
