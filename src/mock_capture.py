"""
Capture mock responses from a real Glass device into the mocks/ folder.

    python mock_capture.py --ip 192.168.1.20 --dry-run     # list what would be run / stubbed (no device contact)
    python mock_capture.py --ip 192.168.1.20               # capture

SAFETY: only commands that positively match the READ-ONLY allow-list below are ever run. Everything else (reboots,
power state, writes, adb/Cherry, anything unrecognised) is written as a 'No mock implemented' stub and never sent.
"""
import argparse
import json
import os
import re
import sys

import mock_device
from glass_commands import get_default_commands, Command

# Commands that are read-only in intent but deliberately fail - record the (error) output as it is the point.
RECORD_EVEN_IF_ERROR = {"Fail"}

# 'rdk' commands: the JSON-RPC method (last dotted segment) must look like a getter/query...
_RDK_METHOD_RE = re.compile(r'"method"\s*:\s*"([^"]+)"')
_RDK_READ_ONLY_LAST = re.compile(r'^(get|is|read)[A-Za-z0-9]*$')
# ... or be one of these known read-only properties/calls (Thunder properties are read via the same POST)
_RDK_READ_ONLY_FULL = re.compile(
    r'^(DisplayInfo\.1\.[a-z]+|DeviceInfo\.1\.systeminfo|Controller\.1\.status|'
    r'org\.rdk\.DeviceAppManager\.1\.getInstalledAppList)$')

# 'ssh' commands: each must match one of these (whole command), and contain no redirection to a file / chaining.
_SSH_READ_ONLY = [
    re.compile(r'^curl -s (GET )?http://127\.0\.0\.1:(9001/as|9998/Service)/[A-Za-z0-9_/.?=&-]*'
               r'( ?\| ?(grep|cut|head)[^|;&<>]*)*$'),
    re.compile(r'^top -b -n1 \| head -n\d+$'),
    re.compile(r'^pstree -p$'),
    re.compile(r'^ls /[A-Za-z0-9_./-]*$'),
    re.compile(r'^cat /[A-Za-z0-9_./-]+$'),
    re.compile(r"^grep -o '[^']+' /[A-Za-z0-9_./-]+$"),
    re.compile(r'^appsservicectl (--help|dumpsys( [A-Za-z]+)?)$'),
    re.compile(r'^ctrlmTestApp (--help|-g -n [a-z]+)$'),
]
# Never, whatever else matches (e.g. a GET that triggers an action)
_SSH_DENY_FRAGMENTS = ("/action/", " >", ">/", "&&", ";", "$(", "`", "rm ", "touch ", "shutdown", "reboot")


def classify(cmd: Command) -> tuple[bool, str]:
    """
    Decide whether it is safe to RUN a command against a real device to capture its output.
    @return: (safe_to_run, reason)
    """
    target = cmd.get_target()
    text = (cmd.get_command() or "").replace("\n", " ").strip()

    if target not in ("ssh", "rdk"):
        return False, f"target '{target}' not mocked"
    if cmd.group == "Cherry":
        return False, "Cherry group"

    if target == "rdk":
        match = _RDK_METHOD_RE.search(text)
        if not match:
            return False, "no JSON-RPC method found"
        method = match.group(1)
        if _RDK_READ_ONLY_FULL.match(method) or _RDK_READ_ONLY_LAST.match(method.split(".")[-1]):
            return True, f"read-only method {method}"
        return False, f"method {method} is not a known read-only call"

    for fragment in _SSH_DENY_FRAGMENTS:
        if fragment in text:
            return False, f"contains '{fragment.strip()}'"
    for pattern in _SSH_READ_ONLY:
        if pattern.match(text):
            return True, "matches read-only ssh pattern"
    return False, "not on the read-only allow-list"


def write_mock(alias: str, output: str, folder: str):
    """
    Write captured output with an extension appropriate to its content (.json if it parses, else .txt).
    Removes any stale file of the other type.
    """
    os.makedirs(folder, exist_ok=True)
    text = output
    is_json = False
    try:
        text = json.dumps(json.loads(output), indent=2) + "\n"
        is_json = True
    except ValueError:
        pass

    path = mock_device.mock_file_path(alias, is_json, folder)
    other = mock_device.mock_file_path(alias, not is_json, folder)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    if os.path.isfile(other):
        os.remove(other)
    return path


def write_stub(alias: str, folder: str, overwrite: bool = False):
    """
    Write a 'No mock implemented' stub (never replaces a real capture unless overwrite).
    """
    os.makedirs(folder, exist_ok=True)
    if not overwrite and (os.path.isfile(mock_device.mock_file_path(alias, True, folder))
                          or os.path.isfile(mock_device.mock_file_path(alias, False, folder))):
        return None
    path = mock_device.mock_file_path(alias, False, folder)
    with open(path, "w", encoding="utf-8") as f:
        f.write(mock_device.NO_MOCK_TEXT + "\n")
    return path


def unique_commands() -> list[Command]:
    """
    Commands with a usable alias, first definition wins (matches GlassCommands.get_cmd_by_alias).
    """
    seen = set()
    result = []
    for cmd in get_default_commands().commands:
        alias = cmd.get_alias()
        if not alias or alias in seen:
            continue
        seen.add(alias)
        result.append(cmd)
    return result


def main():
    parser = argparse.ArgumentParser(description="Capture mock responses from a real Glass device")
    parser.add_argument("--ip", help="IP of the real device (not needed for --dry-run)")
    parser.add_argument("--dry-run", action="store_true", help="List what would be run/stubbed. Contacts nothing.")
    parser.add_argument("--folder", default=mock_device.MOCK_FOLDER)
    parser.add_argument("--only", help="Only these aliases (comma separated) - still subject to the allow-list")
    args = parser.parse_args()

    only = set(args.only.split(",")) if args.only else None
    commands = [c for c in unique_commands() if not only or c.get_alias() in only]
    to_run = []
    to_stub = []
    for cmd in commands:
        safe, reason = classify(cmd)
        (to_run if safe else to_stub).append((cmd, reason))

    if args.dry_run:
        print(f"WOULD RUN ({len(to_run)}):")
        for cmd, reason in to_run:
            print(f"  [{cmd.get_target()}] {cmd.get_alias():45} {reason}")
        print(f"\nWOULD STUB ({len(to_stub)}):")
        for cmd, reason in to_stub:
            print(f"  [{cmd.get_target()}] {cmd.get_alias():45} {reason}")
        return 0

    if not args.ip or mock_device.is_mock_ip(args.ip):
        print("A real device --ip is required")
        return 2

    from llama_device import LlamaDevice
    device = LlamaDevice(args.ip, vpn_check=False)

    captured = []
    failed = []
    for cmd, _ in to_run:
        alias = cmd.get_alias()
        print(f"Capturing {alias} ...")
        result = device.run_glass_command(cmd, line_handler=None, quiet=True)
        text = result.get_text()
        if (result.is_error() and alias not in RECORD_EVEN_IF_ERROR) or not text.strip():
            failed.append((alias, result.get_error_num()))
            write_stub(alias, args.folder)
            continue
        if alias not in RECORD_EVEN_IF_ERROR and _is_rpc_error(text):
            failed.append((alias, "JSON-RPC error"))
            write_stub(alias, args.folder)
            continue
        captured.append((alias, write_mock(alias, text, args.folder)))

    for cmd, _ in to_stub:
        write_stub(cmd.get_alias(), args.folder)

    print(f"\nCaptured {len(captured)}, stubbed {len(to_stub)}, failed {len(failed)}")
    for alias, error in failed:
        print(f"  FAILED {alias}: {error}")
    return 0


def _is_rpc_error(text: str) -> bool:
    try:
        parsed = json.loads(text)
    except ValueError:
        return False
    return isinstance(parsed, dict) and "error" in parsed


if __name__ == "__main__":
    sys.exit(main())
