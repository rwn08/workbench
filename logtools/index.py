#!/user/bin/env python3

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Handles an Index file - mapping integer IDs to short (and optionally) full descriptions.

# Key/Format
# Lines beginning # are comments - no leading whitespace
# Whitespace only lines - ignored
# Numerics<tab>Shortname
# e.g.
# 00000	Item info
#		More info1
#		... and more info


"""
class IndexItem:
    """
    NV pair plus description text
    """
    def __init__(self, name, value):
        """
        Default init
        """
        self.desc = ""
        self.name = name
        self.value = value


class Index:
    """
    A list of IndexItems
    """
    def __init__(self):
        """
        Default init
        """
        self.items = {}


    def load(self, file_path):
        """
        Loads a list from file in the form:

        xxxx    value
                description
        yyyy    another item
        # zzzz the leading # is a comment, so this isn't loaded

        Notes:
            xxxx, yyyy are numeric
            A 'tab' separates name and value
            An optional description can appear on the next line(s)


        :param file_path:
        :return:
        """
        try:
            with open(file_path) as file:
                lines = file.readlines()
                item = None

                for line in lines:
                    if len(line) > 0:
                        if not line.startswith("#"):
                            if line[0].isdigit():
                                # new entry
                                nv = line.split("\t", 2)
                                if len(nv) == 2:
                                    name = nv[0]
                                    item = IndexItem(name, nv[1].strip())
                                    self.items[name] = item
                            elif line.startswith("\t"):
                                if item is not None:
                                    item.desc += line.lstrip("\t")
        except BaseException as err:
            print(err)

    def dump(self):
        """
        Prints the index mostly for debugging
        """
        for name, idx in self.items.items():
            print(name + " = " + idx.value)
            if len(idx.desc) > 0:
                print("  " + idx.desc)
