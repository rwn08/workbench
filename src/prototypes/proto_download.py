"""
A minimal script to exercise the llama_device logs_copy and cherry download methods.
"""
import os.path

from llama_device import LlamaDevice
from src import Result

# Define the IP address and path for the test
# IP = "10.54.229.73"  # SIC RH
IP = "192.168.1.154"  # Home X3
test_path = os.path.expanduser("~/tmp/proto_scp_download/")  # Change this to your desired path


def copy_all_logs(llama: LlamaDevice, local_target: str):
    """
    Copies all logs from the LlamaDevice to the specified local target directory.

    :param llama: An instance of LlamaDevice.
    :param local_target: The local directory where logs will be copied.
    :return: Result object indicating success or failure.
    """
    try:
        result = llama.logs_copy(local_target=local_target)
        return result
    except Exception as e:
        return Result(error_num=-1, error_text=str(e))


def copy_sky_messages(llama: LlamaDevice, local_target: str):
    """
    Copies sky messages from the LlamaDevice to the specified local target directory.

    :param llama: An instance of LlamaDevice.
    :param local_target: The local directory where sky messages will be copied.
    :return: Result object indicating success or failure.
    """
    try:
        remote_path_to_sky_messages = "/opt/logs/sky-messages.log"

        result = llama.logs_copy(remote_source=remote_path_to_sky_messages, local_target=local_target)
        return result
    except Exception as e:
        return Result(error_num=-1, error_text=str(e))


def cherry_copy_all_logs(llama: LlamaDevice, local_target: str):
    """
    Copies all cherry logs from the LlamaDevice to the specified local target directory.

    :param llama: An instance of LlamaDevice.
    :param local_target: The local directory where cherry logs will be copied.
    :return: Result object indicating success or failure.
    """
    try:
        result = llama.cherry_logs_copy(local_target=local_target)
        return result
    except Exception as e:
        return Result(error_num=-1, error_text=str(e))


def cherry_copy_slx_logs(llama: LlamaDevice, local_target: str):
    """
    Copies SX logs from the LlamaDevice to the specified local target directory.

    :param llama: An instance of LlamaDevice.
    :param local_target: The local directory where SX logs will be copied.
    :return: Result object indicating success or failure.
    """
    try:
        file = "slXConfMgrService.log"

        result = llama.cherry_logs_copy(file=file, local_target=local_target)
        return result
    except Exception as e:
        return Result(error_num=-1, error_text=str(e))


def main():
    """
    Main function to execute the log copying.
    """
    llama = LlamaDevice(IP)  # Assuming LlamaDevice is properly initialized

    # Copy logs from the device to the target directory
    # result = copy_sky_messages(llama, local_target=test_path)
    # result = cherry_copy_all_logs(llama, local_target=test_path)
    result = cherry_copy_slx_logs(llama, local_target=test_path)

    if result.is_success():
        print("Logs copied successfully.")
    else:
        print(f"Failed to copy logs: {result}")


def main2():
    llama = LlamaDevice(IP)  # Assuming LlamaDevice is properly initialized
    from src.builtin_commands import import_cherry_log, capture_telemetry
    json_dict = capture_telemetry(llama)
    print(f"Telemetry JSON: {json_dict}")


if __name__ == "__main__":
    main2()
