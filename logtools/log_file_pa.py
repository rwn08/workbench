#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin

"""
The Sky Q PA0 file.
"""
import json
import os

# import log_file

from logtools import LogFile, LogType
from logtools.json_utils import *
from logtools.index import *
from logtools.log_entry_pa import LogEntryPa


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

        self.index = None

        # print("PA init " + file_path)
        super(LogFilePa, self).__init__(file_path, LogType.pa, True)

    def read_parse(self):
        file_path = self.file_path

        # Fail gracefully if the file doesn't exist
        if not os.path.exists(file_path):
            return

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

                    # print("Key " + key)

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
