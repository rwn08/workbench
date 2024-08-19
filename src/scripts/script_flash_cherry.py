"""
Script to repeatedly flash 2 images image onto Cherry - you need to change image as the Cherry will not update to the
same image twice.

Requirements:
You need the 2 images on your local computer - so that Python can upload them.
You need to change the paths indicated below ***** to match your configuration.

Run from command line:
    python3 script1.py 192.168.1.9
"""
# https://stackoverflow.com/questions/714063/importing-modules-from-parent-folder/50194143#50194143
import sys
from functools import partial

from script_key import ScriptKey
from script_label import ScriptLabel
from script_loop import ScriptLoop
from script_rdk_command import ScriptRdkCommand
from script_worker import ScriptWorker

sys.path.insert(0, '..')
sys.path.insert(0, '../..')

from time import sleep

from async_flash_cherry import AsyncFlashCherry
from async_script import AsyncScript
from flash_worker import WorkerTextIODelegate
from scripts.script_utils import script_init_llama

if __name__ == '__main__':
    print("Script running")

    # llama = script_init_llama(ip="10.54.229.73")
    llama = script_init_llama(ip=None)
    ip = llama.ip
    print("Using IP: " + ip)

    """
    {
        "title": "getFirmwareUpdateState",
        "alias": "getFirmwareUpdateState",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.DeviceBridge.1.getFirmwareUpdateState", "params":{}}',
        "desc": "DeviceBridge - gets the firmware update state",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "jsonrpc": "2.0",
        "id": 1,
        "result": {
            "compulsory": False,
            "success": True,
            "progress": 0,
            "state": "UPDATE_NOT_AVAILABLE"
        }
    }

    """


    io_delegate = WorkerTextIODelegate()
    script = AsyncScript(llama=llama, io_delegate=io_delegate)
    script.add_step(ScriptKey("HOME"))

    # ***** EDIT THESE FOR YOU LOCAL FOLDERS AND IMAGE BIN FILES
    image_dir_path = "/Users/rwn08/Downloads/cherry_images"
    image_filename = "SKVC11LER_000.040.0U-3076.bin"
    image_filename2 = "SKVC11LER_000.041.0U-3119.bin"

    script.add_step(ScriptLabel(label="start"))

    script.add_step(ScriptRdkCommand('{"jsonrpc":"2.0", "id":1, "method":"org.rdk.DeviceBridge.1.getFirmwareUpdateState", "params":{}}'))

    script.add_step(ScriptWorker(name="Updating CH040",
                                 factory=partial(AsyncFlashCherry, llama=llama, image_dir=image_dir_path, image_name=image_filename, io_delegate=io_delegate)))
    script.add_step(ScriptWorker(name="Updating CH041",
                                 factory=partial(AsyncFlashCherry, llama=llama, image_dir=image_dir_path, image_name=image_filename2, io_delegate=io_delegate)))

    # Dummy test for debugging as flashing is VERY slow
    # script.add_step(ScriptWorker(name="CH040", factory=partial(AsyncWorkerTest, image_name="Test1", io_delegate=io_delegate)))

    script.add_step(ScriptLoop(dest_label="start", count=2))  # Loops back to the step labelled 'start', 2 times.

    text = script.to_json_data()
    print(text)

    script.start()

    while script.is_running():
        print("Waiting..." + script.str_step())
        sleep(10)
