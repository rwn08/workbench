"""
"""
import builtins
import inspect
import json
from json import JSONEncoder


class Blob:
    def __init__(self, good="Nice", better="wonderful", nasty=None, alias=None):
        self.good = good
        self.better = better
        self.nasty = nasty
        self.alias = alias
        self.complex = [ {"name": "thing1"}, {"name": "thing2"} ]

    @staticmethod
    def serialise_dict():
        return {"good": "Ha", "better": "wonderful"}

    def serialise(self, encoder):
        result = { "class": self.__class__.__name__ }
        pairs = self.serialise_dict()
        for key, value in pairs.items():
            result[key] = getattr(self, key)
        result["complex"] = encoder.default(self.complex)
        return result


class BlobContainer:
    def __init__(self):
        self.blobs = []

class ExtendedEncoder(json.JSONEncoder):
    def default(self, obj):
        name = type(obj).__name__
        try:
            encoder = getattr(self, f"encode_{name}")
        except AttributeError:
            super().default(obj)
        else:
            encoded = encoder(obj)
            encoded["__extended_json_type__"] = name
            return encoded
class CustomEncoder(JSONEncoder):
    """
    JSON encode classes which implement:
        @staticmethod
        serialise_dict()
    Use with:
        text = json.dumps(step, cls=SerialiseDictEncoder)
    """
    def default(self, o):
        cls = type(o)
        cls_name = type(o).__name__
        # result = {"class": cls_name}
        print(cls_name)
        try:
            if isinstance(inspect.getattr_static(o, "serialise_dict"), staticmethod):
                default_dict = cls.serialise_dict()

                result = o.serialise(self)
                return result
        except AttributeError:
            print("serialise_dict not a staticmethod of " + cls_name)
            super().default(o)
        return o


if __name__ == "__main__":
    obj1 = Blob()
    obj2 = Blob(good="Fine")

    test = inspect.getattr_static(obj1, "serialise_dict")

    test2 = inspect.getattr_static(BlobContainer, "serialise_dict", None)



    if isinstance(inspect.getattr_static(obj1, "serialise_dict"), staticmethod):
        ...



    out1 = obj1.__dict__

    master = {
        "blobs": [obj1, obj2]
    }

    data3 = to_json(master)

    data = json.dumps(master, indent=4, cls=ExtendedEncoder)
    print(data)

    data2 = json.dumps(master, indent=4, cls=CustomEncoder)
    print(data2)