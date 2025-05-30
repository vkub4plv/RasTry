# core/command.py

"""
Command pattern for undoable image operations.

Patterns Used:
- Command: Each operation (filter stack application) is encapsulated as an object.
- Composite: CompositeFilterStackCommand applies multiple filters as a single command.
- Factory: Used when deserializing from dict.
"""

from abc import ABC, abstractmethod
from core.filter_base import FilterFactory
from core.filter_preset import FilterPreset

class Command(ABC):
    """
    Abstract base class for commands.
    Used for undoable/redoable operations on the image document.

    Pattern: Command
    """
    @abstractmethod
    def execute(self):
        """
        Execute the operation.
        """
        pass

    @abstractmethod
    def undo(self):
        """
        Undo the operation, restoring previous state.
        """
        pass

    @abstractmethod
    def to_dict(self):
        """
        Serialize the command for persistence.
        """
        pass

    @classmethod
    @abstractmethod
    def from_dict(cls, d, image_document):
        """
        Reconstruct command from serialized form.
        """
        pass

class CompositeFilterStackCommand(Command):
    """
    Command that applies a stack of filters as a single operation.

    Patterns:
        - Command
        - Composite (applies multiple presets/filters)
    """
    def __init__(self, image_document, presets):
        """
        Args:
            image_document (ImageDocument): The document to operate on.
            presets (list of FilterPreset): The filter presets to apply.
        """
        self.image_document = image_document
        self.presets = presets
        self._prev_image = None
        self._next_image = None

    def execute(self):
        """
        Apply the stack of filters to the image document.
        Caches before/after state for undo/redo.
        """
        if self._prev_image is None:
            # First run: capture before-image and compute after-image
            self._prev_image = self.image_document.get_image().copy()
            img = self._prev_image.copy()
            for preset in self.presets:
                inst = FilterFactory.create_filter(preset.filter_name)
                img = inst.apply(img, **preset.params)
            self._next_image = img.copy()
            self.image_document.set_image(self._next_image)
        else:
            # Redo: restore the previously computed image
            self.image_document.set_image(self._next_image)

    def undo(self):
        """
        Restore the previous image (before this command was executed).
        """
        self.image_document.set_image(self._prev_image)

    def to_dict(self):
        """
        Serialize this command.

        Returns:
            dict: Serialized form including filter presets.
        """
        return {
            "type": "CompositeFilterStackCommand",
            "presets": [p.to_dict() for p in self.presets],
        }

    @classmethod
    def from_dict(cls, d, image_document):
        """
        Deserialize command from a dictionary.

        Args:
            d (dict): Serialized dict.
            image_document (ImageDocument): Document to operate on.

        Returns:
            CompositeFilterStackCommand: Reconstructed command.
        """
        presets = [FilterPreset.from_dict(pd) for pd in d["presets"]]
        return cls(image_document, presets)
