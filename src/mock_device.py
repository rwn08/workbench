"""
Mock Glass device.

When the device IP is the 'magic' address MOCK_IP, commands are not sent anywhere - instead the output previously
captured from a real device is returned from the mocks/ folder (one file per command alias).

    mocks/<alias>.json  - JSON output (pretty printed)
    mocks/<alias>.txt   - raw text output
(alias made file system friendly by safe_name())

A command with no mock (not captured, or deliberately stubbed - reboots, adb, state changing commands) returns
NO_MOCK_TEXT.
"""
import json
import os
import re

from process_utils import Result

MOCK_IP = "0.0.0.0"
NO_MOCK_TEXT = "No mock implemented"

# <repo root>/mocks
MOCK_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mocks")


def is_mock_ip(ip: str | None) -> bool:
    return ip is not None and ip.strip() == MOCK_IP


def safe_name(alias: str) -> str:
    """
    File system friendly version of an alias: anything other than letters, digits, '.', '_' and '-' becomes '_'
    (some aliases contain '/', ':', '*', ',', '(' etc).
    """
    return re.sub(r'[^A-Za-z0-9._-]', '_', alias)


def mock_file_path(alias: str, is_json: bool, folder: str | None = None) -> str:
    """
    Path of the mock file for an alias (the folder defaults to MOCK_FOLDER).
    """
    return os.path.join(folder or MOCK_FOLDER, safe_name(alias) + (".json" if is_json else ".txt"))


def load_mock(alias: str | None, folder: str | None = None) -> Result:
    """
    Get the mocked response for a command alias. Always returns a successful Result - if there's no (usable) mock
    the text is NO_MOCK_TEXT.

    The JSON file is preferred over text. A JSON file that doesn't parse is treated as 'no mock'.
    """
    if not alias:
        return Result(text=NO_MOCK_TEXT)

    json_path = mock_file_path(alias, True, folder)
    if os.path.isfile(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as file:
                text = file.read()
            json.loads(text)  # Validate only - we return the text as captured
            result = Result(text=text)
            result.set_is_json()
            return result
        except (OSError, ValueError) as e:
            print(f"Mock: unusable file {json_path}: {e}")
            return Result(text=NO_MOCK_TEXT)

    text_path = mock_file_path(alias, False, folder)
    if os.path.isfile(text_path):
        try:
            with open(text_path, "r", encoding="utf-8") as file:
                return Result(text=file.read())
        except OSError as e:
            print(f"Mock: unusable file {text_path}: {e}")

    return Result(text=NO_MOCK_TEXT)
