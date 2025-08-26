import datetime
import inspect
import json
import os.path
from abc import ABC
from time import sleep
from typing import Type

import json_utils
from async_reboot_sentry import AsyncRebootSentry
from datetime_utils import datetime_to_file_friendly
from log_entry_script import LogEntryScript
from log_file_script import LogFileScript
from script_check_time_interval import ScriptCheckTimeInterval
from script_sniff_websocket import ScriptSniffWebsocket
from script_healthcheck_logs import ScriptHealthcheckLogs
from workbench_test_summary import WorkbenchTestSummary, TestState
from log_monitor import LogMonitor, StateTrigger
from async_script import AsyncScript
from flash_worker import WorkerTextIODelegate, FlashWorker, WorkerNullIODelegate
from process_utils import Result
from script_check_json_result import ScriptCheckJsonResult
from script_check_raw_result import ScriptCheckRawResult
from script_check_monitor_state import ScriptCheckMonitorState
from script_command_alias import ScriptCommandAlias
from script_flash import ScriptFlash
from script_key import ScriptKey
from script_label import ScriptLabel
from script_launch_app import ScriptLaunchApp
from script_loop import ScriptLoop
from script_rdk_command import ScriptRdkCommand
from script_reboot import ScriptReboot
from script_ssh_command import ScriptSshCommand
from script_adb_command import ScriptAdbCommand
from script_step import ScriptStep
from scripts import dict_utils

from dict_serialisable import SerialiseDictEncoder, DictSerialisable
from llama_device import LlamaDevice
from file_utils import ensure_folder_exists
from archive_utils import make_tarfile
from log_file_cherry import LogFileCherry
from log_file import LogFile
from log_file_llama import LogFileLlama
from time_range import TimeRange
from state_validator import StateValidator
from ui.script_reporting_options import ReportingOptions

# TODO: Script step that is a pop-up prompt

# Review: Consider using treeview as a list - https://stackoverflow.com/questions/75542474/is-there-list-box-in-ttk-like-in-tkinter

# General
# Test to see how many devices can be driven by a Raspberry PI - whilst it is desirable to have fewer PIs to drive tests, there will be a limit to how many concurrent connections they can sustain to drive tests/monitor logs
# Can we interface with Xconf for images?
# Consider monitoring options... Google desktop, web-server dashboard, alerts via Slack/email?
# Excel export of script steps/timings.

# XXX: Progress bar on output/reporting
# XXX: Save custom report settings
# XXX: Add 'default' report settings

# XXX: Doesn't refresh file list when returning from TestRails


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
    "ScriptAdbCommand": {"class": ScriptAdbCommand, "base": "ScriptStep",
                         "params": ["call"]},
    "ScriptCommandAlias": {"class": ScriptCommandAlias, "base": "ScriptStep",
                           "params": ["call"]},
    "ScriptCheckJsonResult": {"class": ScriptCheckJsonResult, "base": "ScriptStep",
                              "params": ["find_step_label", "json_path", "value", "test"]},
    "ScriptCheckRawResult": {"class": ScriptCheckRawResult, "base": "ScriptStep",
                             "params": ["find_step_label", "value", "test"]},
    "ScriptCheckTimeInterval": {"class": ScriptCheckTimeInterval, "base": "ScriptStep",
                                "params": ["find_step_label", "value", "test"]},
    "ScriptCheckMonitorState": {"class": ScriptCheckMonitorState, "base": "ScriptStep",
                                "params": ["key", "value", "test"]},
    "FlashWorker": {"class": FlashWorker,
                    "params": []},
    "LogMonitor": {"class": LogMonitor, "base": "FlashWorker",
                   "params": ["log_path", "is_cherry", "name", "label", "whole_log"]},
    "StateTrigger": {"class": StateTrigger,
                     "params": ["find", "state_key", "state_value", "is_regex"]},
    "StateValidator": {"class": StateValidator,
                       "params": ["pass_key", "pass_value", "fail_key", "fail_value", "timeout"]},
    "ScriptReboot": {"class": ScriptReboot, "base": "ScriptStep",
                     "params": ["device", "wait_for_device"]},
    "ScriptFlash": {"class": ScriptFlash, "base": "ScriptStep",
                    "params": ["device", "wait_for_device", "folder_path", "filename"]},
    "ScriptSniffWebsocket": {"class": ScriptSniffWebsocket, "base": "ScriptStep",
                             "params": ["call"]},
    "ScriptHealthcheckLogs": {"class": ScriptHealthcheckLogs, "base": "ScriptStep",
                              "params": ["check"]}

}

"""
{ "class": "ScriptKey", "key_name": "SELECT", "wait_ms": 3000, "junk": "filter me" }

"""


class ScriptFramework(DictSerialisable):
    def __init__(self, llama, json_path=None):
        self.llama = llama  # type: LlamaDevice
        self.script = None
        self.io_delegate = None
        self.json_path = json_path
        self.monitors: list[LogMonitor] = []  # Log monitors
        self.json = None

        self.sentry = None  # Sentry thread to monitor (and restart) the monitors
        self.io_delegate = WorkerNullIODelegate()  # To output to console
        self.script = AsyncScript(llama=self.llama, io_delegate=self.io_delegate, name="Test script")

        self.script.reporting_options_delegate = self  # Delegate to handle reporting options - HACK - refactor

        self.title = ""
        self.description = ""
        self.test_case_code = ""  # Test case number - optional test case code for TestRail integration (form of C4042073 - leading 'C' is optional)

        self.steps = self.script.steps  # Alias to help with serialization

        # This is a temp file to log the script's progress
        self.log = LogFileScript("workbench_script.log")
        self.report_options = None
        self.on_report_line = None  # Optional line handler for report generation feedback
        self.test_summary = WorkbenchTestSummary()

        # Callbacks
        self.on_hit_callback = None
        self.on_hit_reset_callback = None
        self.on_validator_callback = None
        self.on_validator_reset_callback = None

        self.on_heartbeat_callback = None

        self.on_pre_step_callback = None
        self.on_step_result_callback = None
        self.on_finished_callback = None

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

    def get_reporting_options(self):
        return self.report_options

    def add_monitor(self, monitor: LogMonitor):
        self.monitors.append(monitor)
        # Wire-in the callback to bubble-up all monitor hits to our own callback
        monitor.set_on_hit_callback(self.on_hit)
        monitor.set_on_hit_reset_callback(self.on_hit_reset)

    def setup(self):
        """
        Loads the JSON file (if present) and sets up the script ready to run.
        @return:
        """
        path = self.json_path
        if path:
            try:
                with open(path) as f:
                    self.json = json.load(f)
                    self.from_json(self.json)
            except IOError as error:
                current_dir = os.path.curdir
                full_path = os.path.join(current_dir, path)
                print("Failed to open file: " + path + "\n" + str(error))
                print("Abspath: " + os.path.abspath(full_path) + "\n")

    def run(self):
        self.script.reset()

        self.bind_steps_to_monitors()

        for monitor in self.monitors:  # type: LogMonitor
            monitor.reset_states()
            monitor.start()

        self.sentry = AsyncRebootSentry(self)
        self.sentry.start()

        # Wire-in script to local handlers
        self.script.on_pre_step_callback = self.on_pre_step
        self.script.on_step_result_callback = self.on_step_result
        self.script.on_validator_callback = self.on_validator
        self.script.on_validator_reset_callback = self.on_validator_reset

        self.script.on_finished = self.on_finished

        # FIXME: Set output options path

        # This runs the script - it runs in its own thread
        self.script.start()

    def reset(self):
        """
        Resets the script ready to run again.
        """
        self.script.abandon()
        self.script.reset()
        self.stop_monitors()

    def stop_monitors(self):
        self.sentry.abandon()
        for monitor in self.monitors:  # type: LogMonitor
            monitor.abandon()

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

    def set_on_hit_reset_callback(self, on_hit_reset_callback):
        self.on_hit_reset_callback = on_hit_reset_callback

    def set_on_validator_callback(self, callback):
        self.on_validator_callback = callback

    def set_on_validator_reset_callback(self, callback):
        self.on_validator_reset_callback = callback

    def set_on_heartbeat_callback(self, on_heartbeat_callback):
        self.on_heartbeat_callback = on_heartbeat_callback

    def set_on_step_result_callback(self, callback):
        self.on_step_result_callback = callback

    def set_on_pre_step_callback(self, callback):
        self.on_pre_step_callback = callback

    def set_on_finished_callback(self, callback):
        self.on_finished_callback = callback

    def on_hit(self, monitor, trigger):
        if self.on_hit_callback:
            self.on_hit_callback(monitor, trigger)
        else:
            print("Framework: no hit callback!")

    def on_hit_reset(self, monitor, trigger):
        if self.on_hit_reset_callback:
            self.on_hit_reset_callback(monitor, trigger)

    def on_step_result(self, step: ScriptStep, result):

        line = step.play_time
        entry = self.log.create_entry(line=step.to_log_line(), full_parse=True)
        print(f"{entry.datetime}")
        self.log.append_entry(entry)

        if self.on_step_result_callback:
            self.on_step_result_callback(step, result)

    def on_pre_step(self, step):
        if self.on_pre_step_callback:
            self.on_pre_step_callback(step)

    def on_validator(self, validator):
        if self.on_validator_callback:
            self.on_validator_callback(validator)
        else:
            print("Framework: No on_validator callback.")

    def on_validator_reset(self, validator):
        if self.on_validator_reset_callback:
            self.on_validator_reset_callback(validator)
        else:
            print("Framework: No on_validator_reset callback.")

    def on_finished(self, worker):
        print("Framework: OnFinished")
        self.stop_monitors()

        if self.on_finished_callback:
            self.on_finished_callback(worker)

    def set_json_path(self, path):
        self.json_path = path

    def has_path(self):
        return self.json_path is not None

    def save(self):
        """
        Saves to current path (if present)
        """
        self.save_as(self.json_path)

    def save_as(self, path, save_as_copy=False):
        """
        Converts to JSON representation and saves to given path.
        @param path:
        @param save_as_copy: If True does NOT update the path
        """
        if not save_as_copy:
            self.json_path = path
        json_data = self.to_json_data()
        self._save_raw_text(json.dumps(json_data, indent=4))

    def _save_raw_text(self, text, path=None):
        """
        Saves the text to to path.
        @param text:
        @param path:
        """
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
        @return: list[str]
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
            "test_case_code": self.test_case_code,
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
        self.test_case_code = json_utils.get_json_node(json_data, ["test_case_code"], "")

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

    def find_monitor_with_label(self, label) -> LogMonitor or None:
        for monitor in self.monitors:  # type: LogMonitor
            if monitor.label == label:
                return monitor
        return None

    def bind_steps_to_monitors(self):
        """
        Binds the steps to any monitors that they reference (as observers).
        This is needed before the script (validators) will run correctly.

        SIDE EFFECT: Binds steps to framework
        @return:
        """
        for step in self.steps:  # type: ScriptStep
            step.framework = self

            if step.monitor_label:
                monitor: LogMonitor or None = self.find_monitor_with_label(step.monitor_label)
                if monitor:
                    monitor.add_state_observer(step)

    @staticmethod
    def serialise_dict():
        return {"title": "", "description": "", "test_case_code": "", "monitors": [], "steps": []}

    def serialise_use_class_name(self):
        return True

    def to_json_data(self):
        return DictSerialisable.to_json(self)

    def set_reporting_options(self, options):
        self.report_options = options

    @staticmethod
    def to_folder_name(template, time_local: str, time_utc: str, test_name: str) -> str:
        result = template
        result = result.replace("%d", time_local)
        result = result.replace("%u", time_utc)
        result = result.replace("%n", test_name)
        return result

    def report_line(self, text, color="text"):
        if self.on_report_line:
            self.on_report_line(text, color)

    def result_to_test_state(self, result: Result) -> TestState:
        """
        Converts a script result to a test state.
        @param result:
        @return:
        """
        test_state = TestState.not_run
        if result:

            if result.error_num == Result.ErrorNum.SUCCESS:
                test_state = TestState.passed
            elif result.error_num == Result.ErrorNum.FAILED:
                test_state = TestState.failed
            elif result.error_num == Result.ErrorNum.TIMEOUT:
                test_state = TestState.not_run
            elif result.error_num == Result.ErrorNum.CANCELLED:
                test_state = TestState.not_run
            else:
                # Error numbers from command line tool can be ANY non-zero.
                test_state = TestState.failed

        return test_state

    def post_run_report(self, line_handler, test_run=None):
        # Serialise results
        # Triage

        if not self.report_options:
            print("No reporting options set")
            return

        self.on_report_line = line_handler

        now_utc = datetime.datetime.now(datetime.timezone.utc)
        now_local = datetime.datetime.now()

        print(f"Now_local: {now_local}")
        print(f"Now_utc: {now_utc}")
        # Now_utc: 2024-09-20 10:56:59.845448+00:00
        time_utc_str = datetime_to_file_friendly(now_utc)
        time_local_str = datetime_to_file_friendly(now_utc)

        options: ReportingOptions = self.report_options

        # Use report path ONLY if no test run path
        report_parent_dir = options.report_path
        if test_run and test_run.path:
            report_parent_dir = test_run.path

        dir_template = options.dir_template
        dir_name = dir_template
        if not dir_name:
            dir_name = "report"
        script_name = self.title.replace(" ", "_")
        dir_name = ScriptFramework.to_folder_name(dir_template, time_local_str, time_utc_str, script_name)
        report_dir = os.path.join(report_parent_dir, dir_name)
        print(f"Report path: {report_dir}")
        ensure_folder_exists(report_dir)

        llama_logs_dir = None
        cherry_logs_dir = None

        color = "highlight"

        if options.capture_llama_screen:
            self.report_line("Capture Glass screen")
            llama_file = f"llama_screen_{time_utc_str}.png"
            print(f"Llama: {llama_file}")
            self.llama.capture_screenshot(report_dir, file_name=llama_file)
        if options.capture_live_screen:
            self.report_line("Capture Live screen")
            cherry_file = f"cherry_screen_{time_utc_str}.png"
            self.llama.capture_live(report_dir, file_name=cherry_file)
        if options.copy_llama_logs:
            self.report_line("Copying Glass logs", color)
            llama_logs_dir = os.path.join(report_dir, "llama")
            self.llama.logs_copy(local_target=llama_logs_dir)
        if options.copy_live_logs:
            self.report_line("Copying Live logs", color)
            cherry_logs_dir = os.path.join(report_dir, "cherry")
            self.llama.cherry_logs_copy(local_target=cherry_logs_dir)

        self.report_line("Writing test_script")

        script_path = os.path.join(report_dir, "test_script.json")
        self.save_as(script_path, save_as_copy=True)

        self.report_line("Writing test log")
        script_log_path = os.path.join(report_dir, "workbench_script.log")
        self.log.file_path = script_log_path
        self.log.export_as_mw(script_log_path)

        self.report_line("Writing test summary")
        self.test_summary.set_folder_path(report_dir)
        result = self.script.result
        test_state = None
        if result:
            test_state = self.result_to_test_state(result)
        self.test_summary.set_state(test_state)
        self.test_summary.set_uploaded(False)
        self.test_summary.set_script_path(script_path)
        self.test_summary.set_test_case_id(self.get_test_case_id())
        if test_run:
            self.test_summary.set_test_run_id(test_run.test_run_id)
            self.test_summary.set_test_run_name(test_run.test_run_name)
        comment = self.script.summarise_test_result()
        self.test_summary.set_comment(comment)

        self.test_summary.save()

        if options.merge_script_with_logs:
            llama_logs = None
            cherry_logs = None
            if llama_logs_dir:
                self.report_line("Merging Glass logs", color)
                llama_logs = LogFile.combine_logs(folder_path=llama_logs_dir, log_class=LogFileLlama)
            if cherry_logs_dir:
                self.report_line("Merging Live logs", color)
                cherry_logs = LogFile.combine_logs(folder_path=cherry_logs_dir, log_class=LogFileCherry)

            self.report_line("Merging logs")
            combined = self.log.create_new_merged(llama_logs)  # None safe
            if cherry_logs:
                combined = combined.merge(cherry_logs)

            self.report_line("Exporting HTML report")
            combined_log_path = os.path.join(report_dir, "combined.html")
            combined.export_as_html(combined_log_path)

            if len(self.log.items) > 1:
                start_log_entry: LogEntryScript = self.log.items[0]
                end_log_entry: LogEntryScript = self.log.items[-1]
                time_range = TimeRange(start_log_entry.datetime,
                                       end_time=end_log_entry.datetime + datetime.timedelta(seconds=10))
                combined.mask_items_by_time(time_range)

                combined_short_log_path = os.path.join(report_dir, "combined_short.html")
                combined.export_as_html(combined_short_log_path)

        # Keep last - tgz ---------------------
        if options.tar_reports:
            self.report_line("Compressing to TGZ")
            tgz_file = "reports_" + time_local_str + ".tgz"
            tgz_full_path = os.path.join(report_dir, tgz_file)
            # self.update_output("Writing: " + tgz_file + "\n")
            # Can throw exception if the folder is not present
            make_tarfile(tgz_full_path, report_dir)

        self.report_line("Done", color="lowlight")

    def get_test_case_id(self) -> int:
        """
        Extracts the test case id (int) from the test script code ('C' prefixed).
        @return:
        """
        result = -1
        code = self.test_case_code
        if code:
            if code[0].lower() == "c":
                code = code[1:]
            try:
                result = int(code)
            except ValueError:
                print("Invalid test case code: " + code)

        return result
