"""
Test script

Monitor a log in one thread whilst running a script in another. Set watchers in the log monitor script to
notify of changes.
"""
import datetime
import json
import sys
from time import sleep

from log_monitor import LogMonitor, StateTrigger
from glassuisettings import GlassUiSettings
from script_key import ScriptKey
from script_launch_app import ScriptLaunchApp
from script_loop import ScriptLoop
from script_step import ScriptStep
from scripts.script_framework import ScriptFramework
from llama_device import LlamaDevice
from state_validator import StateValidator
from ui.script_view import ScriptView
import tkinter as tk

from ui.tk_utils import TkUtils

sys.path.insert(0, '..')
sys.path.insert(0, '../..')

from scripts.script_utils import script_init_llama


class TestScript(ScriptFramework):

    def __init__(self, llama, json_path=None):
        super().__init__(llama, json_path)

    def setup(self):
        super().setup()

        script = self.script

        self.title = "A simple test script"
        self.description = "A test script using keys and a loop."

        # The log files you want to monitor
        self.monitor_glass = LogMonitor(llama=self.llama, io_delegate=None, name="Glass:sky-messages")
        self.monitor_live = LogMonitor(llama=self.llama, log_path="/data/logs/uk.sky.cherry.log",
                                       io_delegate=self.io_delegate,
                                       is_cherry=True, name="Live:cherry.log")
        self.monitor_live.add_state_trigger(
            StateTrigger("luminous moved from state BACKGROUND to state FOREGROUND", state_key="luminous",
                         state_value="ok"))
        self.monitor_live.add_state_trigger(
            StateTrigger("HTML5 video: Player constructed", state_key="ready", state_value="ok"))

        self.add_monitor(self.monitor_glass)
        self.add_monitor(self.monitor_live)

        # These are traces we could check for
        # luminous status:VISIBLE
        # epgui status:VISIBLE
        # HTML5 video: Player constructed

        # Add some steps - this is where the test is defined
        step = self.script.add_step(ScriptLaunchApp("pointer.cherry.team.nex.luminous",
                                                    validator=StateValidator(pass_key="luminous", pass_value="ok"),
                                                    timeout=datetime.timedelta(seconds=5.0), label="start",
                                                    monitor_label=""))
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


class Program:
    """
    Top level container for app life-cycle/tkInter.
    """

    def __init__(self):
        print("Test script")

        self.root = tk.Tk()
        TkUtils(self.root)  # Ensures service locator is populated

        self.settings = GlassUiSettings()
        self.llama = LlamaDevice(self.settings.ip, vpn_check=False)

        # The (Glass) ip used here is ONLY used if no arg1 is added on the command line and no LLAMA_IP="xx.xx.xx.xx" variable defined in the shell
        llama = script_init_llama(ip="192.168.1.154")
        print("Using IP: " + llama.ip)

        # Param 2 - script
        json_script = None
        if len(sys.argv) > 2:
            json_script = sys.argv[2]
            print("JSON script: " + json_script)

        # script = TestScript(llama, json_path=json_script)
        script = ScriptFramework(llama, json_path=json_script)
        script.setup()

        # Test saving the script
        # json_text = script.to_json_data()
        # script.save(json.dumps(json_text, indent=4))

        view = ScriptView(self.root, self.settings, llama, win_id=ScriptView.TAG_NAME)
        view.set_script(script)

    def run(self):
        """
        Trigger the tk event loop.
        """
        self.root.mainloop()


if __name__ == '__main__':
    Program().run()
