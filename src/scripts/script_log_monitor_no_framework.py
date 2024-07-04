"""
Test script

Monitor a log in one thread whilst running a script in another. Set watchers in the log monitor script to
notify of changes.
"""
import sys
from time import sleep

from async_monitor import AsyncMonitor, StateTrigger
from script_command_alias import ScriptCommandAlias

sys.path.insert(0, '..')
sys.path.insert(0, '../..')

from async_script import AsyncScript
from flash_worker import WorkerTextIODelegate
from scripts.script_utils import script_init_llama

if __name__ == '__main__':
    print("Test script")

    # The (Glass) ip used here is ONLY used if no arg1 is added on the command line and no LLAMA_IP="xx.xx.xx.xx" variable defined in the shell
    llama = script_init_llama(ip="192.168.1.18")
    print("Using IP: " + llama.ip)

    io_delegate = WorkerTextIODelegate()  # To output to console

    script_mon = AsyncMonitor(llama=llama, io_delegate=None)
    script_mon_live = AsyncMonitor(llama=llama, log_path="/data/logs/uk.sky.cherry.log", io_delegate=io_delegate,
                                   is_cherry=True)
    # watch = script_mon.add_state_trigger(StateTrigger("sky", is_regex=False, state_key="epg", state_value="ok"))
    watch_live = script_mon_live.add_state_trigger(
        StateTrigger("JsonRPCWebSocketListener", is_regex=False, state_key="rpc", state_value="ok"))

    script = AsyncScript(llama=llama, io_delegate=io_delegate)

    # Add some steps - this is where the test is defined
    step = script.add_step(ScriptCommandAlias("ASBootstate", label="state",
                                              wait_ms=20000))  # Run the command ASBootstate and label this step 'state', so we can check the results in the following step
    script_mon.add_state_observer(step)

    # This runs the script - it runs in its own thread
    script_mon.start()
    script_mon_live.start()
    script.start()

    # Monitor the test and output to console every 10sec to show it's still alive
    while script.is_running():
        script_state = "Script: " + str(script)
        mon_script_state = "Mon_glass: " + str(script_mon)
        mon_live_script_state = "Mon_live: " + str(script_mon_live)
        print("Waiting... " + script_state + ",  " + mon_script_state + ",  " + mon_live_script_state)
        sleep(2)
