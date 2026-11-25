import os
import tempfile
import unittest

import mock_device
from glass_commands import get_default_commands
from mock_capture import classify, unique_commands, write_mock, write_stub

# These must NEVER be run against a real device when capturing.
NEVER_RUN = [
    "LlamaRestart", "RebootCherry", "STANDBY", "DEEP_SLEEP", "LIGHT_SLEEP", "ON", "Wipedeviceforpairing",
    "ASSleep", "ASLogTest", "LlamaSetXConfExclusion(DISABLEXConf)", "LlamaRemoveXConfExclusion",
    "AAMPconfig_info", "AAMPconfig_info_debug_trace", "AppServiceloglevelDEBUG", "ASPlayer1Stop",
    "ASPlayer1WatchHdmi1", "LaunchApp", "*Moduleactivate:AVInput", "FrontPanel.setBrightness",
    "FrontPanel.powerLedOff", "FrontPanel.powerLedOn", "*AVInput.startInput->1", "*AVInput.stopInput",
    "*HdmiInput.startHdmiInputHDMI1", "*setLowLatencyState=1", "CherryTop", "FixSshKey",
]

MUST_RUN = ["ASInformation", "getPictureMode", "RCUParams", "GlassVersion", "SerialNumber"]


class TestMockCapture(unittest.TestCase):

    def _by_alias(self):
        return {c.get_alias(): c for c in get_default_commands().commands}

    def test_dangerous_commands_are_never_run(self):
        cmds = self._by_alias()
        for alias in NEVER_RUN:
            if alias not in cmds:
                continue  # Renamed/removed - nothing to protect
            safe, reason = classify(cmds[alias])
            self.assertFalse(safe, f"{alias} must not be run to capture a mock ({reason})")

    def test_read_only_commands_are_run(self):
        cmds = self._by_alias()
        for alias in MUST_RUN:
            self.assertIn(alias, cmds)
            self.assertTrue(classify(cmds[alias])[0], alias)

    def test_mock_file_names_are_safe_and_unique(self):
        names = {}
        for cmd in unique_commands():
            alias = cmd.get_alias()
            name = mock_device.safe_name(alias)
            self.assertEqual(os.path.basename(name), name, alias)
            self.assertNotIn(name, names, f"'{alias}' and '{names.get(name)}' share the mock file name {name}")
            names[name] = alias
        self.assertEqual("TIP_SecretCAL_APPscene", mock_device.safe_name("TIP:SecretCAL/APPscene"))

    def test_write_mock_chooses_extension_from_content(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertTrue(write_mock("J", '{"a":1}', folder).endswith("J.json"))
            self.assertTrue(write_mock("T", "plain text", folder).endswith("T.txt"))
            self.assertEqual({"a": 1}, __import__("json").loads(mock_device.load_mock("J", folder).get_text()))
            # Re-capture as the other type removes the stale file
            write_mock("J", "now text", folder)
            self.assertFalse(os.path.exists(os.path.join(folder, "J.json")))

    def test_stub_does_not_replace_a_capture(self):
        with tempfile.TemporaryDirectory() as folder:
            write_mock("X", '{"a":1}', folder)
            self.assertIsNone(write_stub("X", folder))
            self.assertTrue(write_stub("Y", folder).endswith("Y.txt"))
            self.assertEqual(mock_device.NO_MOCK_TEXT, mock_device.load_mock("Y", folder).get_text().strip())


if __name__ == '__main__':
    unittest.main()
