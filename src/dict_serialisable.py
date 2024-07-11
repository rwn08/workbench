import abc
import inspect
from abc import ABCMeta, abstractmethod
from datetime import timedelta
from json import JSONEncoder

import time_range


class DictSerialisable(abc.ABC):
    @staticmethod
    @abstractmethod
    def serialise_dict():
        """
        Returns a dictionary of attributes with the (constructor) default attributes.
        This facilitates object serialisation/de-serialisation (via class constructor to populate defaults).
        Defaults are provided so they can be omitted for simpler/minimal serialisation.
        @return: dict of constructor parameters with their default values
        """
        pass


class SerialiseDictEncoder(JSONEncoder):
    """
    JSON encode classes which implement:
        @staticmethod
        serialise_dict()
    Use with:
        text = json.dumps(step, cls=SerialiseDictEncoder)
        SerialiseDictEncoder().encode(f)
    """
    def default(self, o):
        cls = type(o)
        cls_name = type(o).__name__
        result = {"class": cls_name}

        try:
            if isinstance(inspect.getattr_static(o, "serialise_dict"), staticmethod):
                default_dict = cls.serialise_dict()

                for key, value in default_dict.items():
                    if key in o.__dict__:
                        obj_val = getattr(o, key)
                        if obj_val != value:
                            if isinstance(obj_val, timedelta):
                                obj_val = time_range.encode_duration(obj_val)
                            result[key] = obj_val

        except AttributeError:
            print("serialise_dict not a staticmethod of " + cls_name)
        return result
