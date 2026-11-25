import json
import os
import tempfile
import unittest
from unittest import mock

import mock_device
from mock_device import load_mock, is_mock_ip, NO_MOCK_TEXT, MOCK_IP


class TestMockDevice(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.folder = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def _write(self, name, text):
        with open(os.path.join(self.folder, name), "w", encoding="utf-8") as f:
            f.write(text)

    def test_is_mock_ip(self):
        self.assertTrue(is_mock_ip(MOCK_IP))
        self.assertTrue(is_mock_ip(" 0.0.0.0 "))
        self.assertFalse(is_mock_ip("192.168.1.20"))
        self.assertFalse(is_mock_ip(None))

    def test_json_mock(self):
        self._write("Foo.json", json.dumps({"success": True}, indent=2))
        result = load_mock("Foo", self.folder)
        self.assertTrue(result.is_success())
        self.assertTrue(result.is_json())
        self.assertEqual({"success": True}, json.loads(result.get_text()))

    def test_text_mock(self):
        self._write("Bar.txt", "hello\nworld\n")
        result = load_mock("Bar", self.folder)
        self.assertEqual("hello\nworld\n", result.get_text())
        self.assertFalse(result.is_json())

    def test_json_preferred_over_text(self):
        self._write("Both.json", "{}")
        self._write("Both.txt", "text")
        self.assertEqual("{}", load_mock("Both", self.folder).get_text())

    def test_missing_is_stub(self):
        result = load_mock("Missing", self.folder)
        self.assertTrue(result.is_success())
        self.assertEqual(NO_MOCK_TEXT, result.get_text())

    def test_no_alias_is_stub(self):
        self.assertEqual(NO_MOCK_TEXT, load_mock(None, self.folder).get_text())
        self.assertEqual(NO_MOCK_TEXT, load_mock("", self.folder).get_text())

    def test_malformed_json_is_stub(self):
        self._write("Bad.json", "{not json")
        self.assertEqual(NO_MOCK_TEXT, load_mock("Bad", self.folder).get_text())

    def test_alias_cannot_escape_folder(self):
        self._write("Foo.txt", "x")
        self.assertEqual(NO_MOCK_TEXT, load_mock("../" + os.path.basename(self.folder) + "/Foo", self.folder).get_text())

    def test_run_command_uses_mock_and_never_runs_a_process(self):
        # Import here - llama_device pulls in requests etc.
        import llama_device
        self._write("Foo.json", '{"a": 1}')
        device = llama_device.LlamaDevice(MOCK_IP, vpn_check=False)
        self.assertTrue(device.is_mock())

        def fail(*_args, **_kwargs):
            raise AssertionError("A process was started in mock mode")

        with mock.patch.object(llama_device, "process_command_neo", fail), \
                mock.patch.object(mock_device, "MOCK_FOLDER", self.folder), \
                mock.patch("webbrowser.open_new_tab", fail):
            result = device.run_command("curl whatever", cmd_type="rdk", alias="Foo")
            self.assertEqual('{"a": 1}', result.get_text())
            self.assertEqual(NO_MOCK_TEXT, device.run_command("anything", cmd_type="adb", alias=None).get_text())
            self.assertEqual("See browser", device.run_command("http://0.0.0.0:5800", cmd_type="url").get_text())


if __name__ == '__main__':
    unittest.main()
