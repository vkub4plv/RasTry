import cv2
from core.filter_base import Filter, FilterFactory

class MedianBlurFilter(Filter):
    """Median blur (cv2.medianBlur)."""
    def apply(self, image, ksize=5):
        k = max(1, int(ksize))
        if k % 2 == 0:
            k += 1
        return cv2.medianBlur(image, k)

    def get_name(self):
        return "Median Blur"

    def get_params_schema(self):
        return [
            {
                "name": "ksize",
                "type": "int",
                "default": 5,
                "min": 1,
                "max": 99,
                "step": 2,
                "label": "Kernel Size (odd)"
            }
        ]

FilterFactory.register_filter(MedianBlurFilter)
