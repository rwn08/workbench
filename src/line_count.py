"""
Quick and dirty line count of py files.
"""
import glob
import os

import file_utils


def file_line_count(fname, verbose=False):
    """
    Simple line count of a file
    """
    i = 0
    try:
        with open(fname) as f:
            for i, l in enumerate(f, 1):
                pass
        if verbose:
            print("File: " + fname + " Lines: " + str(i))
    except Exception as e:
        print("Error: " + str(e))
    return i


def line_count_project(path, verbose=False):
    """
    Line count all Python files
    """
    if verbose:
        print("Working dir: " + os.getcwd())
    line_count = 0
    file_count = 0

    # files = glob.glob("*.py", recursive=True)  # Doesn't recurse!
    files = file_utils.create_file_path_list(path, "*.py")

    for file in files:
        line_count += file_line_count(file, verbose=verbose)
        file_count += 1

    print("Total files " + str(file_count))
    print("Total lines " + str(line_count))


if __name__ == "__main__":
    cwd = os.getcwd()
    print("Pwd: " + cwd)

    print("Line count project")

    line_count_project(cwd, verbose=False)

    # wait = input("Press ENTER to continue")
