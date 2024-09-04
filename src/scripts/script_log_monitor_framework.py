"""
Test script

Monitor a log in one thread whilst running a script in another. Set watchers in the log monitor script to
notify of changes.
"""
import datetime
import sys
from time import sleep

from log_monitor import LogMonitor, StateTrigger
from script_key import ScriptKey
from script_launch_app import ScriptLaunchApp
from script_loop import ScriptLoop
from script_step import ScriptStep
from scripts.script_framework import ScriptFramework
from state_validator import StateValidator

sys.path.insert(0, '..')
sys.path.insert(0, '../..')

from scripts.script_utils import script_init_llama


class TestScript(ScriptFramework):

    def __init__(self, llama):
        super().__init__(llama)
        self.monitor_live = None
        self.monitor_glass = None

    def setup(self):
        super().setup()

        script = self.script

        # The log files you want to monitor
        self.monitor_glass = LogMonitor(llama=self.llama, io_delegate=None)
        self.monitor_live = LogMonitor(llama=self.llama, log_path="/data/logs/uk.sky.cherry.log",
                                       io_delegate=self.io_delegate,
                                       is_cherry=True)
        self.monitor_live.add_state_trigger(
            StateTrigger("luminous moved from state BACKGROUND to state FOREGROUND", state_key="luminous", state_value="ok"))
        self.monitor_live.add_state_trigger(
            StateTrigger("HTML5 video: Player constructed", state_key="ready", state_value="ok"))

        # These are traces we could check for
        # luminous status:VISIBLE
        # epgui status:VISIBLE
        # HTML5 video: Player constructed


        # Add some steps - this is where the test is defined
        step = self.script.add_step(ScriptLaunchApp("pointer.cherry.team.nex.luminous",
                                                    validator=StateValidator(pass_key="luminous", pass_value="ok"),
                                                    timeout=datetime.timedelta(seconds=5.0), label="start"))
        self.monitor_live.add_state_observer(step)

        script.add_step(ScriptKey("SELECT", delay_ms=5000,
                                       validator=StateValidator(pass_key="ready", pass_value="ok"),
                                       timeout=datetime.timedelta(seconds=3.0)))
        script.add_step(ScriptKey("SELECT", wait_ms=15000, name="Key Start"))
        script.add_step(ScriptKey("SELECT", wait_ms=7000, name="Key player 1"))
        script.add_step(ScriptKey("SELECT", wait_ms=4461))
        script.add_step(ScriptKey("BACK", wait_ms=3000, name="Exit to player scene"))
        script.add_step(ScriptKey("BACK", wait_ms=3000, name="Double back - exit"))
        script.add_step(ScriptKey("BACK", wait_ms=1600))
        script.add_step(ScriptLoop(count=5, dest_label="start"))

    def run(self):
        print("Running")
        super().run()
        self.monitor_live.start()
        self.monitor_glass.start()

    def monitor(self):
        # Monitor the test and output to console every 10sec to show it's still alive
        while self.script.is_running():
            script_state = "Script: " + str(self.script)
            mon_script_state = "Mon_glass: " + str(self.monitor_glass)
            mon_live_script_state = "Mon_live: " + str(self.monitor_live)
            print("Waiting... " + script_state + ",  " + mon_script_state + ",  " + mon_live_script_state)
            sleep(2)


if __name__ == '__main__':
    print("Test script")

    # The (Glass) ip used here is ONLY used if no arg1 is added on the command line and no LLAMA_IP="xx.xx.xx.xx" variable defined in the shell
    llama = script_init_llama(ip="192.168.1.18")
    print("Using IP: " + llama.ip)

    script = TestScript(llama)
    script.setup()

    # script.to_json()

    script.run()
    script.monitor()
