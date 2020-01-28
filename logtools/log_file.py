#  Sky Logtools 2020.
#
#  Richard Wakelin
import datetime
from enum import Enum

from logtools.log_entry import LogEntry, EntrySource, EntryType
# TODO: Review imports
import logtools


class LogType(Enum):
    unknown = 0
    mw = 1
    pa = 2


class LogFile:
    def __init__(self, file_path, log_type=LogType.unknown):
        self.items = []
        self.file_path = file_path
        self.constItems = dict()
        self.log_type = log_type
        self.poor_formatted_items = []

        self.last_known_utc = None

    def reset_to_epoch(self):
        self.last_known_utc = datetime.datetime(1970, 1, 1)

    def update_utc_sequence(self, utc):
        if utc is None:
            utc = self.last_known_utc
        else:
            self.last_known_utc = utc
        return utc

    def summary(self):
        print(f"File {self.file_path}")
        print(f"  Items {len(self.items)}")
        print(f"  Const items {self.constItems}")
        print(f"{self.consts_to_string()}")

    # Find the date-based insertion index.
    # Optionally provide a start_min_index as an optimisation
    # Requires start_min_index MUST be a valid index
    def find_insert_index(self, utc, start_min_index=0):

        item_count = len(self.items)

        # Trivial case - empty list
        if item_count == 0:
            return 0

        i_min = start_min_index
        i_max = item_count - 1

        if i_min >= i_max:
            print("Past end of source -> so insert at end")
            return i_max + 1

        val_min = self.items[i_min].datetime
        val_max = self.items[i_max].datetime

        i_mid = i_min
        # Iteration count
        i = 0

        while i_min < i_max:
            i += 1
            i_mid = (i_max + i_min) // 2
            val_mid = self.items[i_mid].datetime

            # print(f"{i_min} = {val_min}  -  {i_mid} = {val_mid}  -  {i_max} = {val_max}")

            if val_mid <= utc:
                # print(f"mid < utc {val_mid}  <  {utc}")
                i_min = i_mid + 1
                if i_min == i_max:
                    print(f"Returning min as range is empty {val_mid}  result={i_min}  i={i}")
                    return i_min
                val_min = self.items[i_min].datetime
            # elif val_mid > utc:
            else:
                # print(f"mid > utc {val_mid}  >  {utc}")
                i_max = i_mid
                val_max = val_mid

        print(f"Returning mid {val_mid}  result= {i_mid}  i={i}")

        return i_mid

    # Merges - requires chronologically sorted logs (i.e. no sorting within each log)
    def merge(self, log):
        if __name__ == "__main__":
            print("Merging... TODO")

        # Dummy name
        result = LogFile("Merge")

        # Make "source" the longest list and "merge" the other one
        source = self
        merge = log

        if len(log.items) > len(self.items):
            source = log
            merge = self

        result.items.extend(source.items)

        # Now add in the "merge" items
        insert_index = 0

        for item in merge.items:
            insert_index = result.find_insert_index(item.datetime, insert_index)
            result.items.insert(insert_index, item)

        print("TODO: Merge")
        print(f"Merge source: {len(source.items)}")
        print(f"Merge merge: {len(merge.items)}")
        print(f"Merge results: {len(result.items)}")

        return result

    def dump(self):
        for item in self.items:
            if isinstance(item, LogEntry):
                print(f"Item: {item.datetime}")

    def update_consts(self, name, dict_vals):
        if dict_vals is not None:
            name_dict = self.constItems.get(name)
            if name_dict is None:
                name_dict = dict()
                self.constItems[name] = name_dict
            name_dict.update(dict_vals)

    def consts_to_string(self):
        result = str()

        for section, items_dic in self.constItems.items():
            result += section
            result += "\r\n"
            for key, value in items_dic.items():
                result += f"    {key} : {value}\r\n"

        return result

    def serialize_as_mw(self):
        result = ""

        for item in self.items:
            result += item.as_mw()

        return result

    def export_as_mw(self, file_path):
        text = self.serialize_as_mw()

        with open(file_path, mode="w") as file:
            file.write(text)

    def evaluate_keys(self):
        keys_dict = {}
        for item in self.items:
            item.evaluate_keys(keys_dict)
        return keys_dict

    def evaluate_values(self, key):
        values_dict = {}
        for item in self.items:
            item.evaluate_value(key, values_dict)
        return values_dict

    # TODO: Review - Test code
    def subset(self, key):
        result = []

        for log_item in self.items:
            if key in log_item.items:
                result.append(log_item)

        return result


    def html_doc_head(self):
        return """
        <!DOCTYPE html>
<html>
<head>
<style>
body {font-family: monospace; background-color: white;}
h1   {color: blue;}
p    {color: black;}
p {
  margin: 0em;
}
p.red     {color: red;}
p.green     {color: green;}
p.blue     {color: blue;}
p.grey     {color: grey;}
</style>
</head>
<body>
"""

    def html_doc_tail(self):
        return """
        
</body>
</html>
        """

    def html_item_head(self):
        return None


    # TODO: Enhance html
    def serialize_as_html(self):
        result = self.html_doc_head()
        item_class = ""

        for item in self.items:
            if item.source == EntrySource.user:
                item_class = ' class="red"'
            else:
                item_class = ""

            if item.source == EntrySource.driver:
                item_class = ' class="green"'
            if item.source == EntrySource.middleware:
                item_class = ' class="blue"'

            if item.entry_type == EntryType.mil:
                item_class = ' class="grey"'

            result += "<p" + item_class + ">"
            result += item.as_mw()

            file = item.items.get("M")
            if file:
                # href = "http://opengrok-uk-1.cisco.com:8080/source/s?refs=" + file + "&project=STB_SW"
                # http://opengrok-uk-1.cisco.com:8080/source/search?q=&defs = & refs = & path = spm_client.c & hist = & type = & project = STB_SW

                href = "http://opengrok-uk-1.cisco.com:8080/source/search?path=" + file + "&project=STB_SW"
                result += '<a href="' + href + '">GROK</a>'

            result += "</p>"

        result += self.html_doc_tail()

        return result

    def export_as_html(self, file_path):
        text = self.serialize_as_html()

        with open(file_path, mode="w") as file:
            file.write(text)
