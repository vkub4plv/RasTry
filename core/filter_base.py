# core/filter_base.py

"""
Filter interface and Factory for the image processing pipeline.

Patterns Used:
- Strategy (each filter encapsulates a specific operation)
- Factory Method / Abstract Factory (FilterFactory for filter creation)
- Decorator (OpenCLDecorator wraps filters for hardware acceleration)
"""

from abc import ABC, abstractmethod

class Filter(ABC):
    """
    Abstract base class for image filters.
    Defines the interface for all concrete filter strategies.
    """
    @abstractmethod
    def apply(self, image, **kwargs):
        """
        Apply the filter to an image.

        Args:
            image: The input image (NumPy array).
            **kwargs: Filter-specific parameters.

        Returns:
            The processed image (NumPy array).
        """
        pass

    @abstractmethod
    def get_name(self):
        """
        Returns the display name of the filter.
        """
        pass

    @abstractmethod
    def get_params_schema(self):
        """
        Returns a list of parameter definitions required by this filter.

        Returns:
            List[dict]: Each dict describes a parameter's name, type, default, etc.
        """
        pass

class FilterFactory:
    """
    Factory/Registry for creating filter instances by name.

    Patterns:
        - Factory Method
        - Singleton/Registry (class-level _registry)
    """
    _registry = {}

    @classmethod
    def register_filter(cls, filter_cls):
        """
        Register a filter class for later creation.

        Args:
            filter_cls: A class implementing the Filter interface.
        """
        cls._registry[filter_cls().get_name()] = filter_cls

    @classmethod
    def create_filter(cls, name):
        """
        Instantiate a filter by its registered name.

        Args:
            name (str): The filter's name.

        Returns:
            Filter: An instance of the requested filter.
        """
        if name not in cls._registry:
            raise ValueError(f"Filter '{name}' not registered.")

        inst = cls._registry[name]()
        # OpenCLDecorator as Decorator Pattern
        if getattr(inst, "use_custom_opencl", False):
            return inst
        from core.opencl_decorator import OpenCLDecorator
        return OpenCLDecorator(inst)  # Decorator pattern