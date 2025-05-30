import numpy as np
import cv2
import pytest

from core.filter_base import FilterFactory

def sample_img():
    """Returns a small color image for filter testing."""
    return np.full((20, 20, 3), 127, dtype=np.uint8)

@pytest.mark.parametrize("filter_name", [
    "Adaptive Threshold", "Blur", "Brightness/Contrast", "Canny Edge", "Dilate",
    "Erode", "Gaussian Blur", "Median Blur", "MorphologyEx", "Resize", "Threshold"
])
def test_basic_filter_apply(filter_name):
    img = sample_img()
    filt = FilterFactory.create_filter(filter_name)
    params = {p['name']: p['default'] for p in filt.get_params_schema()}
    out = filt.apply(img, **params)
    assert out is not None
    assert isinstance(out, np.ndarray)
    assert out.shape[0] > 0 and out.shape[1] > 0

def test_invert_opencl_filter():
    img = sample_img()
    filt = FilterFactory.create_filter("Invert (OpenCL)")
    out = filt.apply(img)
    assert out is not None
    assert isinstance(out, np.ndarray)
