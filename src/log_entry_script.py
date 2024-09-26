import datetime

from log_file import LogEntry
from string_utils import extract_delimited, skip_whitespace
from log_entry import EntryType, EntrySource


class LogEntryScript(LogEntry):
    """
    Middleware log file entry
    """

    def __init__(self, raw, parent_log, full_parse=True):
        """
        init
        """
        super(LogEntryScript, self).__init__(raw, parent_log, full_parse, entry_source=EntrySource.script)

    def __parse_time__(self):
        """
        Implementation of the time parsing function
        """
        self.is_canonical = LogEntryScript.is_canonical(self.raw)
        if self.is_canonical:
            self.datetime = LogEntryScript.get_date_microsecond_time(self.raw)

    # You can fail fast without flagging failed ANY non-full status sets fail
    def __parse_full__(self):
        """
        Implementation of the full parsing function
        2024-09-24 09:40:30.474397 [mod=Script,lvl=INFO] ScriptCommandAlias: Ok
        |    :    |    :    |    :    |    :    |    :    |         |         |         |         |
        0         10        20        30        40        50
        """
        if self.is_canonical:

            tag_start = self.raw.find("[", 25)

            # tag end is the first " " after the start of the sub-type
            tag_end = self.raw.find("]", tag_start)

            # [mod = InputManager, lvl = INFO]
            bracket_term = extract_delimited(self.raw)

            if bracket_term is not None:
                items = bracket_term.split(',')

                # Review: Range checks rather than consume exceptions?
                mod = 'unknown'
                level = '?'

                try:
                    mod = items[0].partition("=")[2].strip()
                    level = items[1].partition("=")[2].strip()
                except BaseException:
                    print("Exception in script line: " + self.raw)
                    print(mod)
                    print(level)
                    pass
                # UTC timestamp        module                 level     Free
                # 220503-10:16:38.001 [mod=SystemServerTiming,lvl=DEBUG] StartAlarmManagerService took to complete: 2ms

                self.entry_type = EntryType.from_string(level)

                self.items["module"] = mod

                # Everything else after tag_end is "free"-text
                first_non_whitespace = skip_whitespace(self.raw, tag_end + 1)
                self.items["free"] = self.raw[first_non_whitespace:]

    @staticmethod
    def is_canonical(line):
        """
        A simple check to ensure the line looks well-formed, i.e. long enough to have a time field.

        2024-09-24 09:11:30.590738 [] Ok
              |  |  |  |
              6  9  12 15
        """

        if len(line) <= 19:
            return False

        if not (line[4] == '-') or not (line[13] == ':') or not (line[19] == '.'):
            return False

        return True

    @staticmethod
    def get_date_microsecond_time(line):
        """
        Gets the UTC datetime and adds the microsecond time.
        This is a streamlined version using fixed field positions.

        2024-09-24 09:40:30.474397 [mod=Script,lvl=INFO] ScriptCommandAlias: Ok
        2024-09-24 09:11:30.590738 [] Ok
              |  |  |  |    |
              6  9  12 15   20

        """
        result = None

        # Basic sanity checks
        if line[8].isdigit() and line[18].isdigit():

            try:

                yr = int(line[0: 4])
                mon = int(line[5: 7])
                day = int(line[8: 10])
                hr = int(line[11: 13])
                mnt = int(line[14: 16])
                sec = int(line[17: 19])
                micro_secs = int(line[20:26])

                result = datetime.datetime(year=yr, month=mon, day=day,
                                           hour=hr, minute=mnt, second=sec, microsecond=micro_secs)
                # print("Time: " + time + ">", result.timestamp(), ">", micro_secs)
            except BaseException as err:
                pass
                # print("get_date_microsecond_time " + str(err))
        else:
            # print(f"get_date_microsecond_time failed usec sanity check {line}")
            pass

        return result