"""
Quick and dirty line count of py files.
"""
import glob
import os


def file_line_count(fname):
    """
    Simple line count of a file
    """
    i = 0
    with open(fname) as f:
        for i, l in enumerate(f, 1):
            pass
    return i


def line_count_project(verbose=False):
    """
    Line count all Python files
    """
    if verbose:
        print("Working dir: " + os.getcwd())
    line_count = 0
    file_count = 0
    for file in glob.glob("*.py", recursive=True):
        line_count += file_line_count(file)
        file_count += 1

    print("Total files " + str(file_count))
    print("Total lines " + str(line_count))


if __name__ == "__main__":
    print("Pwd: " + os.getcwd())

    print("Line count project")

    line_count_project()

    # wait = input("Press ENTER to continue")
