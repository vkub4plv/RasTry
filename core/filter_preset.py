class FilterPreset:
    def __init__(self, filter_name, params=None):
        self.filter_name = filter_name
        self.params = params or {}

    def to_dict(self):
        return {"filter_name": self.filter_name, "params": self.params}

    @classmethod
    def from_dict(cls, d):
        return cls(d["filter_name"], d.get("params", {}))

class FilterStack:
    def __init__(self, presets=None):
        self.presets = presets or []

    def add_preset(self, preset):
        self.presets.append(preset)

    def to_dict(self):
        return {"presets": [p.to_dict() for p in self.presets]}

    @classmethod
    def from_dict(cls, d):
        return cls([FilterPreset.from_dict(x) for x in d.get("presets", [])])
