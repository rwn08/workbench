"""
Test script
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
    print("Using IP: " + llama.ip)

    io_delegate = WorkerTextIODelegate()
    script = AsyncScript(llama=llama, io_delegate=io_delegate)

    script.add_step(ScriptKey("HOME", delay_ms=2225))

    script.add_step(ScriptCommandAlias("ASBootstate", delay_ms=200))
    script.add_step(ScriptLaunchApp("pointer.cherry.team.nex.luminous", delay_ms=4000))

    script.add_step(ScriptKey("SELECT", delay_ms=17066))
    script.add_step(ScriptKey("SELECT", delay_ms=14797))
    script.add_step(ScriptKey("SELECT", delay_ms=4544))
    script.add_step(ScriptKey("SELECT", delay_ms=4461))
    script.add_step(ScriptKey("BACK", delay_ms=8055))
    script.add_step(ScriptKey("BACK", delay_ms=3725))
    script.add_step(ScriptKey("BACK", delay_ms=1804))
    script.add_step(ScriptKey("BACK", delay_ms=1085))
    script.add_step(ScriptKey("BACK", delay_ms=1085))  # Exit promo at end (if present)

    script.start()

    while script.is_running():
        print("Waiting...")
        sleep(10)
