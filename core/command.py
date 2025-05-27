from abc import ABC, abstractmethod
from core.filter_base import FilterFactory
from core.filter_preset import FilterPreset

class Command(ABC):
    @abstractmethod
    def execute(self):
        pass

    @abstractmethod
    def undo(self):
        pass

    @abstractmethod
    def to_dict(self):
        pass

    @classmethod
    @abstractmethod
    def from_dict(cls, d, image_document):
        pass

class CompositeFilterStackCommand(Command):
    def __init__(self, image_document, presets):
        self.image_document = image_document
        self.presets = presets
        self._prev_image = None
        self._next_image = None

    def execute(self):
        if self._prev_image is None:
            # first run: capture before-image and compute after-image
            self._prev_image = self.image_document.get_image().copy()
            img = self._prev_image.copy()
            for preset in self.presets:
                inst = FilterFactory.create_filter(preset.filter_name)
                img = inst.apply(img, **preset.params)
            self._next_image = img.copy()
            self.image_document.set_image(self._next_image)
        else:
            # redo: restore the computed after-image
            self.image_document.set_image(self._next_image)

    def undo(self):
        # restore the before-image
        self.image_document.set_image(self._prev_image)

    def to_dict(self):
        return {
            "type": "CompositeFilterStackCommand",
            "presets": [p.to_dict() for p in self.presets],
        }

    @classmethod
    def from_dict(cls, d, image_document):
        presets = [FilterPreset.from_dict(pd) for pd in d["presets"]]
        return cls(image_document, presets)