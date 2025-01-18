import abc
import builtins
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

    primitives = (bool, str, int, float, type(None))

    @staticmethod
    def is_primative(obj):
        return isinstance(obj, DictSerialisable.primitives)

    def serialise_use_class_name(self):
        return True

    def to_json_data(self):
        """
        Non-static version of to_json()
        @return: JSON data
        """
        return DictSerialisable.to_json(self)

    @staticmethod
    def to_json(obj):
        """
        Convert object to JSON data using serialise_dict() to get parameters that need saving.
        @param obj:
        @return: JSON data
        """

        if DictSerialisable.is_primative(obj):
            return obj

        if isinstance(obj, dict):
            result = {}
            for key, value in obj.items():
                result[key] = DictSerialisable.to_json(value)
            return result

        if isinstance(obj, list):
            result = []
            for value in obj:
                result.append(DictSerialisable.to_json(value))
            return result

        cls = type(obj)
        cls_name = type(obj).__name__
        result = {"class": cls_name}

        if isinstance(obj, builtins.object):
            print("Object: " + cls_name)

        try:
            if isinstance(inspect.getattr_static(obj, "serialise_dict"), staticmethod):
                default_dict = cls.serialise_dict()

                for key, value in default_dict.items():
                    if builtins.hasattr(obj, key):  # __dict__ seems to name-mangle inherited attributes, hence hasattr
                        obj_val = getattr(obj, key)
                        if obj_val != value:

                            # Patch odd types
                            if isinstance(obj_val, timedelta):
                                obj_val = time_range.encode_duration(obj_val)
                            else:
                                obj_val = DictSerialisable.to_json(obj_val)

                            result[key] = obj_val

        except AttributeError:
            print("serialise_dict not a staticmethod of " + cls_name)
        return result


class SerialiseDictEncoder(JSONEncoder):
    """
    JSON encode classes which implement:
        @staticmethod
        serialise_dict()
    Use with:
        text = json.dumps(step, cls=SerialiseDictEncoder)
        SerialiseDictEncoder().encode(f)
    """

    # DEPRECATE?

    def default(self, o):
        cls = type(o)
        cls_name = type(o).__name__
        result = {"class": cls_name}

        try:
            if isinstance(inspect.getattr_static(o, "serialise_dict"), staticmethod):
                default_dict = cls.serialise_dict()

                for key, value in default_dict.items():
                    if builtins.hasattr(o, key):  # __dict__ seems to name-mangle inherited attributes, hence hasattr
                        obj_val = getattr(o, key)
                        if obj_val != value:
                            if isinstance(obj_val, timedelta):
                                obj_val = time_range.encode_duration(obj_val)
                            result[key] = obj_val

        except AttributeError:
            print("serialise_dict not a staticmethod of " + cls_name)
        return result
