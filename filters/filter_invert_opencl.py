import numpy as np
import pyopencl as cl
from core.filter_base import Filter, FilterFactory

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
    use_custom_opencl = True

    def apply(self, image, **params):
        h, w, ch = image.shape
        flat = image.ravel().astype(np.uint8)

        mf = cl.mem_flags
        buf = cl.Buffer(_ctx, mf.READ_WRITE | mf.COPY_HOST_PTR, hostbuf=flat)
        _prg.invert(_queue, (w, h, ch), None,
                    buf,
                    np.int32(w), np.int32(h), np.int32(ch))
        res = np.empty_like(flat)
        cl.enqueue_copy(_queue, res, buf)
        return res.reshape((h, w, ch))

    def get_name(self):
        return "Invert (OpenCL)"

    def get_params_schema(self):
        return []

FilterFactory.register_filter(InvertOpenCLFilter)
