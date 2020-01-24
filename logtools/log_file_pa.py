import json
import os

#import log_file

from log_entry import *
from log_file import *
from log_file_mw import *
from log_time import *
# from log_list import *
from logtools import LogEntry, LogFile
from logtools.json_utils import *
from logtools.index import *


class LogEntryPa(LogEntry):
    def __init__(self, raw, parent_log):
        super().__init__(raw, parent_log)

    # NDS: ^[2019:12:18 05:47:24]0000000071.177055 !MIL    -VGV          		< p:0x000010c3 P:CA t:0x7604a450 T:no name M:SKYOB_SKY7278_BCM7278_LNUX_01/LittleEndian/relea F:NSKMAIN L:315 > NSKMU_ScanDevices:: exit
    # <<< Placeholder >>> 2019-12-18 05:47:52.347000

    def as_mw(self):
        return "PA0: ^[" + self.datetime.strftime("%Y:%m:%d %H:%M:%S") + "]0000000000." + self.datetime.strftime(
            "%f") + " !INFO " + self.as_items() + "\n"

    # Pretty-print
    def __repr__(self):
        return self.as_mw()


class LogFilePa(LogFile):

    @staticmethod
    def convert_to_json(raw):
        text = ("[" + raw + "]").replace("}{", "}, {")
        # print(text)
        return json.loads(text)



    def parse_js_event(self, event):
        pass


    def __init__(self, file_path=None):

        if file_path is None:
            file_path = "PA0.LOG"

        print("PA init " + file_path)
        super().__init__(file_path, LogType.pa)

        with open(file_path) as file:
            raw = file.read()

            json_doc = LogFilePa.convert_to_json(raw)

            # print(json.dumps(js, indent=4, sort_keys=False))

            # json.print()
            # pa_log = LogFile()


            filter_event_children = ["timems"]

            for json_event in json_doc:

                # Create item and add to list
                item = LogEntryPa(json_event, self)
                self.items.append(item)


                # Consts =======
                self.update_consts("Source", json_event.get("source"))



                evt0 = get_json_node(json_event, ["eventLog", 0])
                if evt0 is not None:
                    # "None" parameter safe
                    self.update_consts("System info", get_json_node(evt0, ["action", "systemInfo"]))
                    self.update_consts("Remote", get_json_node(evt0, ["trigger", "remote"]))


                    #print(f"Test node evt ======> {evt0}")

                    test = get_json_node(evt0, ["ref", "id"])
                    print(f"Test node ref-id ======> {test}")





                #print(type(event))
                event_log = json_event.get("eventLog")
                # print(event_log)
                if event_log:
                    if len(event_log) > 0:
                        time_ms_txt = event_log[0].get("timems")

                        if time_ms_txt:
                            time = convert_ms_time(time_ms_txt)
                            if time:
                                item.datetime = time
                                #print(f"timems: {time}")

                if evt0 is not None:
                    for key, value in evt0.items():
                        if key not in filter_event_children:
                            if type(value) is str:
                                item.items[key] = value
                            elif type(value) is dict:
                                # Add 1st gen children in the form of
                                # parent_child : value
                                for sub_key, sub_value in value.items():
                                    if type(sub_value) is str:
                                        item.items[key + "_" + sub_key] = sub_value

                    #print("Key " + key)

            # END - for node in json.
        self.summary()

        keys_dict = self.evaluate_keys()

        print("Keys")
        print(keys_dict)

        values_dict = self.evaluate_values("ref_id")
        print("Values ref_id")
        print(values_dict)



if __name__ == "__main__":
    print(f"Working Dir: {os.getcwd()}")

#     log_pa = LogFilePa("PA0.LOG")
#     log_pa.dump()
#
#     # index = Index()
#     # index.load("PA0_ids.txt")
#     # index.dump()
#
#     output_folder = "logtools_output"
#
#     if not os.path.exists(output_folder):
#         print(f"Creating output folder: {output_folder}")
#         os.mkdir(output_folder)
#     else:
#         print(f"Output folder: {output_folder} exists")
#
#
#
#
#     log_mw = LogFileMw()
#
#     log_merged = log_mw.merge(log_pa)
#
#     log_merged.export_as_mw("output.txt")
#
#     # Test filter by items that have a trigger ID
#     test_events = log_merged.subset("trigger_id")
#     print("Test events trigger_id")
#     print(test_events)
#
#     #lines = load_list("test_filter.txt")
#
#     # Dump - process list
#     print("==== Non-canonical lines ====")
#     print(log_mw.poor_formatted_items)
#     #dump_list(poor_format)
