# core/filter_preset.py

"""
FilterPreset and FilterStack: Composite pattern for filter queue and presets.

Patterns Used:
- Composite: FilterStack composes multiple FilterPresets into a batch operation.
- Data Transfer Object (DTO): FilterPreset is a simple data holder.
"""

class FilterPreset:
    """
    Value object representing a specific filter with its parameters.

    Patterns:
        - DTO (Data Transfer Object)
    """
    def __init__(self, filter_name, params=None):
        """
        Args:
            filter_name (str): The name of the filter.
            params (dict): Parameters for the filter.
        """
        self.filter_name = filter_name
        self.params = params or {}

    def to_dict(self):
        """
        Serialize the FilterPreset to a dictionary.

        Returns:
            dict: Serializable dictionary of filter name and params.
        """
        return {"filter_name": self.filter_name, "params": self.params}

    @classmethod
    def from_dict(cls, d):
        """
        Create a FilterPreset from a dictionary.

        Args:
            d (dict): Serialized dictionary.

        Returns:
            FilterPreset: New instance from serialized data.
        """
        return cls(d["filter_name"], d.get("params", {}))


class FilterStack:
    """
    Composite object representing a stack (queue) of FilterPresets.

    Patterns:
        - Composite (collection of FilterPreset/leafs)
    """
    def __init__(self, presets=None):
        """
        Args:
            presets (list): List of FilterPreset instances.
        """
        self.presets = presets or []

    def add_preset(self, preset):
        """
        Add a FilterPreset to the stack.

        Args:
            preset (FilterPreset): FilterPreset to add.
        """
        self.presets.append(preset)

    def to_dict(self):
        """
        Serialize the FilterStack to a dictionary.

        Returns:
            dict: Serializable dict containing all presets.
        """
        return {"presets": [p.to_dict() for p in self.presets]}

    @classmethod
    def from_dict(cls, d):
        """
        Create a FilterStack from a dictionary.

        Args:
            d (dict): Serialized dictionary.

        Returns:
            FilterStack: New instance from serialized data.
        """
        return cls([FilterPreset.from_dict(x) for x in d.get("presets", [])])
