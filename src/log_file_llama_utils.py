"""
Various functions that are useful for working with Llama.
Largely at a higher level of log analysis, hence we'll keep them out of the Llama class.
"""
import datetime
import json

import string_utils
from log_file import LogFile

"""
Severity
    1 - Critical
    2 - Error
    3 - Warning
    4 - Info
    5 - Debug
    6 - Trace
    
"""

observations = [
    {
        "name": "Crash",
        "target": "llama",
        "key": "+crash",
        "file": "core_log.txt",
        "pattern": r'process crashed ='
    },
    {
        "name": "CherryLogUpload",
        "target": "cherry",
        "key": "+logupload",
        "file": "slXConfMgrService.log",
        "pattern": r"HTTP code return after logupload : 200"
    },
    {
        "name": "Cherry signal 9 zygote64",
        "target": "cherry",
        "key": "+signal9",
        "file": "zygote64.log",
        "pattern": r"signal 9 \(Killed\)"
    },
    {
        "name": "Cherry signal 6",
        "target": "cherry",
        "key": "+signal6",
        "file": "ServiceManagement.log",
        "pattern": r"Fatal signal 6 \(SIGABRT\)"
    },
    {
        "name": "Cherry signal 9 AndroidRuntime",
        "target": "cherry",
        "key": "+signal9",
        "file": "AndroidRuntime.log",
        "pattern": r"Process (\d+) exited due to signal 9 \(Killed\)"
    },
    {
        "name": "Cherry crash_dump64",
        "target": "cherry",
        "key": "+crash_dump64",
        "file": "crash_dump64.log",
        "pattern": r"crash_dump64"
    },
    {
        "name": "Telemetry",
        "target": "cherry",
        "key": "+telemetry",
        "file": "slXConfMgrService.log",
        "pattern": r"TELEMETRY_UPLOAD_SUCCESS"
    },
    {
        "name": "Java NullPointer",
        "target": "cherry",
        "key": "+nullpointer",
        "file": "system_server.log",
        "pattern": r"java.lang.NullPointerException"
    }

]

"""
    process crashed =
    logupload

    This can occur in a number of places
        CHERRY_ERR_IllStateExptn
        Exception:
"""


def detect_444(log: LogFile):
    repeats = log.detect_repeat(r"\((4 key)\), status = <DOWN>", count=3,
                                max_interval=datetime.timedelta(seconds=2))

    return repeats


def detect_telemetry(log: LogFile):
    # Telemetry upload occurs at 15 minutes intervals - we'll give it 20mins to be safe
    # cherry/logs/slXConfMgrService.log

    repeats = log.detect_repeat(r"TELEMETRY_UPLOAD_SUCCESS")

    return repeats


def telemetry_frequency_report(log: LogFile, telemetry_tup, max_interval=None):
    """
    Generate a report on the frequency of telemetry uploads.
    """
    result = {}
    good = True
    count = len(telemetry_tup)

    if count == 0:
        return "No telemetry uploads detected."

    first_time = telemetry_tup[0][1].datetime
    last_time = telemetry_tup[-1][1].datetime
    interval: datetime.timedelta = last_time - first_time

    result["count"] = count
    result["ave_interval_sec"] = str(interval.total_seconds())
    result["ave_interval_min"] = str(interval.total_seconds() / 60)

    if max_interval:
        if interval > max_interval:
            good = False

    result["below_threshold"] = good

    return result


def file_list_for_observations(observations, target):
    files = set()
    for obs in observations:
        if obs["target"] == target:
            file = obs.get("file")
            if file:
                files.add(file)
    return list(files)


def summerise_observations(observations, log: LogFile):
    result = {}
    for obs in observations:
        key = obs.get("key")
        if key:
            pattern = obs.get("pattern")
            if pattern:
                result[key] = log.extract_lines_matching_regex(pattern)

    return result


def lines_to_json(lines):
    json_obj = None
    try:
        text = "".join(lines)
        json_obj = json.loads(text)
    except json.JSONDecodeError as err:
        print(err)
        pass
    return json_obj


def extract_telemetry_json_from_log(log: LogFile):
    """
    Cherry data/logs/slXConfMgrService.log
    @param log:
    @return:
    """

    # List to store extracted JSON objects
    json_objects = []

    chunk = []

    # Iterate over each line
    for item in log.items:
        line = item.raw
        idx = line.find("TELELOGIGNORE")

        if idx != -1:
            fragment = string_utils.extract_after_text(line, "uploaded : ")

            # print(str(ord(c)))
            # print(fragment[-1:])

            if fragment:
                c = fragment[-1:]
                # print(c)
                c_int = ord(c)

                # We are getting an 'odd' char at the end of the affected lines. Some possible explanation here:
                # https://stackoverflow.com/questions/3526965/unicode-issue-with-an-html-title-question-mark-65533
                if c_int == 65533:
                    # print("Found invalid character")
                    fragment = fragment[:-1]

                print(fragment)
                chunk.append(fragment)
        else:
            # End of chunk - flush
            if chunk:
                json_obj = lines_to_json(chunk)
                if json_obj:
                    json_objects.append(json_obj)
                chunk = []
    if chunk:
        # Log has ended right on the chunk end - we have lines to flush
        json_obj = lines_to_json(chunk)
        if json_obj:
            json_objects.append(json_obj)
    return json_objects
