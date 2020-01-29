#  Sky Logtools 2020.
#
#  Richard Wakelin

import sys


def open_header(header_name):
    header = ""
    with open(header_name) as header_file:
        header = header_file.read()
    return header


if __name__ == "__main__":
    # print(f"Pwd: {os.getcwd()}")

    if len(sys.argv) < 2:
        # TODO: Better instructions
        print("Apply python header")
        exit(0)

    header_text = open_header("_header.txt")
    if len(header_text) == 0:
        print("No header file or empty")
        exit(1)

    output_text = ""

    for arg in sys.argv:
        if arg is not sys.argv[0]:

            with open(arg) as file:
                lines = file.readlines()

                if len(lines) > 2:
                    if not lines[0].startswith("#"):
                        # TODO: Insert and re-write
                        print(f"WIP file needs header {arg}")
                        pass
