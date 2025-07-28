import glob
import os

from lml import Lml
from log_file import LogType
from log_entry import EntryType

html_table_format = {"name": "Search", "group": "Group", "file": "File", "regex": "Regex"}
master_rules = ["SearchRule"]


class SearchRule:
    def __init__(self, rule: str, is_grep: bool | None = None):
        self.rule = ""
        self.files: list[str] or None = None
        self.log_type = LogType.unknown
        self.severity = EntryType.unknown

        self.is_grep: bool = False  # Simple 'find' searches will be quicker, we need to know which to apply.
        if is_grep is not None:
            self.is_grep = is_grep
        else:
            # We don't know if the search term is a grep - apply a heuristic '.*' = grep
            self.is_grep = (rule.find(".*") != -1)


def load_search_rules(root, verbose=True):
    """FIXME: Dirty test code"""
    import glob
    import os
    from lml import Lml

    directory = os.path.dirname(os.path.abspath(__file__))
    greps_directory = os.path.join(os.path.dirname(directory), "search")
    pattern = os.path.join(greps_directory, "*.txt")
    if verbose:
        print("Working dir: " + greps_directory)
    line_count = 0
    master = Lml()

    for file in glob.glob(pattern, recursive=True):
        if file.find("README") != -1:
            print("Skipping: " + file)
            continue
        lml = Lml(file)
        filename = os.path.basename(file)
        filename = filename_to_group_name(filename)
        lml.add_to_all("group", filename)
        lml.dump()
        master.merge(lml)
        line_count += 1

    print("Total files " + str(line_count))

    print("All rules " + str(len(master)))
    print(str(master))
    html = master.to_html_table(html_table_format)
    # print(html)
    root.clipboard_clear()
    root.clipboard_append(html)


def filename_to_group_name(filename):
    """
    Derive an 'group' name from the filename (based on David's search/grep files)
    @param filename:
    @return:
    """
    filename = filename.replace(".txt", "")
    filename = filename.replace("-greps-", "-")
    filename = filename.replace("greps", "")
    filename = filename.replace("_-", "-")
    filename = filename.strip("-")
    filename = filename.strip("_")
    return filename
