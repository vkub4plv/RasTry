import json
import os
from core.filter_preset import FilterPreset, FilterStack

class SettingsManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SettingsManager, cls).__new__(cls)
        return cls._instance

    def save_filter_stack(self, file_path, filter_stack: FilterStack):
        with open(file_path, "w") as f:
            json.dump(filter_stack.to_dict(), f, indent=2)

    def load_filter_stack(self, file_path):
        with open(file_path, "r") as f:
            d = json.load(f)
        return FilterStack.from_dict(d)
