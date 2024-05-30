"""
Test script
"""
from time import sleep

from async_script import AsyncScript
from script_step import ScriptKey, ScriptCommandAlias, ScriptSshCommand
from flash_worker import WorkerTextIODelegate
from src import LlamaDevice
import sys

if __name__ == '__main__':
    print("Test script")
    print('Set environment variable LLAMA_IP="192.168.1.x"')

    ip = "192.168.1.5"
    if len(sys.argv) > 1:
        ip = sys.argv[1]
        print("IP=" + ip)

    llama = LlamaDevice(ip, vpn_check=False)

    ip = llama.ip
    print("Using IP: " + ip)

    # curl -s http://127.0.0.1:9001/as/apps | grep appId
    # | cut -f5- -d:

    # appIds - urls - WORKS!
    # curl -s http://127.0.0.1:9001/as/apps |grep appId | cut -f4 -d\"

    # curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=YouTube

    call = '{"jsonrpc":"2.0","id":116,"method":"launchApp","params":{"name":"uk.sky.iaai.coviewing"}}'
    call = 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=com.sky.watchtogether'
    call = 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=pointer.cherry.team.nex.luminous 2>/dev/null'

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
    script_worker = AsyncScript(llama, image_dir="", image_name="", io_delegate=io_delegate)
    script_worker.add_step(ScriptKey("HOME"))
    script_worker.add_step(ScriptKey("DOWN"))
    script_worker.add_step(ScriptKey("DOWN"))
    script_worker.add_step(ScriptKey("RIGHT"))
    # script_worker.add_step(ScriptCommandAlias("LlamaRestart"))
    script_worker.add_step(ScriptCommandAlias("ASBootstate", delay_ms=200))
    script_worker.add_step(ScriptSshCommand(call, delay_ms=4000))
    script_worker.add_step(ScriptKey("ENTER", delay_ms=5000))
    script_worker.add_step(ScriptKey("ENTER", delay_ms=5000))
    script_worker.add_step(ScriptKey("ENTER", delay_ms=5000))
    script_worker.add_step(ScriptKey("BACK", delay_ms=1500))
    script_worker.add_step(ScriptKey("BACK", delay_ms=1000))
    script_worker.add_step(ScriptKey("BACK", delay_ms=1000))
    script_worker.start()

    while script_worker.is_running():
        print("Waiting...")
        sleep(10)
