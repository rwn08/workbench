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

# JSON data
advanced_data = {
    "apps": [
        {
            "activeSessionId": "7a3731bb-921e-43a7-a203-2f3cc48eb2b2",
            "appId": "com.bskyb.epgui",
            "freeMemory": False,
            "launchMethod": "LOCAL",
            "runningSessionId": "30a5eaae-adc6-4b81-9eb5-0fc653c05e8f",
            "status": "RUNNING"
        },
        {
            "activeSessionId": "2da19edd-a7c6-41de-8f0c-58dea1b6a9c2",
            "appId": "com.sky.all4",
            "freeMemory": False,
            "launchMethod": "EPG",
            "runningSessionId": "1ea5c4e5-c543-4cd0-aeac-161b39b74195",
            "status": "VISIBLE",
            "special": "special_value"
        }
    ]
}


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

    def test_get_json_node_advanced(self):
        node = advanced_data
        self.assertEqual("com.sky.all4", get_json_node(node, "apps/1/appId"))
        self.assertEqual("VISIBLE", get_json_node(node, "apps/1/status"))
        self.assertEqual("30a5eaae-adc6-4b81-9eb5-0fc653c05e8f", get_json_node(node, "apps/0/runningSessionId"))

        # /apps/app[appId='com.sky.all4']/status
        # /apps[appId='com.sky.all4']/status
        self.assertEqual("VISIBLE", get_json_node(node, "apps[appId='com.sky.all4']/status"))
        self.assertEqual(False, get_json_node(node, "apps[appId='com.sky.all4']/freeMemory"))
        self.assertEqual(None, get_json_node(node, "apps[appId='com.sky.all4']/no_node"))
        self.assertEqual(None, get_json_node(node, "apps[appId='com.sky.no_app']/freeMemory"))
        self.assertEqual("special_value", get_json_node(node, "apps[special]"))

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
