# filters/filter_invert_opencl.py

"""
InvertOpenCLFilter: Image inversion using PyOpenCL.

Patterns Used:
- Strategy: Implements a specific filter using OpenCL.
- Factory Method: Registered with FilterFactory.
"""

import numpy as np
import pyopencl as cl
from core.filter_base import Filter, FilterFactory

# PyOpenCL kernel and setup are module-level singletons
_ctx = cl.create_some_context()
_queue = cl.CommandQueue(_ctx)

_kernel_src = """
__kernel void invert(
    __global uchar *img,
    const int width,
    const int height,
    const int channels
) {
    int x = get_global_id(0);
    int y = get_global_id(1);
    int c = get_global_id(2);
    int idx = (y*width + x)*channels + c;
    img[idx] = 255 - img[idx];
}
"""
_prg = cl.Program(_ctx, _kernel_src).build()

class InvertOpenCLFilter(Filter):
    """
    Invert image colors using OpenCL for parallel computation.
    """
    use_custom_opencl = True

    def apply(self, image, **params):
        """
        Invert the image using GPU acceleration.

        Args:
            image (np.ndarray): Input image.

        Returns:
            np.ndarray: Inverted image.
        """
        h, w, ch = image.shape
        flat = image.ravel().astype(np.uint8)
        mf = cl.mem_flags
        buf = cl.Buffer(_ctx, mf.READ_WRITE | mf.COPY_HOST_PTR, hostbuf=flat)
        _prg.invert(_queue, (w, h, ch), None, buf, np.int32(w), np.int32(h), np.int32(ch))
        res = np.empty_like(flat)
        cl.enqueue_copy(_queue, res, buf)
        out = res.reshape((h, w, ch))
        if out.dtype != np.uint8:
            out = out.astype(np.uint8)
        if out.shape[2] > 3:
            out = out[:, :, :3]
        out = np.ascontiguousarray(out)
        return out

    def get_name(self):
        return "Invert (OpenCL)"

    def get_params_schema(self):
        return []

FilterFactory.register_filter(InvertOpenCLFilter)
