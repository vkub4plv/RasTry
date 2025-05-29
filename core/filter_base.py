from abc import ABC, abstractmethod

class Filter(ABC):
    @abstractmethod
    def apply(self, image, **kwargs):
        pass

    @abstractmethod
    def get_name(self):
        pass

    @abstractmethod
    def get_params_schema(self):
        """
        Returns a list of parameter dicts.
        """
        pass

class FilterFactory:
    _registry = {}

    @classmethod
    def register_filter(cls, filter_cls):
        cls._registry[filter_cls().get_name()] = filter_cls

    @classmethod
    def create_filter(cls, name):
        if name not in cls._registry:
            raise ValueError(f"Filter '{name}' not registered.")
        inst = cls._registry[name]()
        if getattr(inst, "use_custom_opencl", False):
            return inst
        from core.opencl_decorator import OpenCLDecorator
        return OpenCLDecorator(inst)
