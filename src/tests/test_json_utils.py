from unittest import TestCase
from json_utils import pretty_print, get_json_node, set_json_node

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

    def test_get_json_node(self):
        node = blob3
        self.assertEqual(2, get_json_node(node, ["version"]))
        self.assertEqual("AVAILABLE", get_json_node(node, ["entitlements", "state"]))
        self.assertEqual("ACTION", get_json_node(node, ["entitlements", "ids", 0]))

    def test_set_json_node(self):
        node = {}
        set_json_node(node, ["version"], 2)
        result = {"version": 2}
        self.assertEqual(result, node)

        set_json_node(node, ["entitlements", "ids"], [])
        result = {"version": 2,
                  "entitlements": {
                      "ids": []
                  }}
        self.assertEqual(result, node)

        set_json_node(node, ["entitlements", "ids2"], ["Hello", "", "", ""])
        result = {"version": 2,
                  "entitlements": {
                      "ids": [],
                      "ids2": ["Hello", "", "", ""]
                  }}
        self.assertEqual(result, node)

        set_json_node(node, ["entitlements", "ids2", 3], "HelloIdx3")
        result = {"version": 2,
                  "entitlements": {
                      "ids": [],
                      "ids2": ["Hello", "", "", "HelloIdx3"]
                  }}
        self.assertEqual(result, node)

        set_json_node(node, "new_field.id", 123)
        result = {"version": 2,
                  "entitlements": {
                      "ids": [],
                      "ids2": ["Hello", "", "", "HelloIdx3"]
                  },
                  "new_field": {
                      "id": 123
                  }}
        self.assertEqual(result, node)
