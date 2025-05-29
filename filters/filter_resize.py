import cv2
from core.filter_base import Filter, FilterFactory

class ResizeFilter(Filter):
    """Resize image (cv2.resize)."""
    def apply(self, image, fx=1.0, fy=1.0, interpolation=1):
        # interpolation: 0=INTER_NEAREST,1=INTER_LINEAR,2=INTER_CUBIC,
        #                3=INTER_AREA,4=INTER_LANCZOS4
        interps = [
            cv2.INTER_NEAREST,
            cv2.INTER_LINEAR,
            cv2.INTER_CUBIC,
            cv2.INTER_AREA,
            cv2.INTER_LANCZOS4
        ]
        idx = max(0, min(int(interpolation), len(interps) - 1))
        return cv2.resize(image, None, fx=fx, fy=fy, interpolation=interps[idx])

    def get_name(self):
        return "Resize"

    def get_params_schema(self):
        return [
            {
                "name": "fx", "type": "float", "default": 1.0, "min": 0.01, "max": 10.0,
                "label": "Scale X"
            },
            {
                "name": "fy", "type": "float", "default": 1.0, "min": 0.01, "max": 10.0,
                "label": "Scale Y"
            },
            {
                "name": "interpolation", "type": "enum", "default": 1,
                "label": "Interpolation",
                "choices": [
                    (0, "Nearest"),
                    (1, "Linear"),
                    (2, "Cubic"),
                    (3, "Area"),
                    (4, "Lanczos4")]
            },
        ]

FilterFactory.register_filter(ResizeFilter)
