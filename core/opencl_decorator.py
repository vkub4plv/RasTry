import cv2
import numpy as np

class OpenCLDecorator:
    """
    Wraps a filter so that .apply(img, **p) will:
      • Try a UMat→GPU path if OpenCL is enabled,
      • Otherwise fall back to plain ndarray→CPU.
    """
    def __init__(self, inner_filter):
        self._inner = inner_filter

    def apply(self, img: np.ndarray, **params) -> np.ndarray:
        # GPU path
        if cv2.ocl.haveOpenCL():
            try:
                # print(f"[T-API] {self._inner.get_name()} → GPU")
                u_in = cv2.UMat(img)
                u_out = self._inner.apply(u_in, **params)
                # if the filter returned UMat, download it:
                if isinstance(u_out, cv2.UMat):
                    return u_out.get()
                # else assume ndarray
                return u_out
            except Exception:
                # fallback on any error
                pass

        # CPU fallback
        return self._inner.apply(img, **params)

    def get_params_schema(self):
        return self._inner.get_params_schema()

    def get_name(self):
        return self._inner.get_name()
