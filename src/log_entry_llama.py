import datetime

from log_entry import LogEntry, EntrySource, EntryType
from string_utils import is_at, extract_between


class LogEntryLlama(LogEntry):
    """
    Llama log file entry

    Monday
    Tuesday
    Wednesday
    Thursday
    Friday
    Saturday
    Sunday
         6789
    """

    # Type (the type numbering is completely arbitrary)
    # 1  2022 Aug 10 09:13:59.021268 audio_server[4803]:  AudioALSADeviceParser/D (4803/4803):
    # 2  2022-10-13:09:29:26:829368:CHK Check RFC
    # 3  2022-10-13 08:32:23 /media/apps/etc/certs does not exist
    # 4  221013-09:29:37.053375 WEBCONFIG: generated uuid is f98e81bc-fb66-4517-816e-674c6dfae3f7
    # 4a 221013-09:29:37.053 WEBCONFIG: generated uuid is f98e81bc-fb66-4517-816e-674c6dfae3f7
    # 5  Oct 13 08:29:26.280190 : udhcpc : deconfig,wlan0:0,,,,DNS=,
    # 6  13.10.2022_08:32.20: /lib/rdk/swupdate_utility.sh: cdl_flashed_file_name file not found !!!
    # 7  [101322-09:32:26:428191296] [pid=15664] DOWNLOAD_APP_MODULE = notowoff2
    # 8  Thu Oct 13 08:30:10 UTC 2022:Arguments - 1st:check-entry, 2nd:vm_cpu_temp-check.sh, 3rd:
    # 9  10-13-22-08-37AM-core_log.txt
    # 10 10.08.2023_14:26:17: /lib/rdk/swupdate_utility.sh: Looks like previous upgrade failed but flashed image status is showing success
    # 11 2024-06-26T07:57:42.085Z sslendpoint[11436]:  stbrtl.r53.xcal.sky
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
    # 10 nn.nn.nnnn_nn:nn:nn: /lib/rdk/swupdate_utility.sh: Looks like previous upgrade failed but flashed image status is showing success
    # 11 nnnn-nn-nnAnn:nn:nn.nnnA sslendpoint[11436]:  stbrtl.r53.xcal.sky
    #        |   |  |  |  |  |      |
    #        4   8  11 14 17 20     27

    # Replacing alpha chars with 'A', digits with 'n' and keeping all other chars, gives a signature:
    line_signatures = [
        "nnnn AAA nn nn:nn:",
        "nnnn-nn-nn:nn:nn:n",
        "nnnn-nn-nn nn:nn:n",
        "nnnnnn-nn:nn:nn.nn",
        "AAA nn nn:nn:nn.nn",
        "nn.nn.nnnn_nn:nn.n",
        "[nnnnnn-nn:nn:nn:n",
        "AAA AAA nn nn:nn:n",
        "nn-nn-nn-nn-nnAA-A",
        "nn.nn.nnnn_nn:nn:n",
        "nnnn-nn-nnAnn:nn:n"
    ]

    # Reference for format codes:
    # https://docs.python.org/3/library/datetime.html#datetime.datetime.strptime
    # [length, format-string]
    line_formats = [
        [0, "padding to map type to index"],
        [27, "%Y %b %d %H:%M:%S.%f"],
        [26, "%Y-%m-%d:%H:%M:%S:%f"],
        [19, "%Y-%m-%d %H:%M:%S"],
        [19, "%y%m%d-%H:%M:%S.%f"],  # Was 22 for 6 digit %f
        [22, "%b %d %H:%M:%S.%f"],
        [19, "%d.%m.%Y_%H:%M.%S"],
        [23, "[%m%d%y-%H:%M:%S:%f"],
        [28, "%a %b %d %H:%M:%S UTC %Y"],
        [16, "%m-%d-%y-%I-%M%p"],
        [19, "%d.%m.%Y_%H:%M:%S"],
        [23, "%Y-%m-%dT%H:%M:%S.%f"]
    ]

    def __init__(self, raw, parent_log, full_parse=True):
        """
        init
        """
        self.canonical_time_type = -1  # -1 == Not evaluated, 0 = NOT canonical
        super(LogEntryLlama, self).__init__(raw, parent_log, full_parse, entry_source=EntrySource.llama)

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

        """
        2023 Aug 10 14:23:56.118419 asproxy[8103]: adding ws executor for '/as/test/apps/<uuid>/updates'
        2023 Aug 10 14:23:56.221959 WPEFramework[10407]: [11747] ERROR [helpers.cpp:441] getCommandOutput: Calling external command: 'cat /etc/device.properties | grep WIFI_SUPPORT | cut -d= -f2'
        2025-02-27T09:24:29.433Z com.sky.as.analytics[19360]:  M AnalyticsController.cpp:ThreadMain:851 T:30acd54d Received event ANALYTICS_CONTROLLER_EVENT_TYPE_POST_ANALYTICS, m_deviceInformationPopulated: 1
        |    :    |    :    |    :    |    :    |    :    |    :    |         |         |         |
        0         10        20        30        40        50
        
        2023 Aug 10 14:23:56.221959 WPEFramework[10407]: [11747] ERROR [helpers.cpp:441] getCommandOutput: Calling external command: 'cat /etc/device.properties | grep WIFI_SUPPORT | cut -d= -f2'

        2023 Aug 08 09:23:51.566532 "tr69hostif"[8218]: 230808-09:23:51.565737 [mod=TR69HOSTIF, lvl=ERROR] [tid=8564] refreshInterfaceName: error getting interface name for Device.IP.Interface.8

        2025-02-27T09:24:29.433Z com.sky.as.analytics[19360]:  M AnalyticsController.cpp:ThreadMain:851 T:30acd54d Received event ANALYTICS_CONTROLLER_EVENT_TYPE_POST_ANALYTICS, m_deviceInformationPopulated: 1
        2025-04-04T13:46:38.746Z com.sky.mw.localstore[6882]:  E WebServer.cpp:HandleHttpRequest:185 T:ea5b899b WebServer::HandleHttpRequest failed to execute Localstore action GetRow
        2025-04-04T13:46:38.746Z com.sky.as.analytics[380]:  E StoreActions.cpp:run:437 T:e7db01dd GetEntriesAction: request failed with code {400}

        TODO: pid
        TODO: error
        TODO: source file + line
        """

        if self.is_canonical:

            mod = 'unknown'
            level = '?'

            if is_at(self.raw, ' ', 27):

                level = extract_between(self.raw, ', lvl=', ']', 28)
                if level is None:
                    level = extract_between(self.raw, "] ", " [", 28)  # The delimiter spaces ARE important
                    if level is None:
                        level = '?'

                # WPEFramework[
                open_bracket = self.raw.find('[', 28)
                if open_bracket != -1:
                    mod = self.raw[28:open_bracket]

                    # Review: Consolidate kernel entries
                    if mod.startswith("kernel"):
                        mod = "kernel"

            # FIXME: len isn't a good check - the module name can be longer than 24 chars AND the PID could be 1-5 digits.
            elif is_at(self.raw, ' ', 24) and len(self.raw) > 55:
                level = self.raw[55]

                # com.sky.as.analytics[
                open_bracket = self.raw.find('[', 25)
                if open_bracket != -1:
                    mod = self.raw[25:open_bracket]

            self.entry_type = EntryType.from_string(level)

            self.items["module"] = mod

            # Everything else after tag_end is "free"-text
            # first_non_whitespace = skip_whitespace(self.raw, tag_end + 1)
            # self.items["free"] = self.raw[first_non_whitespace:]

    @staticmethod
    def get_canonical_sub_type(line) -> int:
        """
        A simple check to ensure the line looks well-formed, i.e. long enough to have a time field.
        Sub_type is numbered NOT indexed, see:
            line_signatures
            line_formats - padded (entry 0 not used)
        @param line: The line to check
        @return: 0 = not canonical, 1+ = sub-type
        """
        if len(line) < 18:
            return 0

        sub_type = 0

        # XXX: Optimisation - sub-type *could* be wrong if we hit a 'T' in a non-canonical line, but this is unlikely.
        if line[10] == 'T':
            # This is a T format, so we can skip the signature check
            sub_type = 11
            # print("T format: " + line)
            return sub_type

        # REVIEW: This is a bit brute-force, we could be faster using a binary chop.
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

    def is_canonical(self):
        """
        This is NOT static as it is in some classes - it's an expensive calculation of sub-type that needs to be stored.
        """
        if self.canonical_time_type == -1:
            self.canonical_time_type = LogEntryLlama.get_canonical_sub_type(self.raw)
        return self.canonical_time_type != 0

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

        if sub_type > 0:
            type_data = LogEntryLlama.line_formats[sub_type]
            length = type_data[0]
            format_str = type_data[1]
            time_str = line[:length]

            try:
                result = datetime.datetime.strptime(time_str, format_str)

                # ISSUE: Type 5 doesn't include YEAR, so we'll patch it with the current year
                #  if the log "date" patched with this year > today, assume last year!
                #  Naturally this will be a problem at some time (> year old).
                # Option: Stash the year from one of the other sub-types and use that
                # - this will add to overhead for every line and *could* still have corner cases.
                if sub_type == 5 and result.year == 1900:
                    today = datetime.datetime.today()
                    year = today.year
                    result = result.replace(year=year)
                    print('Type 5: ' + line)
                    # If the result of applying this year to the date > today, assume it was last year.
                    if result > today:
                        result = result.replace(year=year - 1)
            except BaseException as err:
                print("get_date_microsecond_time " + str(err))
                print("  [" + str(sub_type) + "]" + line)
                print("  " + time_str)
                # traceback.print_tb(err.__traceback__)
        else:
            print(f"get_date_microsecond_time failed canonical sanity check {line}")
            pass

        return result
