"""
Test script
"""
import sys
sys.path.insert(0, '..')
sys.path.insert(0, '../..')

from time import sleep
from async_script import AsyncScript
from script_step import *
from flash_worker import WorkerTextIODelegate
from scripts.script_utils import script_init_llama


def handle_line(text):
    print(text)


if __name__ == '__main__':
    print("Test script")

    # The (Glass) ip used here is ONLY used if no arg1 is added on the command line and no LLAMA_IP="xx.xx.xx.xx" variable defined in the shell
    llama = script_init_llama(ip="192.168.1.18")
    print("Using IP: " + llama.ip)

    io_delegate = WorkerTextIODelegate()    # To output to console

    script_mon = AsyncScript(llama=llama, io_delegate=io_delegate)
    script_mon.add_step(ScriptSshCommand("tail -f /opt/logs/sky-messages.log", line_handler=handle_line))

    script = AsyncScript(llama=llama, io_delegate=io_delegate)

    # Add some steps - this is where the test is defined
    # script.add_step(ScriptKey("HOME", wait_ms=2500))                    # Press HOME key, then wait 2.5 sec
    script.add_step(ScriptCommandAlias("ASBootstate", label="state", wait_ms=20000))        # Run the command ASBootstate and label this step 'state', so we can check the results in the following step
    script.add_step(ScriptCheckJsonResult(find_step_label="state", json_path=["bootstate"], value="NORMAL"))
    script.add_step(ScriptCheckJsonResult(find_step_label="state", json_path=["bootstate"], value="ERROR", test="not"))
    script.add_step(ScriptCheckJsonResult(find_step_label="state", json_path=["nostate"], test="!?"))

    """
    The usual response JSON for ASBootstate is:    
    {
        "bootstate": "NORMAL"
    }
    """

    # This runs the script - it runs in its own thread
    script_mon.start()
    script.start()

    # Monitor the test and output to console every 10sec to show it's still alive
    while script.is_running():
        print("Waiting...")
        sleep(2)
