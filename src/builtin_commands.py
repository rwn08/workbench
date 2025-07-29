"""
"commands" which are not 'atomic' ssh/adb etc commands, but rather functions to produce higher-level functionality.
"""
import json
import os
import datetime

from llama_device import LlamaDevice
from log_file_cherry import LogFileCherry
from log_file_llama_utils import extract_telemetry_json_from_log, detect_telemetry, telemetry_frequency_report
from process_utils import Result
from file_utils import get_temp_folder
from log_file_llama import LogFileLlama
from json_utils import to_safe_json_string


def import_cherry_log(llama: LlamaDevice, file: str) -> (Result, LogFileCherry):
    """
    Imports the cherry log from the LlamaDevice to the specified local target directory.

    :param llama: An instance of LlamaDevice.
    :param file: The local directory where the cherry log will be imported.
    :return: Result object indicating success or failure.
    """
    try:
        temp_folder = get_temp_folder()
        local_file_path = os.path.join(temp_folder, file)
        result = llama.cherry_logs_copy(local_target=temp_folder, file=file)

        log = None

        if result.error_num == 0:
            log = LogFileCherry(local_file_path)

        return result, log
    except Exception as e:
        return Result(error_num=-1, error_text=str(e)), None


def import_llama_log(llama: LlamaDevice, file: str) -> (Result, LogFileLlama):
    """
    Imports the llama log from the LlamaDevice to the specified local target directory.

    :param llama: An instance of LlamaDevice.
    :param file: The local directory where the cherry log will be imported.
    :return: Result object indicating success or failure.
    """
    # XXX: This function is similar to import_cherry_log but for llama logs. UNTESTED!!!!!!!!!
    try:
        temp_folder = get_temp_folder()
        local_file_path = os.path.join(temp_folder, file)
        remote_file_path = os.path.join("/opt/logs", file)
        result = llama.logs_copy(remote_source=remote_file_path, local_target=temp_folder)

        log = None

        if result.error_num == 0:
            log = LogFileLlama(local_file_path)

        return result, log
    except Exception as e:
        return Result(error_num=-1, error_text=str(e)), None


def capture_telemetry(llama: LlamaDevice, idx: int = None) -> Result:
    file = "slXConfMgrService.log"

    result, log = import_cherry_log(llama, file)
    if result.is_success():
        json_list = extract_telemetry_json_from_log(log)
        if json_list:
            json_dict = json_list
            if idx is not None and idx < len(json_dict):
                json_dict = json_dict[idx]
            # Create empty result object to return - the existing result will have scp status
            result = Result()
            result.set_text(json.dumps(json_dict))

    return result


def capture_first_telemetry(llama: LlamaDevice) -> Result:
    """
    Captures the first telemetry data from the LlamaDevice.

    :param llama: An instance of LlamaDevice.
    :return: Result object containing the telemetry data or an error.
    """
    return capture_telemetry(llama, idx=0)


def capture_last_telemetry(llama: LlamaDevice) -> Result:
    """
    Captures the last telemetry data from the LlamaDevice.

    :param llama: An instance of LlamaDevice.
    :return: Result object containing the telemetry data or an error.
    """
    return capture_telemetry(llama, idx=-1)


def telemetry_frequency(llama: LlamaDevice, *args) -> Result:
    """
    Captures the telemetry frequency from the LlamaDevice.

    :param llama: An instance of LlamaDevice.
    :return: Result object containing the telemetry frequency or an error.
    """
    print(f"telemetry_frequency called with args: {args}")

    file = "slXConfMgrService.log"

    result, log = import_cherry_log(llama, file)
    if result.is_success():
        json_dict = {}
        telemetry_tups = detect_telemetry(log)
        telemetry_json = telemetry_frequency_report(telemetry_tups, datetime.timedelta(minutes=20))
        json_dict["telemetry_frequency"] = telemetry_json

        # Create empty result object to return - the existing result will have scp status
        result = Result()
        result.set_text(json.dumps(json_dict))

    return result


def pull_log_and_search(llama: LlamaDevice, file: str, search: str, is_cherry=False) -> Result:
    """
    Pulls a log file from the Llama/Cherry and searches for a specific string.

    :param llama: An instance of LlamaDevice.
    :param file: The name of the log file to pull.
    :param search: The string to search for in the log file.
    :return: Result object containing the search results or an error.
    """

    result: Result or None = None
    log: LogFileCherry or LogFileLlama or None = None

    print(f"=====> pull_log_and_search called with file: {file}, search: {search}, is_cherry: {is_cherry}")
    if is_cherry:
        result, log = import_cherry_log(llama, file)
    else:
        result, log = import_llama_log(llama, file)

    print(f"------> Result after import: {result}, Log: {log}")

    if result.is_success():
        print(f"Log file {file} imported successfully.")
        if log:
            found_tups = log.extract_lines_matching_regex(search)
            json_dict = {}
            json_dict["matches"] = []
            for r, found in found_tups:
                from json_utils import find_unsafe_json_chars
                find_unsafe_json_chars(found.raw)
                line = to_safe_json_string(found.raw)
                json_dict["matches"].append(line)
            print(f"Found {len(found_tups)} lines matching '{search}' in {file}.")
            json_text = json.dumps(json_dict, indent=2)
            print(f"Search results:\n{json_text}")
            result.set_text(json.dumps(json_dict, indent=2))
        else:
            result.set_error("Log file not found or could not be imported.")

    return result


def pull_cherry_log_and_search(llama: LlamaDevice, file: str, search: str) -> Result:
    """
    Pulls a cherry log file from the LlamaDevice and searches for a specific string.

    :param llama: An instance of LlamaDevice.
    :param file: The name of the cherry log file to pull.
    :param search: The string to search for in the cherry log file.
    :return: Result object containing the search results or an error.
    """
    return pull_log_and_search(llama, file, search, is_cherry=True)
