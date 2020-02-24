#!/user/bin/env python3

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
A "list" (probably needs renaming) being an array. When loading a "list" comment lines (prefixed '#') are ignored.
"""


def load_list(filter_txt_file):
    """
    Loads a "list" as an array - skipping commented lines.
    """
    # lines = []

    with open(filter_txt_file) as file:
        lines = file.readlines()

        # lines = filter(lambda x: not(x.startswith('#')), lines)

        # Remove comments (no whitespace tolerance)
        lines = [line for line in lines if not (line[0] == '#')]

        print("Lines: ", len(lines))

    return lines


def save_list(filter_txt_file, filter_array):
    """
    Saves a "list" as an array - skipping commented lines.
    """

    with open(filter_txt_file, mode="w") as file:
        # file.writelines(filter_array)

        file.write("\n".join(filter_array))

        lines = len(filter_array)
        print("File written " + filter_txt_file + ", lines: " + str(lines))



def dump_list(lst):
    """
    Prints a list for debug purposes.
    """
    for line in lst:
        print(line)
