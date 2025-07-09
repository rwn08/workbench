"""
"commands" which are not 'atomic' ssh/adb etc commands, but rather functions to produce higher-level functionality.
"""
import json
import os

from llama_device import LlamaDevice
from log_file_cherry import LogFileCherry
from log_file_llama_utils import extract_telemetry_json_from_log
from process_utils import Result
from file_utils import get_temp_folder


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
