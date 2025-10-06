"""
Initial building blocks for a log summariser.

This script is a command line script that takes a log archive file
(e.g., a .gz file) and produces a high level summary of the log.
The summary includes the start and end times of the log.

Usage:

    python3 -m summarise_log  --file /Users/rwn08/Downloads/demo/arch_test/CherryLog_10072023_104546.zip --folder /Users/rwn08/Downloads/demo/arch_out

Notes on Python command line invocation using the '-m' flag:
    https://stackoverflow.com/questions/16780014/import-file-from-parent-directory

*********************************************************************************************************
******** This is typically a copy of src/summarise_log.py, but used for prototyping new features ********
*********************************************************************************************************

TODO: It doesn't comply with the target JSON format yet
TODO: Unit tests need to be written for this script
"""

import argparse
import json
import os
import sys
import re

from log_entry import LogEntry

# We want to run as command-line and we're importing files from the parent folder.
# Dirty, but works, see https://stackoverflow.com/questions/16780014/import-file-from-parent-directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from archive_utils import decompress_file
from log_file import LogFile
from file_utils import find_first_child_with_files_matching

expressions = [
    {
        "name": "llama_version",
        "key": "llamaFirmwareVersion",
        "target": "llama",
        "file": "not-yet-used.log",
        "pattern": r"stbSwVersion=(?P<device_version>[^\"']*)"  # stbSwVersion=
    },
    {
        "name": "llama_mac",
        "key": "llamaMac",
        "pattern": r"ctrlm_load_device_mac: Device Mac set to <(?P<mac_address>(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2})>"
    },
    {
        "name": "llama_mac_from_cherry",
        "key": "llamaMac",
        "pattern": r"Successfully Set Host MAC Address \[(?P<device_mac>.*)\]"
    },
    {
        "name": "llama_version_from_cherry",
        "key": "llamaFirmwareVersion",
        "pattern": r"Successfully Set Paired Host Firmware version \[(?P<device_version>.*)\]"
    },
    {
        "name": "cherry_version",
        "key": "cherryFirmwareVersion",
        "pattern": r"Current Firmware Version : \[(?P<fw>.*)\]"
    },
    {
        "name": "cherry_version_from_llama",
        "key": "cherryFirmwareVersion",
        "pattern": r'getProperty: response={\"success\":true,\"firmwareVersion\":\"(?P<fw>.*)\"'
    },
    {
        "name": "softcat",
        "key": "softcat",
        "pattern": r"getFormattedServerPath: getting server path \[(?P<softcat>.*)\]"
    },
    {
        "name": "cherry_mac_from_llama",
        "key": "cherryMac",
        "pattern": r'deviceMAC\":\"(?P<live_mac>.*?)\"'
    },
    {
        "name": "cherry_mac_from_cherry",
        "key": "cherryMac",
        "pattern": r'Device MAC : (?P<live_mac>.*)'
    },
    {
        "name": "package_list",
        "key": "packageList",
        "pattern": r"Installed-Package-List: (?P<packages>.*\})"
    },
    {
        "name": "sigsegv",
        "key": "signal9",
        "pattern": r"(signal 9 \(Killed\))"
    },
    {
        "name": "sigAbort",
        "key": "signal6Abort",
        "pattern": r"(Fatal signal 6 \(SIGABRT\)).*",
    }
]


def extract_regex(log_list: list[LogEntry], regex_pattern):
    """
    Extracts the first matching term (group) from the log dictionary using the given regular
    expression.

    @param: log_list: The dictionary containing log entries.
    @param: regex_pattern: The regular expression pattern to search for.
    @return: str: The extracted device version or None if not found.
    """
    pattern = re.compile(regex_pattern)
    for log_entry in log_list:
        match = pattern.search(log_entry.raw)
        if match:
            log: LogFile = log_entry.parent
            filename = os.path.basename(log.file_path) if log and log.file_path else "unknown"

            print(f"Match: {match.group(1)} in log line: {log_entry.raw} : {filename}")
            return match.group(1)
    print("No match found.")
    return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Given a log archive (.gz or folder), produces a high level summary of the log.")
    parser.add_argument('--file', type=str, help="An archive file. (e.g., '*.gz')", required=False)
    parser.add_argument('--folder', type=str,
                        help="[Optional] Folder path to extract the archive (default: current directory)",
                        required=False)

    args = parser.parse_args()

    arch_file_path = args.file
    folder_path = args.folder
    # print(f"File:   {arch_file_path}")
    # print(f"Folder: {folder_path}")

    # Validate the file path (if provided)
    if args.file and not os.path.exists(args.file):
        print(f"File not found: {args.file}")
        sys.exit(1)

    if not arch_file_path and not folder_path:
        parser.print_usage()
        print("\nEither an archive file or a folder must be provided.")
        sys.exit(1)

    # If we have an archive - ensure we're working with the full path
    if arch_file_path:
        arch_file_path = os.path.abspath(arch_file_path)

    # If we don't have a folder default to arch_path+arch_name
    if not folder_path:
        arch_folder_path = os.path.dirname(os.path.abspath(arch_file_path))
        filename_no_ext, ext = os.path.splitext(arch_file_path)
        folder_path = os.path.join(arch_folder_path, filename_no_ext)
    else:
        folder_path = os.path.abspath(folder_path)

    if arch_file_path:
        decompress_file(arch_file_path, folder_path)

    if not os.path.isdir(folder_path):
        print(f"Folder does not exist: {folder_path}")
        sys.exit(1)

    # Archives are often saved in a top-level folder, so we need to find the
    # first child folder containing files.
    logfile_folder = find_first_child_with_files_matching(folder_path, ".log")
    print(f"Start folder: {folder_path}")
    print(f"Log folder:   {logfile_folder}")
    merged = LogFile.smart_combine(folder_path=logfile_folder)

    if not merged:
        print(f"No log files found in {logfile_folder}")
        sys.exit(1)

    print(f"Combined {len(merged.items)} log lines")

    output = {}

    # Build the dict for the summary (which will be JSON serialised)
    output['logStartTime'] = str(merged.earliest_time)
    output['logEndTime'] = str(merged.latest_time)
    output['combinedLineCount'] = str(len(merged.items))

    # Data driven version of log summary
    for expression in expressions:
        key = expression.get("key")
        if key and not output.get(key):
            output[key] = extract_regex(merged.items, expression.get("pattern"))

    output_path = os.path.join(folder_path, "summary.json")
    json_text = json.dumps(output, indent=4)
    with open(output_path, 'w') as f:
        f.write(json_text)

    print(f"Summary written to {output_path}")
    print(json_text)
    print("Done.")
