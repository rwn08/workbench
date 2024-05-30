"""
Test script
"""
from time import sleep

from async_reboot import AsyncReboot
from flash_worker import WorkerTextIODelegate
from scripts.script_utils import script_init_llama

if __name__ == '__main__':
    print("Llama reboot script")
    print('Run with string argument for llama IP e.g. 192.168.1.x')

    llama = script_init_llama()
    ip = llama.ip
    print("Using IP: " + ip)

    io_delegate = WorkerTextIODelegate()
    boot_worker = AsyncReboot(llama, image_dir="", image_name="", io_delegate=io_delegate)
    boot_worker.start()

    while boot_worker.is_running():
        print("Waiting...")
        sleep(10)
