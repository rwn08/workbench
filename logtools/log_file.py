#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
Base type for log files. This should be sub-classed to perform any custom parsing.
"""

import datetime
import glob
import html
import json
import os
import traceback
from enum import Enum
from pprint import pprint

from logtools import create_file_path_list
from logtools.log_entry import LogEntry, EntrySource, EntryType
from logtools.time_range import TimeRange


class LogType(Enum):
    """
    The type of a log - may need deprecation as isinstance check would be guaranteed to be accurate
    and scale with additional types.
    """
    unknown = 0
    mw = 1
    pa = 2
    cherry = 3
    llama = 4


class LogFile:
    """
    Base type for logs.
    """

    def __init__(self, file_path: str, log_type=LogType.unknown, full_parse=True):
        """
        init
        """
        self.items: [LogEntry] = []
        self.file_path = file_path
        self.constItems = {}
        self.log_type = log_type
        self.poor_formatted_items = []

        self.last_known_utc = None
        self.full_parse = full_parse
        self.earliest_time = None
        self.latest_time = None

        self.read_parse()

    def read_parse(self):
        """
        Read and parse the file - creating entries for each line
        """

        file_path = self.file_path

        # Fail gracefully if the file doesn't exist
        if not os.path.exists(file_path):
            return

        try:
            with open(file_path, 'r', encoding="ISO-8859-1") as file:
                lines = file.readlines()

                # Record a last known time, so we can tag non-timestamped entries
                self.reset_to_epoch()
                utc = self.last_known_utc
                count = 0

                for line in lines:

                    # Create item and add to list
                    item = self.create_entry(line, self.full_parse)
                    self.items.append(item)

                    if item.is_canonical:
                        # Get any known UTC and update the file's running UTC (this assumes events are sequential)
                        utc = item.datetime
                        # OR grab the last known UTC
                        utc = self.update_utc_sequence(utc)

                    else:
                        if len(line) > 2:
                            self.poor_formatted_items.append(item)

                    item.datetime = utc

                    count += 1
                    if count % 100000 == 0:
                        print("Line parse count " + str(count))
        except BaseException as err:
            print("File open error: " + file_path)
            print(err)
            traceback.print_tb(err.__traceback__)

    def create_entry(self, line, full_parse):
        """
        Create an appropriate entry from the line.
        """
        raise Exception("Sub-classes MUST implement")
        return None

    def reset_to_epoch(self):
        """
        Set the last known UTC time to be the standard UNIX epoch. This should be reset when
        parsing a new file.

        As logs tend to be incremental we can maintain a last-known UTC to apply an (approximate)
        time to non-timestamped entries. This may need review, but ensuring each log entry has a
        timestamp simplifies the process of merging logs.
        """
        self.last_known_utc = datetime.datetime(1970, 1, 1)

    def update_utc_sequence(self, utc):
        """
        Takes a UTC (or None) as the next (chronological) event in a log. If the UTC is present we
        update the file's "last_known_utc". If it is None we return the last known - with the
        intention that calling-code will timestamp the event with the last known UTC.
        :param utc:
        :return:
        """
        if utc is None:
            utc = self.last_known_utc
        else:
            self.last_known_utc = utc
        return utc

    def summary(self, deep=True):
        """
        Review: Print a summary of a log file.
        """
        result = []
        result.append("File " + self.file_path)
        result.append(f"  Items {len(self.items)}")
        # result.append(f"  Const items {self.constItems}")
        # result.append(f"{self.consts_to_string()}")
        result.append("Time range")
        result.append(f"  {self.earliest_time}")
        result.append(f"  {self.latest_time}")
        result.append(f"Non-canonically formatted lines {len(self.poor_formatted_items)}")
        if deep:
            for line in self.poor_formatted_items:
                result.append(line.__str__())
            result.append(f"Non-canonically formatted lines {len(self.poor_formatted_items)}")
        return "\n".join(result)

    def update_time_span(self):
        self.earliest_time = None
        self.latest_time = None

        for item in self.items:
            if item.datetime is not None:
                if item.datetime.year > 2000:
                    self.earliest_time = item.datetime
                    break

        for item in reversed(self.items):
            if item.datetime is not None:
                if item.datetime.year > 2000:
                    self.latest_time = item.datetime
                    break

    def find_insert_index(self, utc, start_min_index=0):
        """
        Find the date-based insertion index.
        Optionally provide a start_min_index as an optimisation
        Requires start_min_index MUST be a valid index
        """

        item_count = len(self.items)

        # Trivial case - empty list
        if item_count == 0:
            return 0

        i_min = start_min_index
        i_max = item_count - 1

        if i_min >= i_max:
            # print("Past end of source -> so insert at end")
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
                    # print(f"Returning min as range is empty {val_mid}  result={i_min}  i={i}")
                    return i_min
                val_min = self.items[i_min].datetime
            # elif val_mid > utc:
            else:
                # print(f"mid > utc {val_mid}  >  {utc}")
                i_max = i_mid
                val_max = val_mid

        # print(f"Returning mid {val_mid}  result= {i_mid}  i={i}")

        return i_mid

    def merge(self, log):
        """
        Merges - requires chronologically sorted logs (i.e. no sorting within each log)
        """
        if __name__ == "__main__":
            print("Merging...")

        # Dummy name
        result = LogFile("Merge")

        # Make "source" the longest list and "merge" the other one
        source = self
        merge = log

        if len(log.items) > len(self.items):
            source = log
            merge = self

        # Copy source (TODO: Use copy)
        result.items.extend(source.items)
        result.poor_formatted_items.extend(source.poor_formatted_items)

        # Now add in the "merge" items
        insert_index = 0

        for item in merge.items:
            insert_index = result.find_insert_index(item.datetime, insert_index)
            result.items.insert(insert_index, item)

        for poor in merge.poor_formatted_items:
            result.poor_formatted_items.append(poor)

        result.update_time_span()

        # print("Merge source: " + str(len(source.items)))
        # print("Merge merge: " + str(len(merge.items)))
        # print("Merge results: " + str(len(result.items)))

        return result

    def dump(self):
        """
        REVIEW: A quick print/dump of the times in a log file - for debug
        """
        for item in self.items:
            if isinstance(item, LogEntry):
                print("Item: " + str(item.datetime))

    def full_parse(self):
        """
        Loops through all log entries and ensures that they have been fully parsed (in the event
        that lazy parsing has been used, so full parsing has been postponed).
        :return:
        """
        for item in self.items:
            # All items SHOULD be LogEntry
            item.parse_full()

    def mask_items_key_value(self, key, value=None, mask=True):
        """
        Loops through all log entries and masks (on or off) if key is present and has value
        (None == *)
        :return:
        """
        for item in self.items:
            # All items SHOULD be LogEntry
            found_value = item.items.get(key)
            if found_value:
                if value is None:
                    item.masked = mask
                elif found_value == value:
                    item.masked = mask

    def mask_items_key_value_contains(self, key, value=None, mask=True):
        """
        Loops through all log entries and masks (on or off) if key is present and value contains
        (None == *)
        :return:
        """
        for item in self.items:
            # All items SHOULD be LogEntry
            found_value = item.items.get(key)
            if found_value:
                if value is None:
                    item.masked = mask
                elif found_value.find(value) != -1:
                    item.masked = mask

    def mask_items_by_type(self, entry_type, mask=True):
        """
        Loops through all log entries and masks (on or off) if type matches
        :return:
        """
        for item in self.items:
            if item.entry_type == entry_type:
                item.masked = mask

    def unmask_all_items(self):
        self.mask_all_items(False)

    def mask_all_items(self, mask=True):
        """
        Loops through all log entries and masks (on or off)
        :return:
        """
        for item in self.items:
            item.masked = mask

    def mask_items_by_time(self, time_range: TimeRange):
        """
        Loops through all log entries and masks items outside the time_range
        :return:
        """
        # Ignore log items until we know a timestamp
        last_known_time = None
        mask = True
        for item in self.items:
            if item.datetime is not None:
                last_known_time = item.datetime

            if last_known_time is not None:
                mask = not time_range.in_range(item.datetime)

            item.masked = mask

    def highlight_items_by_type(self, entry_type, highlight=10, absolute=True):
        """
        Loops through all log entries and highlights if type matches
        :return:
        """
        for item in self.items:
            if item.entry_type == entry_type:
                item.set_highlight(highlight, absolute)

    def highlight_items_key_value(self, key, value=None, highlight=10, absolute=True):
        """
        Loops through all log entries and masks (on or off) if key is present and has value
        (None == *)
        :return:
        """
        for item in self.items:
            # All items SHOULD be LogEntry
            found_value = item.items.get(key)
            if found_value:
                if value is None:
                    item.set_highlight(highlight, absolute)
                elif found_value == value:
                    item.set_highlight(highlight, absolute)

    def update_consts(self, name, dict_vals):
        """
        Consts are named-dictionaries of dictionaries. E.g.
        cpu:
            speed: 1000
            wordsize: 32
        memory:
            speed: 600
            max: 2Gb

        update_consts therefore ensures there is a dictionary entry for "name" and updates the
        dictionary associated with name.
        """
        if dict_vals is not None:
            # Ensure the "section" of the consts dictionary is created
            name_dict = self.constItems.get(name)
            if name_dict is None:
                name_dict = {}
                self.constItems[name] = name_dict

            # Update items
            name_dict.update(dict_vals)

    def consts_to_string(self):
        """
        Consts is a dictionary with each item (section) being a dictionary. In other words a
        (2 tier tree).
        """
        result = str()

        for section, items_dic in self.constItems.items():
            result += section
            result += "\n"
            for key, value in items_dic.items():
                result += "    " + key + " : " + str(value) + "\n"
        # It appears that \n in the string is sufficient (on PC) to produce \r\n in final file.
        return result

    def serialize_as_mw(self):
        """
        Creates a string of all items in the file (in MW format)
        """
        return ''.join([item.as_mw() for item in self.items])

    def export_as_mw(self, file_path):
        """
        Serialise and save in MW format
        """
        text = self.serialize_as_mw()

        with open(file_path, mode="w") as file:
            file.write(text)

    def serialize_as_pattern(self):
        """
        Creates a string of all items in the file (in pattern format)
        """
        return ''.join([item.as_pattern() for item in self.items])

    def export_as_pattern(self, file_path):
        """
        Serialise and save in pattern format
        """
        text = self.serialize_as_pattern()

        with open(file_path, mode="w") as file:
            file.write(text)

    def to_pattern_set(self):
        result = set()
        for item in self.items:
            result.add(item.as_pattern())
        return result

    def evaluate_keys(self):
        """
        Creates a dictionary of the aggregate of all the keys found across all items (no values)
        :return dictionary of keys found
        """
        keys_dict = {}
        for item in self.items:
            item.evaluate_keys(keys_dict)
        return keys_dict

    def evaluate_values(self, key):
        """
        Returns a dict of the values for this key each with a count across all items.
        Keys in items:
            Error: Panic
            Error: Relax
            Warning: Don't bother
            Error: Panic
        -> Key "Error" would return:
            Panic: 2
            Relax: 1

        :returns dictionary where keys are the values found under the given key, the value is the
        count of how often the value occurs.

        """
        values_dict = {}
        for item in self.items:
            item.evaluate_value(key, values_dict)
        return values_dict

    # TODO: Review - Test code
    def create_selection_by_key(self, key):
        """
        Creates an array of log entries which have a given key (of ANY value).
        """
        result = []

        for log_item in self.items:
            if key in log_item.items:
                result.append(log_item)

        return result

    @staticmethod
    def smart_combine(folder_path="."):
        """
        Test a folder to see which types of logs it contains, then merge to appropriate log.
        """
        from logtools import LogFileLlama
        from logtools import LogFileCherry

        log_classes = []
        log_classes.append(LogFileLlama)
        log_classes.append(LogFileCherry)

        # Get file names ONLY for the folder
        files = [f.name for f in os.scandir(folder_path) if f.is_file()]

        combined_log = None

        for cls in log_classes:
            is_root = cls.is_root_folder(cls, folder_path, files)
            if is_root:
                print(str(is_root) + ' ' + cls.__name__)

                # The list of top-level files isn't enough to merge - we need deep file list.
                paths = create_file_path_list(folder_path, exclusion_list=cls.exclude_files())
                # paths = [os.path.join(folder_path, name) for name in files]

                combined_log = LogFile.combine_logs(files_list=paths, log_class=cls)
                break

        return combined_log

    @staticmethod
    def signature_files():
        """
        An array of file names that identify a folder as being of this log type.
        """
        print("LogFile signature_files - SUB-CLASS to implement - TODO - throw exception")
        return []

    @staticmethod
    def exclude_files():
        """
        An array of file names (or fragments) to exclude from merge (combine) operations.
        """
        print("LogFile signature_files - SUB-CLASS to implement - TODO - throw exception")
        return ['log_combined', 'combined.log', '.html', '.wav', 'skyversion.txt', 'version.txt', 'rdk_shell.log', '.tgz', '.gz']

    @staticmethod
    def is_root_folder(cls, root_folder, file_list):
        """
        Determine from a list of file names if this is a log folder for this class of logs

        Requires only that ANY of the given file names is present.
        """
        result = False

        key_files = cls.signature_files()
        for key in key_files:
            if key in file_list:
                result = True
                break

        return result

    @staticmethod
    def pre_process_gz(folder_path):
        """
        Find .gz files and if their counterpart (unzipped) file is missing
        unzip. Remove the .gz

        NOTE: This has NO safety-checks - it can be used in any folder.
        """
        files_list = create_file_path_list(folder_path)

        import gzip

        for file in files_list:
            ext = file[-3:]
            if ext == ".gz":
                unzipped = file[:-3]

                if unzipped not in files_list:
                    import shutil
                    with gzip.open(file, 'rb') as f_in:
                        with open(unzipped, 'wb') as f_out:
                            shutil.copyfileobj(f_in, f_out)
                os.remove(file)

    @staticmethod
    def combine_logs(folder_path=".", files_list=None, log_class=None):
        """
        Combine (merge) logs into one LogFile

        FEATURE: Use class specific exclusions
        """
        # HACK: Preprocess GZ
        LogFile.pre_process_gz(folder_path)

        if files_list is None:
            files_list = create_file_path_list(folder_path, exclusion_list=['combined.log', '.html', '.wav', 'skyversion.txt', 'version.txt', 'rdk_shell.log'])

        pprint(f"Files: {files_list}")

        # Dummy (generic) filename
        master = LogFile("dummy")

        for file in files_list:
            log = log_class(file)
            master = master.merge(log)

        # FIXME: TEST CODE !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

        mods = master.evaluate_values("module")
        print(f"Modules: {len(mods)}")
        print(json.dumps(mods, sort_keys=False, indent=4))

        master.highlight_items_key_value("module", 'CommandAndControlServer')

        master.update_time_span()
        master.summary(deep=False)
        interval = datetime.timedelta(seconds=1)
        master.export_as_html("log_llama.html", interval)
        master.export_as_mw("log_combined.log")
        # END ========================



        return master

    def html_doc_head(self):
        """
        The fixed HTML header when serializing as HTML.
        """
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
p.orange     {color: DarkOrange;}
p.gold     {color: gold;}

.nds     {background-color:White;}
.drv     {background-color:WhiteSmoke;}
.pa     {background-color:LightGoldenrodYellow;}
.lla     {background-color:#e6f3ff;
  border-left: 6px solid blue;
}
.che     {background-color:#ffe6ea;
  border-left: 6px solid red;
}

.hi     {background-color: gold;}

p.hi1      {background-color: gold;}
p.gap      {background-color: DarkGrey;}

p.black     {color: black;}
p.dark     {color: DarkGrey;}
p.magenta     {color: magenta;}

p.green     {color: green;}
p.blue     {color: blue;}
p.grey     {color: grey;}
</style>
</head>
<body>
"""

    def html_doc_tail(self):
        """
        The fixed HTML footer when serializing as HTML.
        """
        return """
        
</body>
</html>
        """

    def html_item_head(self):
        """
        Unused
        """
        return None

    def serialize_as_html(self, gap_interval=None):
        """
        Serialize as HTML
        """
        result = [self.html_doc_head()]

        last_time = None

        for item in self.items:

            if item.masked:
                continue

            if gap_interval is not None:
                if last_time is not None:
                    interval = item.datetime - last_time
                    if interval > gap_interval:
                        result.append("<p class='gap'><br/></p>")

            last_time = item.datetime

            item_class = ""

            if item.source == EntrySource.user:
                item_class = "pa"
            if item.source == EntrySource.driver:
                item_class = "drv"
            if item.source == EntrySource.middleware:
                item_class = "nds"
            if item.source == EntrySource.llama:
                item_class = "lla"
            if item.source == EntrySource.cherry:
                item_class = "che"

            if item.entry_type == EntryType.mil:
                item_class += " blue"
            elif item.entry_type == EntryType.error:
                item_class += " red"
            elif item.entry_type == EntryType.warning:
                item_class += " orange"
            elif item.entry_type == EntryType.fatal:
                item_class = "hi red"
            elif item.entry_type == EntryType.info:
                item_class += " blue"
            elif item.entry_type == EntryType.debug:
                item_class += " black"
            elif item.entry_type == EntryType.trace:
                item_class += " dark"
            elif item.entry_type == EntryType.priority:
                item_class += " magenta"
            elif item.entry_type == EntryType.kern_error:
                item_class += " red"
            elif item.entry_type == EntryType.kern_alert:
                item_class += " red"
            elif item.entry_type == EntryType.kern_warning:
                item_class += " orange"
            elif item.entry_type == EntryType.kern_info:
                item_class += " orange"
            elif item.entry_type == EntryType.kern_emerg:
                item_class += " orange"
            elif item.entry_type == EntryType.kern_notice:
                item_class += " orange"

            if item.highlight > 0:
                item_class += " hi1"

            # Expand the text string
            if len(item_class) > 0:
                item_class = ' class="' + item_class + '"'

            result.append("<p" + item_class + ">")
            result.append(html.escape(item.as_mw()))

            file = item.items.get("M")
            if file:
                # href = "http://opengrok-uk-1.cisco.com:8080/source/s?refs=" + file + "&project=STB_SW"
                # http://opengrok-uk-1.cisco.com:8080/source/search?q=&defs = & refs = & path = spm_client.c & hist = & type = & project = STB_SW

                # href = "http://opengrok-uk-1.cisco.com:8080/source/search?path=" + file + "&project=STB_SW"
                # http://opengrok-uk-1.synamedialabs.com:8080/source/
                href = "http://opengrok-uk-1.synamedialabs.com:8080/source/search?path=" + file + "&project=STB_SW"
                result.append('<a href="' + href + '">GROK</a>')

                # Deep link (doesn't work - sub-paths vary)
                # line_ref = ""
                # line = item.items.get("L")
                # if line:
                #     line_ref = "#" + line
                # # http://opengrok-uk-1.synamedialabs.com:8080/source/xref/STB_SW/DARWIN_PLATFORM/DARWIN_OFS/src/ofs.c#174
                # href = "http://opengrok-uk-1.synamedialabs.com:8080/xref/STB_SW/DARWIN_PLATFORM/DARWIN_OFS/src/" + file + line_ref
                # result.append(' <a href="' + href + '">source</a>')

            result.append("</p>")

        result.append(self.html_doc_tail())

        return ''.join(result)

    def export_as_html(self, file_path, gap_interval=None):
        """
        Serialize and save
        """
        text = self.serialize_as_html(gap_interval)

        with open(file_path, mode="w") as file:
            file.write(text)
