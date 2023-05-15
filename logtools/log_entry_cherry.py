import datetime

from logtools import LogEntry, EntrySource, extract_delimited, EntryType, skip_whitespace


class LogEntryCherry(LogEntry):
    """
    Middleware log file entry
    """

    def __init__(self, raw, parent_log, full_parse=True):
        """
        init
        """
        super(LogEntryCherry, self).__init__(raw, parent_log, full_parse, entry_source=EntrySource.cherry)

    def __parse_time__(self):
        """
        Implementation of the time parsing function
        """
        self.is_canonical = LogEntryCherry.is_canonical(self.raw)
        if self.is_canonical:
            self.datetime = LogEntryCherry.get_date_microsecond_time(self.raw)

    # You can fail fast without flagging failed ANY non-full status sets fail
    def __parse_full__(self):
        """
        Implementation of the full parsing function

        -300101-01:03:52.146 [mod=SystemServer,lvl= INFO] StartAlarmManagerService
        -300101-01:03:52.147 [mod=AlarmManager,lvl= INFO] Current time only 232147, advancing to build time 1651569398000
        220503-10:16:38.001 [mod=SystemServerTiming,lvl=DEBUG] StartAlarmManagerService took to complete: 2ms
        220503-10:16:38.001 [mod=SystemServer,lvl= INFO] StartInputManagerService
        220503-10:16:38.002 [mod=InputManager,lvl= INFO] Initializing input manager, mUseDevInputEventForAudioJack=true


        """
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
                    print(mod)
                    print(level)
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
                    if len(level) > 0:
                        print("Unknown level:" + level)

                self.items["module"] = mod

                # Everything else after tag_end is "free"-text
                first_non_whitespace = skip_whitespace(self.raw, tag_end + 1)
                self.items["free"] = self.raw[first_non_whitespace:]

    @staticmethod
    def is_canonical(line):
        """
        A simple check to ensure the line looks well-formed, i.e. long enough to have a time field.

        -300101-01:03:52.147 [mod=AlarmManager,lvl= INFO] Current time only 232147, advancing to build time 1651569398000
        220503-10:16:38.001 [mod=SystemServerTiming,lvl=DEBUG] StartAlarmManagerService took to complete: 2ms
              |  |  |  |
              6  9  12 15
        """

        if len(line) <= 19:
            return False

        if not (line[6] == '-') or not (line[9] == ':') or not (line[15] == '.'):
            return False

        return True

    @staticmethod
    def get_date_microsecond_time(line):
        """
        Gets the UTC datetime and adds the microsecond time.
        This is a streamlined version using fixed field positions.

        220503-10:16:38.001 [mod=SystemServerTiming,lvl=DEBUG] StartAlarmManagerService took to complete: 2ms
              |  |  |  |
              6  9  12 15

        """
        result = None

        # Basic sanity checks
        if line[8].isdigit() and line[18].isdigit():

            try:

                yr = int(line[0: 2]) + 2000
                mon = int(line[2: 4])
                day = int(line[4: 6])
                hr = int(line[7: 9])
                mnt = int(line[10: 12])
                sec = int(line[13: 15])

                # Milli-sec after decimal --> 778
                micro_secs = int(line[16:19]) * 1000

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