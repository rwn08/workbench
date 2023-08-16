#!/usr/bin/python

#  Sky Logtools 2022.
#
#  Richard Wakelin

"""
Sky Llama Middleware log file
"""
import datetime
import json
import traceback
from pprint import pprint

from logtools import LogFile, LogType, os, file_utils
from logtools.file_utils import create_file_list, file_list_exclude
from logtools.log_entry_llama import LogEntryLlama
import glob


class LogFileLlama(LogFile):
    """
    Llama log file

    klass = globals()["class_name"]
    instance = klass()
    """
    item_class = globals()["LogEntryLlama"]
    # item_class = LogEntryLlama.__class__

    def mk(self):
        result = LogFileLlama.item_class()
        return result

    def __init__(self, file_path=None, full_parse=True):
        """
        init
        """
        if file_path is None:
            file_path = "sky-messages.log"

        super(LogFileLlama, self).__init__(file_path, LogType.llama, full_parse)

        # # Fail gracefully if the file doesn't exist
        # if not os.path.exists(file_path):
        #     return
        #
        # try:
        #     with open(file_path, 'r', encoding="ISO-8859-1") as file:
        #         lines = file.readlines()
        #
        #         # Record a last known time, so we can tag non-timestamped entries
        #         self.reset_to_epoch()
        #         utc = self.last_known_utc
        #         count = 0
        #
        #         for line in lines:
        #
        #             # Create item and add to list
        #             item = self.create_entry(line, full_parse)
        #             self.items.append(item)
        #
        #             if item.is_canonical:
        #                 # Get any known UTC and update the file's running UTC (this assumes events are sequential)
        #                 utc = item.datetime
        #                 # OR grab the last known UTC
        #                 utc = self.update_utc_sequence(utc)
        #
        #             else:
        #                 if len(line) > 2:
        #                     self.poor_formatted_items.append(item)
        #
        #             item.datetime = utc
        #
        #             count += 1
        #             if count % 100000 == 0:
        #                 print("Llama parse count " + str(count))
        # except BaseException as err:
        #     print("File open error: " + file_path)
        #     print(err)
        #     traceback.print_tb(err.__traceback__)

    def create_entry(self, line, full_parse):
        return LogEntryLlama(line, self, full_parse)


if __name__ == "__main__":
    print("Llama logs run as __main__")


def combine_logs():

    files = create_file_list(".", exclusion_list=['combined.log', '.html', '.wav', 'skyversion.txt', 'version.txt', 'rdk_shell.log'])

    pprint(f"Files: {files}")

    # Dummy filename
    master = LogFile("dummy")

    for file in files:
        log = LogFileLlama(file)
        master = master.merge(log)

    # FIXME: JUNK!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

    mods = master.evaluate_values("module")
    print(f"Modules: {len(mods)}")
    print(json.dumps(mods, sort_keys=False, indent=4))

    master.highlight_items_key_value("module", 'CommandAndControlServer')

    master.update_time_span()
    master.summary(deep=False)
    interval = datetime.timedelta(seconds=1)
    master.export_as_html("log_llama.html", interval)
    master.export_as_mw("log_combined.log")

    return master


def test_sub_types():
    lines = [
        "2022 Aug 10 09:13:59.021268 audio_server[4803]:  AudioALSADeviceParser/D (4803/4803):",
        "2022-10-13:09:29:26:829368:CHK Check RFC",
        "2022-10-13 08:32:23 /media/apps/etc/certs does not exist",
        "221013-09:29:37.053375 WEBCONFIG: generated uuid is f98e81bc-fb66-4517-816e-674c6dfae3f7",
        "Oct 13 08:29:26.280190 : udhcpc : deconfig,wlan0:0,,,,DNS=,",
        "13.10.2022_08:32.20: /lib/rdk/swupdate_utility.sh: cdl_flashed_file_name file not found !!!",
        "[101322-09:32:26:428191296] [pid=15664] DOWNLOAD_APP_MODULE = notowoff2",
        "Thu Oct 13 08:30:10 UTC 2022:Arguments - 1st:check-entry, 2nd:vm_cpu_temp-check.sh, 3rd:",
        "10-13-22-08-37AM-core_log.txt",
        "10.08.2023_14:26:17: /lib/rdk/swupdate_utility.sh: Looks like previous upgrade failed but flashed image status is showing success"
    ]

    for line in lines:
        sub_type = LogEntryLlama.get_canonical_sub_type(line)

        dt = LogEntryLlama.get_date_microsecond_time(line, sub_type)
        print(dt)
