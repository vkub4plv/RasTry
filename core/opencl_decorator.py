# core/opencl_decorator.py

"""
OpenCLDecorator: Decorator pattern for hardware-accelerated filter execution.

Patterns Used:
- Decorator: Adds OpenCL acceleration to filters without changing their interface.
- Adapter: Adapts filters to run either on GPU (if available) or fallback to CPU.
"""

import cv2
import numpy as np

class OpenCLDecorator:
    """
    Decorator for a Filter that attempts to use OpenCL acceleration
    (Transparent API/UMat in OpenCV), falling back to CPU as needed.

    This class does not alter the underlying filter's interface.
    """

    def __init__(self, inner_filter):
        """
        Args:
            inner_filter (Filter): The filter instance to be decorated.
        """
        self._inner = inner_filter

    def apply(self, img: np.ndarray, **params) -> np.ndarray:
        """
        Try to execute the filter using OpenCL (cv2.UMat) if supported,
        otherwise fallback to standard CPU path.

        Args:
            img (np.ndarray): The image to process.
            **params: Filter-specific parameters.

        Returns:
            np.ndarray: The processed image.
        """
        if cv2.ocl.haveOpenCL():
            try:
                # Attempt GPU path (Transparent API)
                u_in = cv2.UMat(img)
                u_out = self._inner.apply(u_in, **params)
                # If result is still a UMat, convert to ndarray
                if isinstance(u_out, cv2.UMat):
                    return u_out.get()
                return u_out
            except Exception:
                # Fallback on error (robust Decorator)
                pass
        # CPU fallback
        return self._inner.apply(img, **params)

    def get_params_schema(self):
        """Proxy method to inner filter's parameter schema."""
        return self._inner.get_params_schema()

    def get_name(self):
        """Proxy method to inner filter's name."""
        return self._inner.get_name()
