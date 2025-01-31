"""
A test of some of the concepts needed to implement a log summariser.

This script is a prototype for a log summariser. It is a command line script that takes a log archive file (e.g., a .gz file) and produces a high level summary of the log. The summary includes the start and end times of the log.

You can specify an archive file or a folder to search for files.

e.g.

IDE
===
Inside IDE (where the python path is probably modified to include src folders)
python src/prototypes/proto_log_summerise.py --file /Users/rwn08/Downloads/demo/arch_test/CherryLog_10072023_104546.zip --folder /Users/rwn08/Downloads/demo/arch_out

Mac Command-line
================
On Mac the Terminal execution is (using venv, in /src folder)
python3 -m prototypes.proto_log_summerise  --file /Users/rwn08/Downloads/demo/arch_test/CherryLog_10072023_104546.zip --folder /Users/rwn08/Downloads/demo/arch_out

Note this is called as a 'module', -m flag, dot notation and no .py
More info here:
    https://stackoverflow.com/questions/16780014/import-file-from-parent-directory


TODO: This script is a prototype, it'll have rough edges, including no exception handling.
TODO: It doesn't comply with the target JSON format.
TODO: Unit tests need to be written for this script.
"""

import argparse
import json
import os
import sys

# We want to run as command-line and we're importing files from the parent folder.
# Dirty, but works, see https://stackoverflow.com/questions/16780014/import-file-from-parent-directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from archive_utils import decompress_file
from log_file import LogFile
from file_utils import find_first_child_with_files_matching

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

    # Archives are often saved in a top-level folder, so we need to find the first child folder containing files.
    logfile_folder = find_first_child_with_files_matching(folder_path, ".log")
    print(f"Start folder: {folder_path}")
    print(f"Log folder:   {logfile_folder}")
    merged = LogFile.smart_combine(folder_path=logfile_folder)

    if not merged:
        print(f"No log files found in {logfile_folder}")
        sys.exit(1)

    output = {}

    # Build the dict for the summary (which will be JSON serialised)
    print(f"Combined {len(merged.items)} log lines")
    output['starttime'] = str(merged.earliest_time)
    output['endtime'] = str(merged.latest_time)

    output_path = os.path.join(folder_path, "summary.json")

    with open(output_path, 'w') as f:
        f.write(json.dumps(output))

    print(f"Summary written to {output_path}")
