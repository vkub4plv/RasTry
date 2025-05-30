# core/settings_manager.py

"""
SettingsManager: Singleton for managing app settings and filter queue persistence.

Patterns Used:
- Singleton: Ensures only one instance manages global settings.
- Proxy/Facade: Provides simplified interface for filter queue (preset stack) save/load.
"""

import json
import os
from core.filter_preset import FilterPreset, FilterStack

class SettingsManager:
    """
    Singleton class to manage settings and filter stack serialization.
    """

    _instance = None

    def __new__(cls):
        """
        Ensure only one instance exists (Singleton pattern).
        """
        if cls._instance is None:
            cls._instance = super(SettingsManager, cls).__new__(cls)
        return cls._instance

    def save_filter_stack(self, file_path, filter_stack: FilterStack):
        """
        Save the filter stack (queue of presets) to disk as JSON.

        Args:
            file_path (str): Path to save the file.
            filter_stack (FilterStack): Stack to serialize.
        """
        with open(file_path, "w") as f:
            json.dump(filter_stack.to_dict(), f, indent=2)

    def load_filter_stack(self, file_path):
        """
        Load a filter stack from a JSON file.

        Args:
            file_path (str): Path to JSON file.

        Returns:
            FilterStack: Loaded stack of presets.
        """
        with open(file_path, "r") as f:
            d = json.load(f)
        return FilterStack.from_dict(d)
