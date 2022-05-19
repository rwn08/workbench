#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
The Sky Q PA0 file.
"""
import json
import os

#import log_file

from logtools import LogEntry, LogFile, LogType, EntrySource
from logtools.json_utils import *
from logtools.index import *
from logtools.log_entry import ParseLevel
from logtools.log_time import convert_ms_time
from logtools.string_utils import is_string_type


class LogEntryPa(LogEntry):
    """
    A log entry for a PA file.
    """

    # Global - if enabled filters all key-presses from the MW serialization. A bit hacky.
    filter_keys = False

    def __init__(self, raw, parent_log):
        """
        init
        """
        super(LogEntryPa, self).__init__(raw, parent_log, full_parse=True)
        self.source = EntrySource.user

    def is_user_input(self):
        """
        Boolean check if the event is a key-press.
        :return:
        """
        trigger_id = self.items.get("trigger_id")

        if trigger_id == "userInput":
            return True

        return False

    def key_hack(self):
        """
        Inserts KEY_PRESS: code=0x ...etc... on "userInput" events to allow the mtlog script to pattern match
        against it.
        """

        if self.is_user_input():
            trigger_input = self.items.get("trigger_input")

            if trigger_input:
                dest = ""

                evt = self.items.get("evt")

                if evt:
                    dest = evt

                key_press = "KEY_PRESS: code=0x(" + trigger_input + ") sent to '" + dest + "' "
                # print(key_press)
                return key_press

        return ""

    def as_mw(self):
        """
        Serialize in MW format
        """
        # NDS: ^[2019:12:18 05:47:24]0000000071.177055 !MIL    -VGV          		< p:0x000010c3 P:CA t:0x7604a450 T:no name M:SKYOB_SKY7278_BCM7278_LNUX_01/LittleEndian/relea F:NSKMAIN L:315 > NSKMU_ScanDevices:: exit

        if self.masked:
            return ""

        if LogEntryPa.filter_keys and self.is_user_input():
            return ""

        # KEY_PRESS: code=0x(?) sent to '?'
        key_hack_txt = self.key_hack()

        return "PA0: ^[" + self.datetime.strftime("%Y:%m:%d %H:%M:%S") + "]0000000000." + self.datetime.strftime(
            "%f") + " !INFO " + key_hack_txt + self.as_items() + "\n"

    def __repr__(self):
        """
        Pretty-print
        """
        return self.as_mw()

    def __parse_time__(self):
        """
        The implementation of the super parse time.
        """
        evt0 = get_json_node(self.raw, ["eventLog", 0])

        if evt0 is not None:

            time_ms_txt = evt0.get("timems")

            if time_ms_txt:
                time = convert_ms_time(time_ms_txt)
                if time:
                    self.datetime = time
                    # print(f"timems: {time}")
        pass

    # Class level filter
    filter_event_children = ["timems"]

    # You can fail fast without flagging failed ANY non-full status sets fail
    def __parse_full__(self):
        """
        The implementation of the super parse full.
        """
        evt0 = get_json_node(self.raw, ["eventLog", 0])
        # Events
        if evt0 is not None:

            for key, value in evt0.items():
                if key not in LogEntryPa.filter_event_children:
                    if is_string_type(value):
                        self.items[key] = value
                    elif type(value) is dict:
                        # Add 1st gen children in the form of
                        # parent_child : value
                        for sub_key, sub_value in value.items():
                            if is_string_type(sub_value):
                                self.items[key + "_" + sub_key] = sub_value
        # Translate action_id
        action_id = self.items.get("action_id")
        if action_id:
            translated = self.parent.translate_action_id(action_id)
            if translated:
                self.items["evt"] = translated
        self.parse_level = ParseLevel.full

    def __order_items__(self):
        """
        A list of items to put at the front of the serialisation (to make it more readable)
        """
        return ["action_id", "evt"]


class LogFilePa(LogFile):
    """
    The PA0 log is concatenation of JSON objects, each represents an event from the EPG.
    """

    @staticmethod
    def convert_to_json(raw):
        """
        Converts the raw file (which is NOT [quite] JSON) to a well formed JSON object (array of events).
        Just top and tail the content with array brackets [] and replace }{ with }, { to delimit objects.
        """
        text = ("[" + raw + "]").replace("}{", "}, {")
        # print(text)
        return json.loads(text)

    def load_index(self):
        """
        Load the index that maps IDs to readable event names.
        """
        dir_path = os.path.dirname(__file__)
        # print("------>" + dir_path)
        index_path = os.path.join(dir_path, "PA0_ids.txt")

        self.index = Index()
        self.index.load(index_path)
        # self.index.dump()

    def translate_action_id(self, action_id):
        """
        Get the human-readable event description from the index for the given ID.
        """
        result = None
        idx = self.index.items.get(action_id)
        if idx:
            result = idx.value
        return result

    def __init__(self, file_path=None):
        """
        Load and parse the PA0 log.
        """

        if file_path is None:
            file_path = "PA0.LOG"

        # print("PA init " + file_path)
        super(LogFilePa, self).__init__(file_path, LogType.pa, True)

        # Fail gracefully if the file doesn't exist
        if not os.path.exists(file_path):
            return

        self.index = None
        self.load_index()

        with open(file_path) as file:
            raw = file.read()

            json_doc = LogFilePa.convert_to_json(raw)

            # print(json.dumps(js, indent=4, sort_keys=False))

            # json.print()

            # Record a last known time, so we can tag non-timestamped entries
            self.reset_to_epoch()
            utc = self.last_known_utc

            for json_event in json_doc:

                # Create item and add to list
                item = LogEntryPa(json_event, self)
                self.items.append(item)

                # Consts =======
                self.update_consts("Source", json_event.get("source"))

                evt0 = get_json_node(json_event, ["eventLog", 0])

                # Consts
                if evt0 is not None:
                    # "None" parameter safe
                    self.update_consts("System info", get_json_node(evt0, ["action", "systemInfo"]))
                    self.update_consts("Remote", get_json_node(evt0, ["trigger", "remote"]))

                    #print("Key " + key)

            # END - for node in json.

        # Test code
        # keys_dict = self.evaluate_keys()

        # print("Keys")
        # print(keys_dict)

        # values_dict = self.evaluate_values("ref_id")
        # print("Values ref_id")
        # print(values_dict)
        # END -- test code


if __name__ == "__main__":
    print("Working Dir: " + os.getcwd())
