from unittest import TestCase
from json_utils import pretty_print

blob1 = {
    "name": "bob",
    "age": 12,
    "male": True,
    "siblings": None,
    "pet":
        {
            "type": "dog",
            "name": "jimmy"
        }
}

text1 = """{
    "name": "bob",
    "age": 12,
    "male": True,
    "siblings": None,
    "pet": {
        "type": "dog",
        "name": "jimmy"
    }
}"""

blob1b = {
    "name": "bob",
    "age": 12,
    "male": True,
    "siblings": ["ned", "polly", "alice"],
    "pet":
        {
            "type": "dog",
            "name": "jimmy"
        }
}

text1b = """{
    "name": "bob",
    "age": 12,
    "male": True,
    "siblings": [
        "ned",
        "polly",
        "alice"
    ],
    "pet": {
        "type": "dog",
        "name": "jimmy"
    }
}"""

blob2 = [
    {
        "type": "dog",
        "name": "jimmy"
    },
    {
        "type": "dog",
        "name": "bobby"
    }
]

text2 = """[
    {
        "type": "dog",
        "name": "jimmy"
    },
    {
        "type": "dog",
        "name": "bobby"
    }
]"""

blob3 = {"entitlements": {
    "ids": [
        "ACTION",
        "BOXSETS"
    ],
    "state": "AVAILABLE"
},
    "version": 2
}

text3 = """{
    "entitlements": {
        "ids": [
            "ACTION",
            "BOXSETS"
        ],
        "state": "AVAILABLE"
    },
    "version": 2
}"""

class Test(TestCase):
    def test_pretty_print(self):
        self.assertEqual(text1, pretty_print(blob1))
        self.assertEqual(text1b, pretty_print(blob1b))
        self.assertEqual(text2, pretty_print(blob2))
        self.assertEqual(text3, pretty_print(blob3))
