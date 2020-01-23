from enum import Enum


class EntryType(Enum):
    unknown = 0
    error = 1
    warning = 2
    info = 3


class LogEntry:
    def __init__(self, raw, parent_log):
        self.raw = raw
        self.datetime = None
        self.parent = parent_log
        self.log_type = parent_log.log_type
        self.items = {}

        # TODO: file, line link
        # TODO: Canonical flag (parsed). Parse level: None, time, full, failed
        # TODO: Masked (True=removed)

    def as_mw(self):
        return "-- None --"

    def as_items(self):
        result = ""
        for key, value in self.items.items():
            result += key + ":" + value + " "
        return result

    def evaluate_keys(self, keys_dict):
        for key in self.items.keys():
            if key in keys_dict:
                keys_dict[key] += 1
            else:
                keys_dict[key] = 1

    def evaluate_value(self, key, value_dict):
        value = self.items.get(key)
        if value is not None:
            if value in value_dict:
                value_dict[value] += 1
            else:
                value_dict[value] = 1

    # Pretty-print
    def __repr__(self):
        return self.as_mw()


class LogEntryMw(LogEntry):
    def __init__(self, raw, parent_log):
        super().__init__(raw, parent_log)

    def as_mw(self):
        return self.raw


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
