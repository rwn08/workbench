#!/user/bin/env python3

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
TODO: Doc
"""
def load_list(filter_txt):
    """
    TODO: Doc
    """
    # lines = []

    with open(filter_txt) as file:
        lines = file.readlines()

        # lines = filter(lambda x: not(x.startswith('#')), lines)

        # Remove comments (no whitespace tolerance)
        lines = [line for line in lines if not (line[0] == '#')]

        print("Lines: ", len(lines))

    return lines


def dump_list(lst):
    """
    TODO: Doc
    """
    for line in lst:
        print(line)
