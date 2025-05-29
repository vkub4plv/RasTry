import cv2

cv2.ocl.setUseOpenCL(True)
if cv2.ocl.haveOpenCL():
    print("✅ OpenCL is available")
else:
    print("⚠️ OpenCL NOT available — falling back to CPU")

import filters.filter_adaptive_treshold
import filters.filter_blur
import filters.filter_brightness_contrast
import filters.filter_canny_edge
import filters.filter_dilate
import filters.filter_erode
import filters.filter_gaussian_blur
import filters.filter_invert_opencl
import filters.filter_median_blur
import filters.filter_morphology
import filters.filter_resize
import filters.filter_treshold

from gui.main_window import MainWindow
from PyQt5.QtWidgets import QApplication
import sys

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
