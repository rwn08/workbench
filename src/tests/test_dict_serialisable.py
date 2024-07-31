from unittest import TestCase

from dict_serialisable import DictSerialisable


class Blob:
    def __init__(self, good="Nice", better="wonderful", nasty=None, alias=None):
        self.good = good
        self.better = better
        self.nasty = nasty
        self.alias = alias
        self.complex = [ {"name": "thing1"}, {"name": "thing2"} ]

    @staticmethod
    def serialise_dict():
        return {"good": "Ha", "better": "wonderful", "complex": None}


class TestDictSerialisable(TestCase):
    def test_to_json(self):

        obj1 = Blob()
        obj2 = Blob(good="Fine")

        self.assertEqual(DictSerialisable.to_json(obj1),
                          {"class": "Blob", "good":"Nice", "complex": [ {"name": "thing1"}, {"name": "thing2"} ]})

