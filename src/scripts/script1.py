"""
Test script
"""
from time import sleep

from async_reboot import AsyncReboot
from src import LlamaDevice
import sys


def hello():
    """
    """
    ...


class WorkerIODelegate:
    def __init__(self):
        self.progress_bar = {}

    def clear_output_window(self):
        ...

    def async_line_update(self, text, *args):
        print(text)


if __name__ == '__main__':
    print("Test script")
    print('Set environment variable LLAMA_IP="192.168.1.x"')

    ip = "10.54.230.197"
    if len(sys.argv) > 1:
        ip = sys.argv[1]
        print("IP=" + ip)

    llama = LlamaDevice(ip, vpn_check=False)

    ip = llama.ip
    print("Using IP: " + ip)

    # llama.logs_copy()

    io_delegate = WorkerIODelegate()
    boot_worker = AsyncReboot(llama, image_dir="", image_name="", io_delegate=io_delegate)
    boot_worker.start()

    while boot_worker.is_running():
        print("Waiting...")
        sleep(10)