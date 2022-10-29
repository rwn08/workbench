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

from logtools import LogFile, LogType, LogEntry, os
from logtools.log_entry import EntrySource, EntryType
from logtools.string_utils import is_at, skip_whitespace, extract_delimited
from logtools.log_time import short_month_to_int
import glob
import string


class LogEntryLlama(LogEntry):
    """
    Llama log file entry
    """

    # Type (the type numbering is completely arbitrary)
    # 1  2022 Aug 10 09:13:59.021268 audio_server[4803]:  AudioALSADeviceParser/D (4803/4803):
    # 2  2022-10-13:09:29:26:829368:CHK Check RFC
    # 3  2022-10-13 08:32:23 /media/apps/etc/certs does not exist
    # 4  221013-09:29:37.053375 WEBCONFIG: generated uuid is f98e81bc-fb66-4517-816e-674c6dfae3f7
    # 5  Oct 13 08:29:26.280190 : udhcpc : deconfig,wlan0:0,,,,DNS=,
    # 6  13.10.2022_08:32.20: /lib/rdk/swupdate_utility.sh: cdl_flashed_file_name file not found !!!
    # 7  [101322-09:32:26:428191296] [pid=15664] DOWNLOAD_APP_MODULE = notowoff2
    # 8  Thu Oct 13 08:30:10 UTC 2022:Arguments - 1st:check-entry, 2nd:vm_cpu_temp-check.sh, 3rd:
    # 9  10-13-22-08-37AM-core_log.txt
    #        |   |  |  |  |  |      |
    #        4   8  11 14 17 20     27
    # 1  nnnn AAA nn nn:nn:nn.nnnnnn audio_server[4803]:  AudioALSADeviceParser/D (4803/4803):
    # 2  nnnn-nn-nn:nn:nn:nn:nnnnnn:CHK Check RFC
    # 3  nnnn-nn-nn nn:nn:nn /media/apps/etc/certs does not exist
    # 4  nnnnnn-nn:nn:nn.nnnnnn WEBCONFIG: generated uuid is f98e81bc-fb66-4517-816e-674c6dfae3f7
    # 5  AAA nn nn:nn:nn.nnnnnn : udhcpc : deconfig,wlan0:0,,,,DNS=,
    # 6  nn.nn.nnnn_nn:nn.nn: /lib/rdk/swupdate_utility.sh: cdl_flashed_file_name file not found !!!
    # 7  [nnnnnn-nn:nn:nn:nnnnnnnn] [pid=15664] DOWNLOAD_APP_MODULE = notowoff2
    # 8  AAA AAA nn nn:nn:nn AAA nnnn:Arguments - 1st:check-entry, 2nd:vm_cpu_temp-check.sh, 3rd:
    # 9  nn-nn-nn-nn-nnAA-AAre_log.txt
    #        |   |  |  |  |  |      |
    #        4   8  11 14 17 20     27

    line_signatures = [
        "nnnn AAA nn nn:nn:",
        "nnnn-nn-nn:nn:nn:n",
        "nnnn-nn-nn nn:nn:n",
        "nnnnnn-nn:nn:nn.nn",
        "AAA nn nn:nn:nn.nn",
        "nn.nn.nnnn_nn:nn.n",
        "[nnnnnn-nn:nn:nn:n",
        "AAA AAA nn nn:nn:n",
        "nn-nn-nn-nn-nnAA-A"
    ]

    line_formats = [
        [0, "padding to map type to index"],
        [27, "%Y %b %d %H:%M:%S.%f"],
        [26, "%Y-%m-%d:%H:%M:%S:%f"],
        [19, "%Y-%m-%d %H:%M:%S"],
        [22, "%y%m%d-%H:%M:%S.%f"],
        [22, "%b %d %H:%M:%S.%f"],
        [19, "%d.%m.%Y_%H:%M.%S"],
        [23, "[%m%d%y-%H:%M:%S:%f"],
        [28, "%a %b %d %H:%M:%S UTC %Y"],
        [16, "%m-%d-%y-%I-%M%p"]
    ]

    def __init__(self, raw, parent_log, full_parse=True):
        """
        init
        """
        super(LogEntryLlama, self).__init__(raw, parent_log, full_parse)
        self.canonical_time_type = 0

    def __parse_time__(self):
        """
        Implementation of the time parsing function
        """
        self.canonical_time_type = LogEntryLlama.get_canonical_sub_type(self.raw)
        self.is_canonical = self.canonical_time_type != 0
        if self.is_canonical:
            self.datetime = LogEntryLlama.get_date_microsecond_time(self.raw, self.canonical_time_type)

    # You can fail fast without flagging failed ANY non-full status sets fail
    def __parse_full__(self):
        """
        Implementation of the full parsing function

        Llama
        2022 Aug 10 09:13:59.021268 audio_server[4803]:  AudioALSADeviceParser/D (4803/4803): 	current mCardIndex = 0,
        """

        # FIXME: HACK
        return

        if self.is_canonical:

            self.source = EntrySource.unknown

            tag_start = self.raw.find("[", 18)

            # tag end is the first " " after the start of the sub-type
            tag_end = self.raw.find("]", tag_start)

            bracket_term = extract_delimited(self.raw)

            if bracket_term is not None:
                items = bracket_term.split(',')

                # TODO FIXME: Range checks
                mod = 'unknown'
                level = '?'
                try:
                    mod = items[0].partition("=")[2].strip()
                    level = items[1].partition("=")[2].strip()
                except:
                    # FIXME:
                    # print(mod)
                    # print(level)
                    pass
                # UTC timestamp        module                 level     Free
                # 220503-10:16:38.001 [mod=SystemServerTiming,lvl=DEBUG] StartAlarmManagerService took to complete: 2ms

                # !ERROR etc
                if level == "DEBUG":
                    self.entry_type = EntryType.debug
                    # print("Milestone")
                elif level == "INFO":
                    self.entry_type = EntryType.info
                    # print("Error")
                elif level == "WARN":
                    self.entry_type = EntryType.warning
                    # print("Warning")
                elif level == "ERROR":
                    self.entry_type = EntryType.error
                    # print("Info")
                elif level == "TRACE":
                    self.entry_type = EntryType.trace
                elif level == "priority":
                    self.entry_type = EntryType.priority
                else:
                    print("Unknown level:" + level)

                self.items["module"] = mod

                # Everything else after tag_end is "free"-text
                first_non_whitespace = skip_whitespace(self.raw, tag_end + 1)
                self.items["free"] = self.raw[first_non_whitespace:]

    @staticmethod
    def get_canonical_sub_type(line):
        """
        A simple check to ensure the line looks well-formed, i.e. long enough to have a time field.
        """
        if len(line) < 18:
            return 0

        sub_type = 0

        scan = line[:18]
        sig = ""
        for c in scan:
            if c.isdigit():
                sig += "n"
            elif c.isalpha():
                sig += "A"
            else:
                sig += c

        if sig in LogEntryLlama.line_signatures:
            sub_type = LogEntryLlama.line_signatures.index(sig) + 1
            # print(str(sub_type) + " " + line)
        else:
            # print("Problem line: " + line + "   " + sig)
            pass

        return sub_type

    @staticmethod
    def is_canonical(line):
        """

        """
        sub_type = LogEntryLlama.get_canonical_sub_type(line)
        return sub_type != 0

    @staticmethod
    def get_date_microsecond_time(line, sub_type=0):
        """
        Gets the UTC datetime and adds the microsecond time.
        This is a streamlined version using fixed field positions.

        Llama
        2022 Aug 10 09:13:59.021268 audio_server[4803]:  AudioALSADeviceParser/D (4803/4803): 	current mCardIndex = 0
            |   |  |  |  |  |      |
            4   8  11 14 17 20     27
        """
        result = None

        if sub_type != 0:
            type_data = LogEntryLlama.line_formats[sub_type]
            length = type_data[0]
            format_str = type_data[1]
            time_str = line[:length]

            try:
                result = datetime.datetime.strptime(time_str, format_str)

                # Hack! Type 5 doesn't include YEAR, so we'll patch it with the current year.
                # Naturally this will be a problem at some time as the log time MAY NOT be in
                # the parser run-time year. For now it's better than nothing.
                if sub_type == 5 and result.year == 1900:
                    year = datetime.datetime.today().year
                    result = result.replace(year=year)
            except BaseException as err:
                print("get_date_microsecond_time " + str(err))
                # traceback.print_tb(err.__traceback__)
        else:
            print(f"get_date_microsecond_time failed usec sanity check {line}")
            pass

        return result


class LogFileLlama(LogFile):
    """
    Llama log file
    """

    def __init__(self, file_path=None, full_parse=True):
        """
        init
        """
        if file_path is None:
            file_path = "uk.sky.cherry.log"

        super(LogFileLlama, self).__init__(file_path, LogType.cherry, full_parse)

        # Fail gracefully if the file doesn't exist
        if not os.path.exists(file_path):
            return

        try:
            with open(file_path) as file:
                lines = file.readlines()

                # Record a last known time, so we can tag non-timestamped entries
                self.reset_to_epoch()
                utc = self.last_known_utc
                count = 0

                for line in lines:

                    # Create item and add to list
                    item = LogEntryLlama(line, self, full_parse)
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
                        print("Llama parse count " + str(count))
        except BaseException as err:
            print("File open error: " + file_path)
            print(err)
            traceback.print_tb(err.__traceback__)


if __name__ == "__main__":
    print("Llama logs run as __main__")


def combine_logs():
    files = glob.glob("./*.log")

    pprint(f"Files: {files}")

    # FIXME: dummy filename
    master = LogFile("dummy")

    for file in files:
        log = LogFileLlama(file)
        master = master.merge(log)

    mods = master.evaluate_values("module")
    print(f"Modules: {len(mods)}")
    print(json.dumps(mods, sort_keys=False, indent=4))

    master.highlight_items_key_value("module", 'CommandAndControlServer')

    master.update_time_span()
    master.summary()
    interval = datetime.timedelta(seconds=1)
    master.export_as_html("log_llama.html", interval)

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
        "10-13-22-08-37AM-core_log.txt"
    ]

    for line in lines:
        sub_type = LogEntryLlama.get_canonical_sub_type(line)

        dt = LogEntryLlama.get_date_microsecond_time(line, sub_type)
        print(dt)
