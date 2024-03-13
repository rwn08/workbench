"""
PoC allowing Workbench to text AS API calls against a physic device and validate their results.

It works, but the tests have to take a very broad-brush approach to validating results as
Workbench isn't aware of device state.

***********
WARNING: The requirement that these tests run against actual hardware means they would need disabling
if our tests are integrated into CI/CD.
***********
"""
from unittest import TestCase
from json_utils import get_json_node
from llama_device import LlamaDevice
from process_utils import Result
from json import loads

as_tests_array = [
    {
        "name": "Test time",
        "alias": "ASTime",
        "checks": [
            {
                "type": "fields",
                "path": ["futureLocalTimeOffset", "futureTransitionUtc", "presentLocalTimeOffset", "utc"],
            },
            {
                "type": "equals",
                "path": ["version"],
                "value": 3
            }
        ]
    },
    {
        "name": "Test preferences",
        "alias": "ASPreferences",
        "checks": [
            {
                "type": "fields",
                "path": ["preferences",
                         ["preferences", "accountId"],
                         ["preferences", "activateVoiceSearchTest"],
                         ["preferences", "deviceid"],
                         ["preferences", "lowPowerTimerDuration"],
                         ["preferences", "nextMaintenanceTimeOverride"],
                         ["preferences", "voicegwlog"],
                         ["preferences", "whiteledbrightness"],
                         ["preferences", "writeVoiceSearchAudioData"]
                         ],
            }
        ]
    },
    {
        "name": "Test capabilities",
        "alias": "ASCapabilities",
        "checks": [
            {
                "type": "fields",
                "path": ["capabilities",
                         ["capabilities", "hdr"],
                         ["capabilities", "linear.apps"],
                         ["capabilities", "linear.native"],
                         ["capabilities", "peripherals.cherry"],
                         ["capabilities", "uhd"],
                         ["capabilities", "wpa3"]
                         ],
            },
            {
                "type": "equals",
                "path": ["version"],
                "value": 1
            }
        ]
    }

]


class JsonCheck:
    def __init__(self, node):
        self.type = node.get("type", "equals")
        self.path = node.get("path")
        self.value = node.get("value")
        self.issues = []

    def check_passes(self, json):
        result = True
        self.issues = []

        if self.type == "equals":
            actual_result = get_json_node(json, self.path)
            result = self.value == actual_result
            if not result:
                self.issues.append("Mismatched value: " + str(actual_result) + ", at " + str(self.path) + ", expected: "
                                   + str(self.value))
        elif self.type == "fields":
            for field in self.path:
                if type(field) is list:
                    path_value = get_json_node(json, field)
                    if path_value is None:
                        self.issues.append("Missing field: " + str(field))
                        result = False
                else:
                    val = json.get(field)
                    # Can we support literal None fields (present but value set to None)
                    if val is None:
                        self.issues.append("Missing top level field: " + field)
                        result = False

        return result

    def __str__(self):
        return "Check, type: " + self.type + "\n" + ("\n".join(self.issues))


class AsTest:
    def __init__(self, node):
        self.name = node.get("name", "")
        self.alias = node.get("alias")
        self.checks = []
        checks = node.get("checks")

        self.well_formed = True
        self.problems = []
        if not self.alias:
            self.well_formed = False
            self.problems.append("AsTest missing alias")
        if not checks:
            self.well_formed = False
            self.problems.append("AsTest missing checks")
        else:
            for check in checks:
                self.checks.append(JsonCheck(check))

    def report_issues(self):
        print("Ill-formed AsTest, name: ", self.name)
        for problem in self.problems:
            print("  " + problem)


class Test(TestCase):
    """
    Tests for AS interfaces against actual CONNECTED hardware.
    This is almost certainly NOT suitable for CI testing.
    """

    def setup_llama(self):
        self.llama = LlamaDevice(ip="192.168.0.110", vpn_check=False)

    def test_as(self):
        self.setup_llama()

        for test_def in as_tests_array:
            test = AsTest(test_def)
            if test.well_formed is not True:
                test.report_issues()
                continue

            result = self.llama.run_glass_command_by_alias(test.alias)

            if result.is_success():
                result_json = loads(result.get_text())

                for check in test.checks:
                    check_passed = check.check_passes(result_json)
                    if not check_passed:
                        print("Check failed: ", str(check))
                    self.assertTrue(check_passed)
            else:
                print("Unable to run test, name: ", test.name)
                print(" Command failed: ", str(result))
