"""
Test script
"""
from time import sleep

from async_script import AsyncScript
from script_step import *
from flash_worker import WorkerTextIODelegate
from scripts.script_utils import script_init_llama
from src import LlamaDevice
import sys

if __name__ == '__main__':
    print("Test script")
    print('Set environment variable LLAMA_IP="192.168.1.x"')

    llama = script_init_llama(ip="10.54.229.73")
    ip = llama.ip
    print("Using IP: " + ip)

    # curl -s http://127.0.0.1:9001/as/apps | grep appId
    # | cut -f5- -d:

    # appIds - urls - WORKS!
    # curl -s http://127.0.0.1:9001/as/apps |grep appId | cut -f4 -d\"

    # curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=YouTube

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
    """

    io_delegate = WorkerTextIODelegate()
    script = AsyncScript(llama, image_dir="", image_name="", io_delegate=io_delegate)
    script.add_step(ScriptKey("HOME"))
    script.add_step(ScriptKey("DOWN"))
    script.add_step(ScriptKey("DOWN"))
    script.add_step(ScriptKey("RIGHT"))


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
