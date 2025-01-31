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

# Filthy hack: See https://stackoverflow.com/questions/16780014/import-file-from-parent-directory
# We want to run as command-line
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from archive_utils import decompress_file
from log_file import LogFile
from file_utils import find_first_child_with_files_matching

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Given a log archive (.gz or folder), produces a high level summary of the log.")
    parser.add_argument('--file', type=str, help="An archive file. (e.g., '*.gz')", required=False)
    parser.add_argument('--folder', type=str, default='.',
                        help="[Optional] Folder path to extract the archive (default: current directory)",
                        required=False)

    args = parser.parse_args()

    output = {}

    # Validate the file path
    if not args.file and not os.path.exists(args.file):
        print(f"File not found: {args.file}")
        sys.exit(1)

    filename = args.file
    full_path = os.path.abspath(filename)
    folder = os.path.dirname(full_path)
    filename_no_ext, ext = os.path.splitext(filename)

    # Validate the folder path
    if not args.folder and not os.path.exists(args.folder):
        print(f"Folder not found: {args.folder}")
        sys.exit(1)
    else:
        folder = os.path.abspath(args.folder)

    if not os.path.isdir(folder):
        print(f"Path is not a folder: {folder}")
        sys.exit(1)

    decompress_file(filename, folder)

    # Archives are often saved in a top-level folder, so we need to find the first child folder containing files.
    logfile_folder = find_first_child_with_files_matching(folder, ".log")
    print(f"Folder: {folder}")
    print(f"logfile_folder: {logfile_folder}")
    merged = LogFile.smart_combine(folder_path=logfile_folder)

    if not merged:
        print(f"No log files found in {folder}")
        sys.exit(1)

    # Build the dict for the summary (which will be JSON serialised)
    print(f"Combined {len(merged.items)} log lines")
    output['starttime'] = str(merged.earliest_time)
    output['endtime'] = str(merged.latest_time)

    output_path = os.path.join(folder, "summary.json")

    with open(output_path, 'w') as f:
        f.write(json.dumps(output))

    print(f"Summary written to {output_path}")
