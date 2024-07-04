"""
Test script - this script currently contains junk/experiments

    # Todo: Time script
    # TODO: Confirm file value

"""
# https://stackoverflow.com/questions/714063/importing-modules-from-parent-folder/50194143#50194143
import sys

from script_command_alias import ScriptCommandAlias
from script_key import ScriptKey
from script_launch_app import ScriptLaunchApp

sys.path.insert(0, '..')
sys.path.insert(0, '../..')

from time import sleep
from async_script import AsyncScript
from flash_worker import WorkerTextIODelegate
from scripts.script_utils import script_init_llama

if __name__ == '__main__':
    print("Test script")

    llama = script_init_llama(ip="10.54.229.73")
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
    
        self.thread_cherry = AsyncFlashCherry(self.llama, path, image_name, io_delegate=self)
        self.thread_cherry.start()

    """

    io_delegate = WorkerTextIODelegate()
    script = AsyncScript(llama=llama, io_delegate=io_delegate)

    # script_worker.add_step(ScriptCommandAlias("LlamaRestart"))
    script.add_step(ScriptCommandAlias("ASBootstate", delay_ms=200))
    # script.add_step(ScriptSshCommand(call, delay_ms=4000))
    script.add_step(ScriptLaunchApp("pointer.cherry.team.nex.luminous", delay_ms=4000))
    script.add_step(ScriptKey("ENTER", delay_ms=5000))
    script.add_step(ScriptKey("ENTER", delay_ms=5000))
    script.add_step(ScriptKey("ENTER", delay_ms=5000))
    script.add_step(ScriptKey("BACK", delay_ms=1500))
    script.add_step(ScriptKey("BACK", delay_ms=1000))
    script.add_step(ScriptKey("BACK", delay_ms=1000))
    script.start()

    while script.is_running():
        print("Waiting...")
        sleep(10)
