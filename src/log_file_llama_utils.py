"""
Various functions that are useful for working with Llama.
Largely at a higher level of log analysis, hence we'll keep them out of the Llama class.
"""
import datetime
import json

import json_utils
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
        "key": "crash",
        "file": "core_log.txt",
        "pattern": r'process crashed ='
    },
    {
        "name": "CherryLogUpload",
        "target": "cherry",
        "key": "logupload",
        "file": "slXConfMgrService.log",
        "pattern": r"HTTP code return after logupload : 200"
    },
    {
        "name": "Cherry signal 9 zygote64",
        "target": "cherry",
        "key": "signal9",
        "file": "zygote64.log",
        "pattern": r"signal 9 \(Killed\)"
    },
    {
        "name": "Cherry signal 6",
        "target": "cherry",
        "key": "signal6",
        "file": "ServiceManagement.log",
        "pattern": r"Fatal signal 6 \(SIGABRT\)"
    },
    {
        "name": "Cherry signal 9 AndroidRuntime",
        "target": "cherry",
        "key": "signal9",
        "file": "AndroidRuntime.log",
        "pattern": r"Process (\d+) exited due to signal 9 \(Killed\)"
    },
    {
        "name": "Cherry crash_dump64",
        "target": "cherry",
        "key": "crash_dump64",
        "file": "crash_dump64.log",
        "pattern": r"crash_dump64"
    },
    {
        "name": "Telemetry",
        "target": "cherry",
        "key": "telemetry",
        "file": "slXConfMgrService.log",
        "pattern": r"TELEMETRY_UPLOAD_SUCCESS"
    },
    {
        "name": "Java NullPointer",
        "target": "cherry",
        "key": "nullpointer",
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


def telemetry_frequency_report(telemetry_tup, max_interval=None):
    """
    Generate a report on the frequency of telemetry uploads.
    """
    result = {}
    good = True
    count = len(telemetry_tup)

    if count == 0:
        return {"error": "No telemetry uploads detected."}
    if count == 1:
        return {"error": "Only one telemetry upload detected."}

    first_time = telemetry_tup[0][1].datetime
    last_time = telemetry_tup[-1][1].datetime
    interval: datetime.timedelta = last_time - first_time
    ave_interval: datetime.timedelta = interval / count
    total_seconds = interval.total_seconds()

    result["count"] = count
    result["ave_interval_sec"] = round((total_seconds / count), 3)
    result["ave_interval_min"] = round(((total_seconds / 60) / count), 3)

    if max_interval:
        if ave_interval > max_interval:
            good = False

    result["below_threshold"] = good

    return result


def file_list_for_observations(observations, target) -> list[str]:
    """
    Generate a list of files that are relevant to the target (llama/cherry) - just file names (not paths).
    @param observations:
    @param target: "llama" or "cherry"
    @return:
    """
    files = set()
    for obs in observations:
        if obs["target"] == target:
            file = obs.get("file")
            if file:
                files.add(file)
    return list(files)


class ObservationCapture:
    """
    A class to capture observations (matching log lines) from logs.
    """

    def __init__(self, *, name, target, key, observed=None):
        self.name = name
        self.target = target
        self.key = key
        self.observed = observed

    def __str__(self):
        return f"Observation: {self.name} - {self.target} - {self.key}"

    def to_json(self):
        result = {}
        result["name"] = self.name
        result["device"] = self.target
        result["count"] = len(self.observed) if self.observed else 0

        if self.observed:
            result_observations = []
            for obs in self.observed:
                result_observations.append(obs[1].raw)

            result["observed"] = result_observations

        return result


def summerise_observations(obs_capture):
    """
    Convert an array of ObservationCapture objects into a dictionary of JSON objects.
    @param obs_capture:
    @return:
    """
    result = {}

    for capture in obs_capture:
        key = capture.key
        if key:
            result[key] = capture.to_json()

    return result


def capture_observations(observations, log: LogFile, target_type="*"):
    """
    Return an array of ObservationCapture objects

    {
        "name": "Crash",
        "target": "llama",
        "key": "crash",
        "file": "core_log.txt",
        "pattern": r'process crashed ='
    },
    """
    result = []

    targets = set()
    if target_type == "*":
        targets = {"llama", "cherry"}
    else:
        targets.add(target_type)

    if log:
        for obs in observations:
            obs_target = obs.get("target")
            if obs_target not in targets:
                continue

            # We have a target match
            key = obs.get("key")
            if key:
                pattern = obs.get("pattern")
                if pattern:
                    tups_array = log.extract_lines_matching_regex(pattern)
                    capture = ObservationCapture(name=obs["name"], target=obs["target"], key=obs["key"],
                                                 observed=tups_array)
                    result.append(capture)

    return result


"""
['{"searchResult":[{"Time":"2025-02-25 23:36:50"},{"mac":"d4:52:ee:ef:a9:f5"},{"PartnerId":"sky-uk"},{"pmi":"SKVC11LER"},{"Version":"SKVC11LER_000.047.0U"},{"Experience":"VC"},{"Profile":"RDKV"},{"pairedMac":"B0:45:30:FF:FA:4E"},{"ProductClass":"Camera"},{"chunkSequence":"1"},{"SYS_INFO_Mem_TopApps_split":"Top memory consuming apps : system_server:4.7,zygote64:3.8,/vendor/bin/hw/android.hardware.camera.provider@2.4-service_64:3.8,com.android.systemui:3.7,zygote:3.3,uk.sky.cherry.launcher:2.9,uk.sky.cherry:2.8,com.android.settings:2.5,com.iwedia.skyaskeyboard:2.5,android.process.media:2.3 "},{"NTWK_INFO_connectedEthernet":"2"},{"NWK_INFO_WIFI_Connected":"2"},{"SYST_ERR_RegexCompile":"2"},{"SYS_INFO_HostSNSuccess":"1"},{"NTWK_INFO_connectedEthernet":"2"},{"NWK_INFO_WIFI_Connected":"2"},{"CHERRY_INFO_TelProfileSyncTime":"22:21:43 PM"},{"SYS_INFO_CPU_CpuPolicy6MaxFrq_split":"2515 MHz"},{"SYS_I   \n', 'NFO_CPU_CpuPolicy0MaxFrq_split":"1708 MHz"},{"SYS_INFO_CPU_CpuPolicy6CurrentFrq_split":"2515 MHz"},{"SYS_INFO_CPU_CpuPolicy0CurrentFrq_split":"1708 MHz"},{"SYS_INFO_GPU_GovernorPolicy_split":"msm-adreno-tz"},{"SYS_INFO_GPU_MaxClock_split":"780 MHz"},{"SYS_INFO_GPU_CurrentClock_split":"430 MHz"},{"SYS_INFO_GPU_NormalizedLoad_split":"0.00 %"},{"DEV_INFO_HWVersion_split":"CAD EP2 DEV"},{"SYS_INFO_STORAGE_Used_split":"5.6G"},{"SYS_INFO_STORAGE_Available_split":"69%"},{"SYS_INFO_STORAGE_Total_split":"19G"},{"PWR_INFO_USB_MaxPower_split":"1.131W"},{"PWR_INFO_USB_Power_split":"0.791W"},{"SYS_INFO_GPU_Load_split":"0 %"},{"THERMAL_ZONE_TMP_split":"35 C"},{"TMP_INFO_CAMERA_TempMax_split":"37 C"},{"TMP_INFO_CAMERA_TempCurrent_split":"37 C"},{"TMP_INFO_CAMERA_TempCurrent_split":"0 C"},{"TMP_INFO_FAN_RpmMax_split":"0"},{"TMP_INFO_FAN_RpmMax_split":"0"},{"TMP_INFO_FAN_RpmCurrent_split":"0"},{"SYS_INFO   \n', '_Mem_Free_split":"71.32%"},{"SYS_INFO_MEM_Used_split":"1086 M"},{"SYS_INFO_totalUptime":"4553"},{"SYS_INFO_CPU_Load_split":"2.09 %"},{"SYS_INFO_MEM_Total_split":"3786 M"}]}  \n']
"""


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
                fragment = fragment.rstrip()
                c = fragment[-1:]
                # print(c)
                c_int = ord(c)

                # FIXME: This has changed since importing the file - we need to investigate (UTF-8/16/32?)
                # We are getting an 'odd' char at the end of the affected lines. Some possible explanation here:
                # https://stackoverflow.com/questions/3526965/unicode-issue-with-an-html-title-question-mark-65533
                if c_int == 65533 or c_int == 192 or c_int > 127:
                    print(f"Found invalid character {c_int}")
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


def find_ave_and_max_telemetry_field(json_objects, field, trim=" %CMHzW"):
    """
    SYS_INFO_CPU_Load_split
    TMP_INFO_FAN_RpmMax_split
    TMP_INFO_CAMERA_TempCurrent_split
    TMP_INFO_CAMERA_TempMax_split
    SYS_INFO_GPU_Load_split
    PWR_INFO_USB_Power_split
    PWR_INFO_USB_MaxPower_split
    SYS_INFO_GPU_MaxClock_split


    @param json_objects:
    @return:
    """
    max_val = 0
    sum = 0
    samples = 0
    for obj in json_objects:
        node = json_utils.get_json_node(obj, f"searchResult[{field}]")
        if node:
            node = node.rstrip(trim)
            try:
                val = float(node)
                if val > max_val:
                    max_val = val
                sum += val
                samples += 1
            except ValueError as e:
                print(e)
    ave = sum / samples if samples > 0 else 0
    return ave, max_val
