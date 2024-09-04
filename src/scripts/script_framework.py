import inspect
import json
import os.path
from abc import ABC
from time import sleep
from typing import Type

import json_utils
from async_reboot_sentry import AsyncRebootSentry
from log_monitor import LogMonitor, StateTrigger
from async_script import AsyncScript
from flash_worker import WorkerTextIODelegate
from script_check_json_result import ScriptCheckJsonResult
from script_command_alias import ScriptCommandAlias
from script_flash import ScriptFlash
from script_key import ScriptKey
from script_label import ScriptLabel
from script_launch_app import ScriptLaunchApp
from script_loop import ScriptLoop
from script_rdk_command import ScriptRdkCommand
from script_reboot import ScriptReboot
from script_ssh_command import ScriptSshCommand
from script_step import ScriptStep
from scripts import dict_utils

from dict_serialisable import SerialiseDictEncoder, DictSerialisable
from state_validator import StateValidator


# XXX: Restart monitors on reboot
# TODO: Script step that is a pop-up prompt

# TODO: Map of state changes - (prop sheet entry for dict?)
# FIXME: Timeout error - doesn't reset script

# XXX: Time test log - Merge + format output

# TODO: Regex capture to monitor state

# FIXME: Fix pause/reset

# FIXME: Review use of times (1h etc)



# Review: Consider using treeview as a list - https://stackoverflow.com/questions/75542474/is-there-list-box-in-ttk-like-in-tkinter

# Installing/start-up
# Review how to minimise the set-up overhead; Python, Git, VEnv... can it be scripted?
# Start-up app with single script/command

# Reporting
# FIXME: Generate reports
# Timestamp each step
# Capture results from all steps - not just the last iteration (in the event of a script looping)
# Option to keep running (currently testing stops on failure)
# On failure
# Grab logs
# Screen grab
# Summarize test steps (with timings)

# General
# Test to see how many devices can be driven by a Raspberry PI - whilst it is desirable to have fewer PIs to drive tests, there will be a limit to how many concurrent connections they can sustain to drive tests/monitor logs
# Can we interface with Xconf for images?
# Run suits of tests - possibly "scripts of scripts".
# Consider monitoring options... Google desktop, web-server dashboard, alerts via Slack/email?
# Excel export of script steps/timings.



# JSON name, class, constructor params...
script_types = {
    "ScriptStep": {"class": ScriptStep,
                   "params": ["name", "delay_ms", "wait_ms", "retries", "confirm_fn", "label", "line_handler",
                              "timeout", "validator", "monitor_label", "disabled"]},
    "ScriptKey": {"class": ScriptKey, "base": "ScriptStep",
                  "params": ["key_name", "wait_ms", "name"]},
    "ScriptLaunchApp": {"class": ScriptLaunchApp, "base": "ScriptSshCommand",
                        "params": ["appid"]},
    "ScriptLabel": {"class": ScriptLabel, "base": "ScriptStep",
                    "params": []},
    "ScriptLoop": {"class": ScriptLoop, "base": "ScriptStep",
                   "params": ["count", "dest_label"]},
    "ScriptRdkCommand": {"class": ScriptRdkCommand, "base": "ScriptStep",
                         "params": ["call"]},
    "ScriptSshCommand": {"class": ScriptSshCommand, "base": "ScriptStep",
                         "params": ["call"]},
    "ScriptCommandAlias": {"class": ScriptCommandAlias, "base": "ScriptStep",
                         "params": ["call"]},
    "ScriptCheckJsonResult": {"class": ScriptCheckJsonResult, "base": "ScriptStep",
                         "params": ["find_step_label", "json_path", "value", "test"]},
    "LogMonitor": {"class": LogMonitor, "base": "FlashWorker",
                   "params": ["log_path", "is_cherry", "name", "label"]},
    "StateTrigger": {"class": StateTrigger,
                     "params": ["find", "state_key", "state_value", "is_regex"]},
    "StateValidator": {"class": StateValidator,
                       "params": ["pass_key", "pass_value", "fail_key", "fail_value", "timeout"]},
    "ScriptReboot": {"class": ScriptReboot, "base": "ScriptStep",
                       "params": ["device", "wait_for_device"]},
    "ScriptFlash": {"class": ScriptFlash, "base": "ScriptStep",
                     "params": ["device", "wait_for_device", "folder_path", "filename"]}

}

"""
{ "class": "ScriptKey", "key_name": "SELECT", "wait_ms": 3000, "junk": "filter me" }

"""


class ScriptFramework(DictSerialisable):
    def __init__(self, llama, json_path=None):
        self.llama = llama
        self.script = None
        self.io_delegate = None
        self.json_path = json_path
        self.monitors: [LogMonitor] = []  # Log monitors
        self.json = None

        self.sentry = None  # Sentry thread to monitor (and restart) the monitors
        self.io_delegate = WorkerTextIODelegate()  # To output to console
        self.script = AsyncScript(llama=self.llama, io_delegate=self.io_delegate)

        self.title = ""
        self.description = ""
        self.steps = self.script.steps  # Alias to help with serialization

        self.on_hit_callback = None
        self.on_heartbeat_callback = None

    def is_empty(self):
        """
        @return: True if this script is 'blank', no steps, monitors, description.
        """
        if len(self.monitors) > 0:
            return False
        if self.script.steps:
            return False
        if self.description:
            return False
        return True

    def add_monitor(self, monitor: LogMonitor):
        self.monitors.append(monitor)
        # Wire-in the callback to bubble-up all monitor hits to our own callback
        monitor.set_on_hit_callback(self.on_hit)

    def setup(self):
        path = self.json_path
        if path:
            try:
                with open(path) as f:
                    self.json = json.load(f)
                    self.from_json(self.json)
            except IOError as error:
                dir = os.path.curdir
                full_path = os.path.join(dir, path)
                print("Failed to open file: " + path + "\n" + str(error))
                print("Abspath: " + os.path.abspath(full_path) + "\n")

    def run(self):
        self.script.reset()

        for monitor in self.monitors:  # type: LogMonitor
            monitor.start()

        self.sentry = AsyncRebootSentry(self)
        self.sentry.start()

        # This runs the script - it runs in its own thread
        self.script.start()

    def reset(self):
        """
        Resets the script ready to run again.
        """
        self.script.abandon()
        self.script.reset()

    def heartbeat(self):
        if self.on_heartbeat_callback:
            self.on_heartbeat_callback()

    def monitor(self):
        # Monitor the test and output to console every 2sec to show it's still alive
        while self.script.is_running():
            script_state = "Script: " + str(self.script)

            summary = ""
            for monitor in self.monitors:
                summary += "\n  " + str(monitor)
            print("Waiting... " + script_state + summary + "\n")

            sleep(2)

    def set_on_hit_callback(self, on_hit_callback):
        self.on_hit_callback = on_hit_callback

    def set_on_heartbeat_callback(self, on_heartbeat_callback):
        self.on_heartbeat_callback = on_heartbeat_callback

    def on_hit(self, monitor, trigger):
        if self.on_hit_callback:
            self.on_hit_callback(monitor, trigger)

    def set_json_path(self, path):
        self.json_path = path

    def has_path(self):
        return self.json_path is not None

    def save(self):
        self.save_as(self.json_path)

    def save_as(self, path):
        self.json_path = path
        json_data = self.to_json_data()
        self._save(json.dumps(json_data, indent=4))

    def _save(self, text, path=None):
        if not path:
            # Default to the object's path
            path = self.json_path

        if not path:
            print("JSON save with no path")
            return

        print("Saving: " + path)

        with open(path, "w") as file:
            file.write(text)

    @staticmethod
    def json_factory_resolve_params(factory_defs, cls_name, factory_info):
        """
        Builds a list of valid class parameters based of their factory_def, recursing into base defs as needed.
        @param factory_defs:
        @param cls_name:
        @param factory_info:
        @return: [str]
        """
        result = []
        # factory_info = factory_defs.get(cls_name)
        result.extend(factory_info.get("params"))
        base_cls_name = factory_info.get("base")
        if base_cls_name:
            base_factory_info = factory_defs.get(base_cls_name)
            if base_factory_info:
                params = ScriptFramework.json_factory_resolve_params(factory_defs, base_cls_name, base_factory_info)
                result.extend(params)
            else:
                print("JSON factory cls: " + cls_name + " references undefined base: " + base_cls_name)
        return result

    @staticmethod
    def json_factory(factory_defs, json_def):
        """
        Creates an object from a JSON def, based on the parameters listed in factory defs.
        @param factory_defs:
        @param json_def:
        @return:
        """
        result = None

        cls_name = json_def.get("class")
        if cls_name:
            factory_info = factory_defs.get(cls_name)
            if factory_info:
                cls: Type = factory_info.get("class")
                if cls:
                    filters = ScriptFramework.json_factory_resolve_params(factory_defs, cls_name, factory_info)
                    if filters:
                        params = dict_utils.filter_dict(json_def, filters)
                        cn = cls.__name__
                        cd = cls.__bases__
                        try:
                            result = cls(**params)
                        except TypeError as error:
                            print(str(error))
                            print(str(params))
        return result

    def to_json(self):
        """
        Turns the whole script into a JSON structure.
        @return:
        """

        result = {
            "title": self.title,
            "description": self.description,
            "monitors": [],
            "steps": []
        }

        node = json_utils.get_json_node(result, ["monitors"])
        for monitor in self.monitors:
            sd = LogMonitor.serialise_dict()
            monitors_json = DictSerialisable.to_json(monitor)
            node.append(monitors_json)

        node = json_utils.get_json_node(result, ["steps"])
        for step in self.script.steps:
            step_json = DictSerialisable.to_json(step)
            node.append(step_json)

        print(json.dumps(result, indent=4))
        return result

    def from_json(self, json_data):
        """
        json_data = {"steps": [
            {"class": "ScriptKey", "key_name": "SELECT", "wait_ms": 3000, "junk": "filter me"},
            {"class": "ScriptKey", "key_name": "SELECT", "wait_ms": 3000},
            {"class": "ScriptKey", "key_name": "SELECT", "wait_ms": 3000},
        ]}

        steps = ScriptFramework.from_steps_json(json_data)

        @param json_data:
        """

        self.title = json_utils.get_json_node(json_data, ["title"], "")
        self.description = json_utils.get_json_node(json_data, ["description"], "")

        monitors: list = json_utils.get_json_node(json_data, ["monitors"])
        if monitors:
            for monitor in monitors:
                obj: LogMonitor or None = ScriptFramework.json_factory(script_types, monitor)
                if obj:
                    self.add_monitor(obj)

                    state_triggers: dict = json_utils.get_json_node(monitor, ["state_triggers"])
                    if state_triggers:
                        for key, value in state_triggers.items():
                            trigger: StateTrigger or None = ScriptFramework.json_factory(script_types, value)

                            if trigger:
                                obj.add_state_trigger(trigger)

        steps: list = json_utils.get_json_node(json_data, ["steps"])
        if steps:
            for step in steps:
                obj = ScriptFramework.json_factory(script_types, step)
                if obj:
                    self.script.add_step(obj)

                    state_validators: dict = json_utils.get_json_node(step, ["validators"])
                    if state_validators:
                        for value in state_validators:
                            validator: StateValidator or None = ScriptFramework.json_factory(script_types, value)
                            if validator:
                                obj.add_validator(validator)

        self.bind_steps_to_monitors()

    def find_monitor_with_label(self, label) -> LogMonitor or None:
        for monitor in self.monitors:  #type: LogMonitor
            if monitor.label == label:
                return monitor
        return None

    def bind_steps_to_monitors(self):
        for step in self.steps:  #type: ScriptStep
            if step.monitor_label:
                monitor: LogMonitor or None = self.find_monitor_with_label(step.monitor_label)
                if monitor:
                    monitor.add_state_observer(step)

    @staticmethod
    def serialise_dict():
        return {"title": "", "description": "", "monitors": [], "steps": []}

    def serialise_use_class_name(self):
        return True

    def to_json_data(self):
        return DictSerialisable.to_json(self)
