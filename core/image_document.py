import cv2

class ImageDocument:
    def __init__(self):
        self._image = None
        self._file_path = None

    def load_image(self, file_path):
        self._image = cv2.imread(file_path)
        self._file_path = file_path

    def save_image(self, file_path=None):
        if self._image is None:
            raise ValueError("No image loaded.")
        cv2.imwrite(file_path or self._file_path, self._image)

    def get_image(self):
        return self._image

    def set_image(self, image):
        self._image = image

    def get_file_path(self):
        return self._file_path

    def to_dict(self):
        return {"file_path": self._file_path}

    def from_dict(self, d):
        if "file_path" in d:
            self.load_image(d["file_path"])
