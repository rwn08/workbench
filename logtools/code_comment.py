#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin
"""
Automatically add code comment blocks to Python source files.
"""
import glob
import os
import shutil
import sys

from logtools.string_utils import count_space_units


def open_header(header_name):
    """
    Read an external file header from a text file.
    """
    header = ""
    try:
        with open(header_name) as header_file:
            header = header_file.read()
    except BaseException as err:
        print(err)
        wd = os.getcwd()
        print("Dir " + wd)

    return header


def format_file(filename, header_text=None):
    """
    Adds comment blocks to files, classes and defs within a source file.

    If changes are needed it:
        Creates a backup (.bak) file of the original unmodified file
        Writes the modified source file
    """
    print("File " + filename)

    if not header_text:
        header_text = open_header("_header.txt")
        if len(header_text) == 0:
            print("No header file or empty")
            exit(1)

    func_header_lines = ['"""', "TODO: Doc", '"""']

    result = []
    buffer = []

    # 0 - pre-file header
    # 1 - pre block header (class/enum/def)
    # 2 - after header flush
    state = 0
    # seen_file_header = False
    # seen_def_header = False

    indents = ["class ", "def "]
    leading_spaces = 0
    file_changed = False

    with open(filename, "r+") as file:
        lines = file.readlines()

        for line in lines:
            flush_line = False
            stripped = line.lstrip()

            if state == 0 or state == 1:
                if stripped.startswith('"""'):
                    # Found header, so flush the buffer and return to normal
                    result.extend(buffer)
                    buffer = []
                    state = 2
                elif len(stripped) > 0 and not stripped.startswith("#"):
                    # Found non-comment, so insert header
                    spaces = " " * leading_spaces
                    for header_line in func_header_lines:
                        result.append(spaces + header_line + "\n")
                    flush_line = True
                    state = 2
                    file_changed = True

                elif state == 0 and (len(stripped) == 0 or stripped.startswith("#")):
                    # If in state 0 (pre-file header) comments esp #!/user/bin/env python3 should precede header.
                    flush_line = True
            if state == 2:
                # Check for a class/def which needs header
                for indent in indents:
                    if stripped.startswith(indent):
                        leading_spaces = count_space_units(line) + 4
                        # print("Found " + indent)
                        state = 1
                        flush_line = True
                        break

            if flush_line:
                result.extend(buffer)
                result.append(line)
                buffer = []
                flush_line = False
            else:
                buffer.append(line)

        # End for

        result.extend(buffer)


        # Rename original + write updated file
        if file_changed:
            print("*** File modified " + filename)
            # filename_out = os.path.join(filename, ".txt")
            filename_out = filename + ".bak"

            # Can't rename as there is still a file lock on the read
            # os.rename(filename, filename_out)
            shutil.copyfile(filename, filename_out)

            # Writing to the same file - so seek to the start and truncate (although we're certainly growing the file)
            file.seek(0)
            file.writelines(result)
            file.truncate()
        else:
            print("File not modified " + filename)


def file_line_count(fname):
    """
    Simple line count of a file
    """
    i = 0
    with open(fname) as f:
        for i, l in enumerate(f, 1):
            pass
    return i


def line_count_project():
    """
    Line count all Python files
    """
    line_count = 0
    for file in glob.glob("*.py"):
        line_count += file_line_count(file)

    print("Total lines " + str(line_count))


if __name__ == "__main__":
    # print("Pwd: " + os.getcwd())

    if len(sys.argv) < 2:
        print("Apply python header")
        print("Usage:")
        print("    code_comment filename.py")
        exit(0)

    header_file_text = open_header("_header.txt")
    if len(header_file_text) == 0:
        print("No header file or empty")
        exit(1)

    output_text = ""

    for arg in sys.argv:
        # print("arg=" + arg)
        if arg is not sys.argv[0]:

            if arg.find("*") == -1:
                format_file(arg, header_file_text)
            else:
                # Includes * so do wildcard search
                for filename in glob.glob(arg):
                    format_file(filename, header_file_text)

    # Test
    line_count_project()

    # wait = input("Press ENTER to continue")


# pause = input("Main pause: Press ENTER to continue")
