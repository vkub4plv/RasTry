# main.py

"""
Main entry point for the RasTry image processing application.

Patterns Used:
- Facade: QApplication provides a simplified interface for event handling.
- Singleton: QApplication must only have a single instance.
- Initialization on Demand: Imports, then launches the main window only when run directly.
"""

import sys
import cv2

# Enable OpenCL in OpenCV if available (Hardware Acceleration Facade)
cv2.ocl.setUseOpenCL(True)
if cv2.ocl.haveOpenCL():
    print("✅ OpenCL is available")
else:
    print("⚠️ OpenCL NOT available — falling back to CPU")

# Ensure all filter modules are imported and registered before main window loads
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

def main():
    """
    Create and execute the application.
    """
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
