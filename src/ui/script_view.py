import json
import os.path
from copy import copy
from functools import partial
from time import sleep

from PySide6.QtCore import Qt, QTimer, QEvent
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox, QLabel, QPushButton,
                               QRadioButton, QButtonGroup, QTabWidget, QScrollArea, QMessageBox, QFileDialog, QFrame)

import file_utils
import string_utils
from dict_serialisable import DictSerialisable
from glassuisettings import GlassUiSettings, get_testrail_config_from_settings
from log_monitor import LogMonitor, StateTrigger
from file_utils import get_project_root, FileSystemObject
from process_utils import Result
from script_check_time_interval import ScriptCheckTimeInterval
from script_flash import ScriptFlash
from script_reboot import ScriptReboot
from script_sniff_websocket import ScriptSniffWebsocket
from script_healthcheck_logs import ScriptHealthcheckLogs
from testrail_utils import TestRailApis, find_project_by_name, find_run_by_name, TestRailResult, TestRailStatus
from ui.device_ip_selector import DeviceIpSelector
from ui.property_adaptor import PropertyAdaptorEntry, PropertyAdaptor, FieldDescriptor
from script_check_json_result import ScriptCheckJsonResult
from script_check_raw_result import ScriptCheckRawResult
from script_check_monitor_state import ScriptCheckMonitorState
from script_command_alias import ScriptCommandAlias
from script_key import ScriptKey
from script_label import ScriptLabel
from script_launch_app import ScriptLaunchApp
from script_loop import ScriptLoop
from script_rdk_command import ScriptRdkCommand
from script_ssh_command import ScriptSshCommand
from script_adb_command import ScriptAdbCommand
from script_step import ScriptStep
from scripts.script_framework import ScriptFramework, script_types
from state_validator import StateValidator
from ui.choice_button import ChoiceButton
from ui.monitor_grid import MonitorGrid
from ui.object_grid import ObjectGrid
from ui.script_reporting_options import ReportingOptions
from ui.script_reporting_view import ScriptReportingView
from ui.step_grid import StepGrid
from ui.property_sheet import PropertySheet, PropertyItem, PropertyDescriptorTable, PropertyStyle, PropertyDescriptor
from ui.style_utils import STYLE_TOGGLE_BUTTON, set_buttons_enable, STYLE_WARNING_BUTTON, apply_style
from test_run import TestRun, TestRunFile
from ui.test_run_view import TestRunView
from ui.gui_thread import gui_callback
from ui.tk_ui_utils import tk_set_text, set_enabled_state
from ui.ui_utils import UiUtils
from ui.ui_components import WbWindow, WbSplitter
from ui.upload_run_results_view import UploadRunResultsView
from ui.wbscrolledtext import WbScrolledText
from workbench_test_summary import WorkbenchTestSummary, TestState
from worker_thread import WorkerState



class ScriptView(WbWindow):
    TAG_NAME = "ScriptView"

    @staticmethod
    def new_script_window(root, settings, llama, open_script_path=None):
        # We now have our own device/ip/llama selector, so we'll copy the one we're given which makes our llama independent.
        llama = copy(llama)
        new_script = ScriptFramework(llama)
        new_script.title = "New script"
        editor = ScriptView(root, settings, llama, win_id=ScriptView.TAG_NAME)
        editor.set_script(new_script)
        editor.show()
        if open_script_path:
            editor.open_run_config_view(open_script_path)

    @staticmethod
    def open_script_window(root, settings, llama, editor_window: "ScriptView" = None):
        file_path, _ = QFileDialog.getOpenFileName(root, "Open script", "", "Scripts (*.json);;All Files (*)")
        if file_path:
            # We now have our own device/ip/llama selector, so we'll copy the one we're given which makes our llama independent.
            llama = copy(llama)
            new_script = ScriptFramework(llama, json_path=file_path)
            new_script.setup()

            # If a ScriptView window is provided and it's empty, we can open the script in that.
            editor = None
            if editor_window and editor_window.framework:
                if editor_window.framework.is_empty():
                    editor = editor_window

            if not editor:
                editor = ScriptView(root, settings, llama, win_id=ScriptView.TAG_NAME)
            editor.set_script(new_script)
            editor.show()
            editor.lift()

    def selection_changed(self, grid: ObjectGrid):
        """
        Called when the selection changes in the either step or monitor grids.
        """
        selection = grid.get_selected_objects()

        if len(selection) == 1:
            item: DictSerialisable = selection[0]

            grid.on_selection_update(item)

            raw_fields = item.serialise_dict()
            fields = []
            for key, value in raw_fields.items():
                fields.append((key, key))
            self.properties.empty()
            adaptor = PropertyAdaptor(item, self.properties, fields, descriptor_table=self.props_table)
            adaptor.bind()
            self.properties.set_on_changed(partial(self.object_updated, grid=grid))

            self.properties_results.empty()

            if isinstance(item, ScriptStep):
                print("Step selected")
                result = item.result
                if result:
                    self.populate_results_property_sheet(result)

                    # Add stopwatch to results - the stopwatch is a property of the step.
                    fields = [FieldDescriptor(attr_name="stopwatch", read_only=True)]
                    adaptor_results = PropertyAdaptor(item, self.properties_results, fields,
                                                      descriptor_table=self.props_table)
                    adaptor_results.bind()

            elif isinstance(item, StateValidator):
                print("Validator selected")
                result = item.validator_result
                if result:
                    fields = [("success", "success"), ("fail", "fail"), ("timeout", "timeout")]
                    adaptor_results = PropertyAdaptor(result, self.properties_results, fields,
                                                      descriptor_table=self.props_table)
                    adaptor_results.bind()
            elif isinstance(item, LogMonitor):
                print("LogMonitor selected")
                result = item.result
                if result:
                    self.populate_results_property_sheet(result)
                if item.states:
                    self.properties_results.add_label("Trigger States")
                    fields = item.states.keys()
                    adaptor_results = PropertyAdaptor(item.states, self.properties_results, fields, None)
                    adaptor_results.bind()
            elif isinstance(item, StateTrigger):
                print("StateTrigger selected")

                fields = [FieldDescriptor(attr_name="matched_text", read_only=True)]
                adaptor_results = PropertyAdaptor(item, self.properties_results, fields,
                                                  descriptor_table=self.props_table)
                adaptor_results.bind()

    def populate_results_property_sheet(self, result):
        fields = [("error_num", "error_num"), ("error_text", "error_text"), ("text", "text"),
                  ("format", "format")]
        adaptor_results = PropertyAdaptor(result, self.properties_results, fields,
                                          descriptor_table=self.props_table)
        adaptor_results.bind()

    def object_updated(self, property_item: PropertyItem, grid=None):
        print("Updated... " + str(property_item))
        adaptor_entry: PropertyAdaptorEntry = property_item.tag
        obj = adaptor_entry.obj

        grid.update_object(obj)

    def set_script(self, script: ScriptFramework):
        """
        Set the script to be edited, rebuilding the UI.
        @param script:
        @return:
        """
        self.framework = script
        tk_set_text(self.text_title, script.title)
        tk_set_text(self.text_description, script.description)
        tk_set_text(self.text_case_num, script.test_case_code)
        self.refresh_monitors()
        self.refresh_steps()

        self.bt_save.setEnabled(self.framework.has_path())
        self.update_title()

    def update_title(self):
        title = "Script Editor"
        path = self.framework.json_path
        if path:
            file = os.path.basename(path)
            title += " [" + file + "]"
        self.setWindowTitle(title)

    def refresh_monitors(self):
        self.grid_monitors.empty()

        framework = self.framework  # type: ScriptFramework
        for item in framework.monitors:  # type: LogMonitor
            a = self.grid_monitors.add_monitor(item, item.name)

    def refresh_steps(self):
        self.grid_steps.empty()

        framework = self.framework  # type: ScriptFramework
        for item in framework.script.steps:  # type: ScriptStep
            a = self.grid_steps.add_step(item, item.name)

    def soft_refresh_steps(self):
        """
        Forces each step to 'refresh' in-situ - it doesn't rebuild the steps - more like "repaint".
        @return:
        """
        framework = self.framework  # type: ScriptFramework
        for item in framework.script.steps:  # type: ScriptStep
            self.grid_steps.update_object(item)

    def add_step(self, type_cls, *args, **kwargs):
        self.framework.script.add_step(type_cls(*args, **kwargs))
        self.refresh_steps()

    def delete_selected_step(self):
        selected = self.grid_steps.selection()
        for iid in selected:
            obj = self.grid_steps.get_object(iid)
            if obj is None:
                continue
            self.grid_steps.delete(iid)
            if obj in self.framework.script.steps:
                self.framework.script.steps.remove(obj)

    def click_delete_monitor_item(self):
        selected = self.grid_monitors.selection()
        for iid in selected:
            obj = self.grid_monitors.get_object(iid)
            if type(obj) is LogMonitor:
                self.framework.monitors.remove(obj)
            elif type(obj) is StateTrigger:
                monitor_iid = self.grid_monitors.parent_of(iid)
                monitor = self.grid_monitors.get_object(monitor_iid)
                monitor.delete_state_trigger(obj)
            else:
                print("Delete not implemented for this type")
            self.grid_monitors.delete(iid)

    def click_kill_monitor_item(self):
        selected = self.grid_monitors.selection()
        for iid in selected:
            obj = self.grid_monitors.get_object(iid)
            if type(obj) is LogMonitor:
                obj.abandon()

    def sort_steps(self):
        i = 0
        for child_id in self.grid_steps.get_children():
            obj = self.grid_steps.get_object(child_id)

            # See if the object is in the script at this index - if not move it
            try:
                found_idx = self.framework.script.steps.index(obj)
                if found_idx != i:
                    self.framework.script.steps.remove(obj)
                    self.framework.script.steps.insert(i, obj)
            except ValueError as err:
                print("Re-sorting script steps failed! Suspect orphaned object in script steps: " + str(err))
            i += 1

    # MENU ========================================

    def dummy(self):
        ...

    def click_add_monitor(self):
        item = LogMonitor()
        self.framework.add_monitor(item)
        a = self.grid_monitors.add_monitor(item, item.name)

    def click_add_trigger(self):
        iids = self.grid_monitors.selection()
        if len(iids) == 0:
            QMessageBox.warning(self, "Nothing to do", "No monitor selected.")
            return

        iid = iids[0]
        obj = self.grid_monitors.get_object(iid)
        monitor: LogMonitor or None = None
        if type(obj) is LogMonitor:
            print("Monitor")
            monitor = obj
        elif type(obj) is StateTrigger:
            print("Trigger")
            p_iid = self.grid_monitors.parent_of(iid)
            monitor = self.grid_monitors.get_object(p_iid)

        if monitor:
            monitor_iid = self.grid_monitors.find_object_id(monitor)
            trigger = StateTrigger()
            monitor.add_state_trigger(trigger)
            self.grid_monitors.add_trigger(monitor_iid, monitor, trigger)

    def click_add_validator(self):
        iids = self.grid_steps.selection()
        if len(iids) == 0:
            QMessageBox.warning(self, "Nothing to do", "No step selected.")
            return

        iid = iids[0]
        obj = self.grid_steps.get_object(iid)
        step: ScriptStep or None = None
        # Find the step OR (if a validator is selected) the step that is the parent
        if isinstance(obj, ScriptStep):
            print("ScriptStep")
            step = obj
        elif type(obj) is StateValidator:
            print("Validator")
            p_iid = self.grid_steps.parent_of(iid)
            step = self.grid_steps.get_object(p_iid)

        if step:
            step_iid = self.grid_steps.find_object_id(step)
            validator = StateValidator()
            step.add_validator(validator)
            self.grid_steps.add_validator(step_iid, step, validator)

    def click_new(self):
        ScriptView.new_script_window(self.root, self.settings, self.llama)

    def click_open(self):
        ScriptView.open_script_window(self.root, self.settings, self.llama, editor_window=self)

    def click_save(self):
        self.framework.save()

    def click_save_as(self):
        dir_path = get_project_root()
        name = self.framework.title.replace(" ", "_")
        if not name:
            name = "dummy"
        file_path, _ = QFileDialog.getSaveFileName(self, "Save script as", os.path.join(dir_path, name + ".json"),
                                                   "Scripts (*.json)")
        if not file_path:
            return None
        if not os.path.splitext(file_path)[1]:
            file_path += ".json"

        self.framework.save_as(file_path)
        # Side-effect - enable the "save" button
        self.bt_save.setEnabled(self.framework.has_path())
        self.update_title()

    def open_run_config_view(self, open_script_path=None):
        self.test_run_form = TestRunView(self.root, settings=self.settings, win_id=TestRunView.TAG_NAME,
                                         test_run=self.test_run,
                                         on_apply_command=self.on_run_selected, import_path=open_script_path)
        self.test_run_form.show()
        # Lift the window to the top.
        # Crudely, we do this after a delay - if this is called from the TestRailConfig this window takes longer to
        # layout/paint, so we get the wrong window z-order.
        QTimer.singleShot(250, self.test_run_form.lift)

    def click_open_run(self):
        """
        Open the test run dialog to select scripts to run. (Where a 'run' is a group of scripts)
        @return:
        """
        self.open_run_config_view()

    def click_upload_script(self):
        script_path = self.framework.json_path

        test_case_id = self.framework.get_test_case_id()

        if test_case_id == -1:
            QMessageBox.critical(self, "TestRail error", "No valid test case ID set.")
            return

        # We need to save the file first to ensure the file is current.
        # FIXME: Should we save to a tmp file (enforcing filename)?
        self.click_save()

        url, user, key = get_testrail_config_from_settings(self.settings)

        client = TestRailApis(url, user, key)

        accessible = client.is_accessible()
        print(f"Accessible: {accessible}")
        access_error = client.access_error

        if not accessible:
            QMessageBox.critical(self, "TestRail access error",
                                 "Can't reach Testrail. You may need to confirm network/VPN access.\n\n" + str(
                                     access_error))
            return

        # Get attachments for test case
        attachments = client.get_attachments_for_case(test_case_id)
        attachment_id = None

        if attachments:
            # Find .json file
            for attachment in attachments:
                file_name = attachment.get('name')
                if file_name == os.path.basename(script_path):
                    attachment_id = attachment.get('id')
                    print(f"Found attachment: {attachment_id}")
                    found = True
                    break

        if attachment_id:
            answer = QMessageBox.question(self, "Script already uploaded",
                                          "Script already uploaded to TestRail.\nDo you want to update it?",
                                          QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)
            if answer != QMessageBox.StandardButton.Ok:
                return

        # Upload script
        result = client.add_attachment_for_case(test_case_id, script_path)
        print(f"Uploaded: {result}")

        if attachment_id:
            # Delete the legacy script
            result = client.delete_attachment(attachment_id)
            print(f"Updated: {result}")

        # Add the automation ID to the test case - ONLY if there isn't one already.
        case = client.get_case(test_case_id)
        auto_id_str = case.get('custom_automation_id')
        if auto_id_str is None:
            case_id_str = 'C' + str(test_case_id)
            client.update_case(test_case_id, {'custom_automation_id': case_id_str})
        else:
            print(f"Automation ID already set: {auto_id_str}")

        QMessageBox.information(self, "Script uploaded", "Script uploaded to TestRail.")

    def click_upload_results_to_testrail(self):
        run = self.test_run

        run_folder = None
        if run:
            run_folder = run.path
        print(f"Run folder: {run_folder}")

        self.upload_view = UploadRunResultsView(self.root, settings=self.settings, llama=self.llama,
                                                win_id=UploadRunResultsView.TAG_NAME, import_path=run_folder)
        self.upload_view.show()

        return

    def junk_create_custom_steps(self, test_result):
        """
        Create some custom steps for the test result. This is TEST CODE and needs the steps to have been created in
        TestRail.
        @param test_result:
        @return:
        """

        """
        {
            "status_id": 5,
            "comment": "This test failed",
            "elapsed": "15s",
            "defects": "TR-7",
            "version": "1.0 RC1 build 3724",
            "custom_step_results": [
                {
                    "content": "Step 1",
                    "expected": "Expected Result 1",
                    "actual": "Actual Result 1",
                    "status_id": 1
                },
                {
                    "content": "Step 2",
                    "expected": "Expected Result 2",
                    "actual": "Actual Result 2",
                    "status_id": 2
                }
            ]
        }
        """

        test_result.set_elapsed("15s")
        steps = []
        step = {
            "content": "Step 1",
            "expected": "Expected Result 1",
            "actual": "Actual Result 1",
            "status_id": 1
        }
        steps.append(step)
        step = {
            "content": "Step 2",
            "expected": "Expected Result 2",
            "actual": "Actual Result 2",
            "status_id": 2
        }
        steps.append(step)
        test_result.set_custom_step_results(steps)

    def on_run_selected(self, test_run: TestRun):
        print("Apply")
        self.test_run = test_run

        # Shouldn't be needed - this is not supposed to happen.
        if self.test_run is None:
            QMessageBox.critical(self, "No test run", "No test run object created when returning from TestRunView.")

        file_objs = test_run.script_files

        # If we have scripts, load the first one
        if len(file_objs) > 0:
            # FIXME: If you kill this window with the child TestRunConfig open, pressing OK on the child will throw
            #  - this is hooked into the OK callback.
            tk_set_text(self.run_label, "Run: " + str(len(file_objs)) + " scripts")
            file_obj = file_objs[0]
            print(file_obj)

            script = self.test_run.get_current_script()
            path = script.path
            self.open_and_set_script(path)

        self.refresh_run_arrows()

    def update_run_info(self):
        """
        Update the run info - this is called when the test run is selected/progressed.
        @return:
        """
        test_run = self.test_run

        if test_run:
            file_objs = test_run.script_files

            # If we have scripts, load the first one
            if len(file_objs) > 0:
                # Summerise which scripts in the run have passed/failed
                passed = 0
                failed = 0
                for file_obj in file_objs:
                    run_file: TestRunFile = file_obj
                    # XXX: FIXME -
                    if run_file.test_summary:
                        summary = run_file.test_summary
                        state: TestState = summary.state
                        print(f"State: {state}")

                        if state == TestState.passed:
                            passed += 1
                        elif state == TestState.failed:
                            failed += 1

                # tk_set_text(self.run_label,
                #             "Run: " + str(len(file_objs)) + " scripts, " + str(passed) + " passed, " + str(
                #                 failed) + " failed")
                tk_set_text(self.run_label,
                            "Run: " + str(len(file_objs)) + " scripts")

    def open_and_set_script(self, path):
        """
        Open a script file and set it as the current script.
        This does everything needed to load a script file.
        @param path:
        @return:
        """
        new_script = ScriptFramework(self.llama, json_path=path)
        new_script.setup()
        self.set_script(new_script)

    def refresh_run_arrows(self):
        if self.test_run:
            set_enabled_state(self.run_prev_button, self.test_run.has_previous_script())
            set_enabled_state(self.run_next_button, self.test_run.has_next_script())
            tk_set_text(self.run_x_of_y_label,
                        f"{self.test_run.current_script_idx + 1} of {self.test_run.get_script_count()}")
        else:
            set_enabled_state(self.run_prev_button, False)
            set_enabled_state(self.run_next_button, False)
            tk_set_text(self.run_x_of_y_label, "0 of 0")

    def click_next_run(self):
        print("Next")
        if self.test_run:
            next_script = self.test_run.get_next_script()
            if next_script:
                self.open_and_set_script(next_script.path)
        self.refresh_run_arrows()

    def click_prev_run(self):
        print("Prev")
        if self.test_run:
            prev_script = self.test_run.get_previous_script()
            if prev_script:
                self.open_and_set_script(prev_script.path)
        self.refresh_run_arrows()

    def click_reset(self):
        self.framework.reset()

    def event(self, e):
        # Refresh 'paste' state when the window is activated
        if e.type() == QEvent.Type.WindowActivate:
            self.paste_update_state()
        return super().event(e)

    def paste_update_state(self):
        text = UiUtils.paste_from_clipboard()
        clip_contents_good = (text.find("ScriptKey") != -1)
        set_enabled_state(self.bt_paste_keys, clip_contents_good)

    def click_paste_key_recording(self):
        """
        script.add_step(ScriptKey("HOME", delay_ms=1365))
        script.add_step(ScriptKey("VOLPLUS", delay_ms=2149))
        script.add_step(ScriptKey("VOLPLUS", delay_ms=774))
        script.add_step(ScriptKey("VOLPLUS", delay_ms=689))
        """
        text = UiUtils.paste_from_clipboard()
        lines = text.splitlines()
        for line in lines:
            key = string_utils.extract_between(line, 'ScriptKey("', '"')
            delay_text = string_utils.extract_between(line, 'delay_ms=', '))')
            if key and delay_text:
                try:
                    delay = int(delay_text)
                    self.add_step(ScriptKey, key, delay_ms=delay)
                except ValueError:
                    QMessageBox.critical(self, "Error", "Problem with clipboard contents - sorry")

    def style_grid(self, grid: ObjectGrid):
        grid.tag_configure("current", background='darkorange', foreground='black')
        grid.tag_configure("done", background='grey', foreground='black')
        grid.tag_configure("error", background='orange', foreground='black')
        grid.tag_configure("fired", background='darkred', foreground='black')
        grid.tag_configure("disabled", foreground='grey')

    def style_grid_step(self, grid: ObjectGrid, obj, *, tags=None, modify_tags=None):
        grid.style_grid_item(obj, tags=tags, modify_tags=modify_tags)

    def on_step_handler(self, step):
        print("View --> " + str(step))
        self.style_grid_step(self.grid_steps, step, modify_tags="current")
        self.grid_steps.update_object(step)
        if self.last_step:
            self.style_grid_step(self.grid_steps, self.last_step, modify_tags="-current")
            self.grid_steps.update_object(self.last_step)
        self.last_step = step

    def on_step_result_handler(self, step, result):
        self.grid_steps.update_object(step)

        # If this is the selected step, update the results property sheet
        if self.grid_steps.get_selected_objects() == [step]:
            # This needs an event (although the only field used is the widget)
            # self.selection_changed()

            # This could be refactored to a method
            self.properties_results.empty()
            self.populate_results_property_sheet(result)

        elif self.grid_monitors.get_selected_objects():
            # TODO: This could be a monitor or a trigger - we need to handle both.
            self.properties_results.empty()
            self.populate_results_property_sheet(result)

    def on_hit_handler(self, monitor, trigger):
        print("View: on_hit_handler")
        self.grid_monitors.update_object(trigger)
        self.style_grid_step(self.grid_monitors, trigger, modify_tags="fired")

    def on_reset_hit_handler(self, monitor, trigger):
        print("View: on_reset_hit_handler")
        self.grid_monitors.update_object(trigger)
        self.style_grid_step(self.grid_monitors, trigger, tags=())

    def on_validator_handler(self, validator):
        print("View: on_validator_handler")
        self.grid_steps.update_object(validator)
        self.style_grid_step(self.grid_monitors, validator, modify_tags="fired")

    def on_reset_validator_handler(self, validator):
        print("View: on_reset_validator_handler")
        self.grid_steps.update_object(validator)
        self.style_grid_step(self.grid_monitors, validator, tags=())

    def on_heartbeat_handler(self):
        framework = self.framework  # type: ScriptFramework
        for item in framework.monitors:  # type: LogMonitor
            self.grid_monitors.update_object(item)

        if self.last_step:
            self.grid_steps.update_object(self.last_step)

    def click_play(self):
        # The framework calls these from its worker threads - queue them onto the GUI thread.
        self.framework.set_on_step_result_callback(gui_callback(self.on_step_result_handler))
        self.framework.set_on_pre_step_callback(gui_callback(self.on_step_handler))
        self.framework.set_on_finished_callback(gui_callback(self.update_playback_thread_finished))
        self.framework.set_on_hit_callback(gui_callback(self.on_hit_handler))
        self.framework.set_on_hit_reset_callback(gui_callback(self.on_reset_hit_handler))
        self.framework.set_on_validator_callback(gui_callback(self.on_validator_handler))
        self.framework.set_on_validator_reset_callback(gui_callback(self.on_reset_validator_handler))
        self.framework.set_on_heartbeat_callback(gui_callback(self.on_heartbeat_handler))

        state = self.framework.script.state
        print(f"IP={self.llama.ip}")
        if state == WorkerState.READY or state == WorkerState.FINISHED:
            self.framework.run()
        elif state == WorkerState.RUNNING:
            self.framework.script.pause()
        elif state == WorkerState.PAUSED:
            self.framework.script.resume()
        sleep(0.2)  # Nasty fudge to let thread wake-up

        self.soft_refresh_steps()

        self.update_play_state()

    def update_playback_thread_finished(self, worker):
        self.update_play_state()
        self.report_level_changed()  # Force update
        self.framework.post_run_report(self.report_line_handler, self.test_run)

        # If we are in a run - step through to the next test.
        if self.test_run:
            next_script = self.test_run.get_next_script()
            if next_script:
                self.open_and_set_script(next_script.path)
                self.refresh_run_arrows()

                self.click_play()

    def report_line_handler(self, text, color_style="text"):
        color = UiUtils.default_palette_text_to_color(color_style)
        self.label_reporting_status.setStyleSheet(f"color: {color};")
        tk_set_text(self.label_reporting_status, text)

    def update_play_state(self):
        """
        Update all the controls
        @return:
        """
        prompt = self.play_state_to_prompt()
        tk_set_text(self.bt_play, prompt)

        state = self.framework.script.state
        if state == WorkerState.READY or state == WorkerState.FINISHED:
            # Grey out reset
            set_buttons_enable(self.bt_reset, False)
            self.style_grid_step(self.grid_steps, self.last_step, tags=())
        else:
            set_buttons_enable(self.bt_reset, True)

        # Refresh the run summary info
        self.update_run_info()

    def play_state_to_prompt(self):
        state = self.framework.script.state
        prompt = "-"
        if state == WorkerState.RUNNING:
            prompt = "Pause"
        elif state == WorkerState.PAUSED or state == WorkerState.FINISHED:
            prompt = "▶︎"
        return prompt

    def on_title_changed(self):
        if self.framework:
            self.framework.title = self.text_title.get_text()

    def on_description_changed(self):
        if self.framework:
            self.framework.description = self.text_description.get_text()

    def on_test_case_code_changed(self):
        if self.framework:
            self.framework.test_case_code = self.text_case_num.get_text()

    def generate_monitor_labels(self):
        result = []
        for monitor in self.framework.monitors:  # type: LogMonitor
            label = monitor.label
            if label:
                result.append(label)
        return result

    def generate_step_labels(self):
        result = []
        for step in self.framework.steps:  # type: ScriptStep
            label = step.label
            if label:
                result.append(label)

        print("Labels: " + str(result))
        return result

    def click_steps_copy(self):
        selection = self.grid_steps.get_selected_objects()
        for o in selection:  # type: ScriptStep
            json_data = o.to_json_data()
            text = json.dumps(json_data)

            print(f"Obj text: {text}")
            UiUtils.copy_to_clipboard(text)

    def click_steps_paste(self):
        text = UiUtils.paste_from_clipboard()
        if text:
            try:
                # Clipboard not having JSON data - throws.
                json_data = json.loads(text)
                if json_data:
                    obj = ScriptFramework.json_factory(script_types, json_data)
                    if obj:
                        # FIXME: This should be one function - see add_step(cls...)
                        self.framework.script.add_step(obj)
                        self.refresh_steps()
            except:
                ...

    def click_edit_reporting(self):
        # Ensure single instance
        win = WbWindow.find_window(self.root, ScriptReportingView.TAG_NAME)
        if win:
            # Bring to front
            win.lift()
        else:
            self.edit_reporting_view = ScriptReportingView(self.root, llama=self.llama,
                                                           win_id=ScriptReportingView.TAG_NAME,
                                                           settings=self.settings,
                                                           on_close_command=self.on_reporting_editor_close_handler,
                                                           report_options=self.reporting_options_custom,
                                                           test_run=self.test_run)
            self.edit_reporting_view.show()

    def on_reporting_editor_close_handler(self):
        print("Report Editor Closed")
        # Bit of a fudge - these items are 'per'-report, but we want them to be global, so just copy the custom
        # options to the full.
        self.reporting_options_full.report_path = self.reporting_options_custom.report_path
        self.reporting_options_full.dir_template = self.reporting_options_custom.dir_template

    def report_level_changed(self):
        level = self.reporting_level.checkedId()
        if level < 1:
            level = 1

        self.settings.set(self.settings.REPORTING_LEVEL, level)

        # Warn if the reporting level is 1.
        warning = ""
        style = "text"

        option = None

        if level == 1:
            warning = "Warning: No reporting selected."
            style = "label_highlight"
        elif level == 2:
            # The 'custom' path holds the edited path, so patch the (otherwise fixed) full report object.
            self.reporting_options_full.report_path = self.reporting_options_custom.report_path
            option = self.reporting_options_full
        elif level == 3:
            option = self.reporting_options_custom

        # Framework can be None at start-up
        if self.framework:
            self.framework.set_reporting_options(option)

        self.report_line_handler(warning, color_style=style)

    @staticmethod
    def _scrolling(widget):
        """ Wrap a widget in a (vertical) scroll area """
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setWidget(widget)
        return area

    def __init__(self, root, settings: GlassUiSettings or None, llama, win_id, **kwargs):
        super().__init__(root, settings=settings, llama=llama, win_id=win_id, **kwargs)

        self.framework: ScriptFramework | None = None
        self.last_step = None  # For UI updates (highlight current line during playback etc)

        self.title("Script Editor")
        self.set_size(1200, 800)

        self.test_run_form = None
        self.test_run = None  # type: TestRun or None

        # Create reporting options objects with saved output path (root)
        self.edit_reporting_view = None
        self.reporting_options_full = ReportingOptions()
        self.reporting_options_custom = ReportingOptions()
        if settings:
            report_path = settings.get(settings.REPORT_PATH, default="")
            self.reporting_options_custom.report_path = report_path
            self.reporting_options_full.report_path = report_path

        outer = QVBoxLayout(self)

        # Run frame ----------------------------------
        run_row = QHBoxLayout()
        bt_open_run = QPushButton("Configure run...")
        bt_open_run.setToolTip("Select a group of scripts to run together.")
        bt_open_run.clicked.connect(self.click_open_run)
        run_row.addWidget(bt_open_run)
        self.run_label = QLabel("A group of scripts can be selected to form a 'run'.")
        run_row.addWidget(self.run_label)
        run_row.addStretch(1)
        self.run_prev_button = QPushButton("❮")
        self.run_prev_button.setEnabled(False)
        self.run_prev_button.clicked.connect(self.click_prev_run)
        run_row.addWidget(self.run_prev_button)
        self.run_x_of_y_label = QLabel("0 of 0")
        run_row.addWidget(self.run_x_of_y_label)
        self.run_next_button = QPushButton("❯")
        self.run_next_button.setEnabled(False)
        self.run_next_button.clicked.connect(self.click_next_run)
        run_row.addWidget(self.run_next_button)
        outer.addLayout(run_row)

        run_div = QFrame()
        run_div.setFrameShape(QFrame.Shape.HLine)
        run_div.setFrameShadow(QFrame.Shadow.Sunken)
        outer.addWidget(run_div)

        # Splitter ----------------------------------
        pane = WbSplitter(Qt.Orientation.Horizontal)
        outer.addWidget(pane, 1)
        self.pane = pane

        # LEFT
        frm_1 = QWidget()
        left = QVBoxLayout(frm_1)
        left.setContentsMargins(0, 0, 0, 0)

        # FRAME: Details -----------------
        self.frm_details = QGroupBox("Script Details")
        grid = QGridLayout(self.frm_details)
        grid.setColumnStretch(1, 1)
        self.text_title = WbScrolledText(mono=False)
        self.text_title.set_fixed_lines(1)
        self.text_title.text_modified.connect(self.on_title_changed)
        self.text_description = WbScrolledText(mono=False)
        self.text_description.set_fixed_lines(5)
        self.text_description.text_modified.connect(self.on_description_changed)
        self.text_case_num = WbScrolledText(mono=False)
        self.text_case_num.set_fixed_lines(1)
        self.text_case_num.text_modified.connect(self.on_test_case_code_changed)
        self.text_case_num.setToolTip("Optional to support TestRails test results uploads, e.g. C4042073")
        grid.addWidget(QLabel("Title"), 0, 0, Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.text_title, 0, 1)
        grid.addWidget(QLabel("Description"), 1, 0, Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.text_description, 1, 1)
        grid.addWidget(QLabel("Test case #"), 2, 0, Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.text_case_num, 2, 1)
        left.addWidget(self.frm_details)

        # Monitor pane -----------------------------------------
        self.monitor_frame = QGroupBox("Monitor")
        ml = QVBoxLayout(self.monitor_frame)
        self.grid_monitors = MonitorGrid()
        self.grid_monitors.selection_changed.connect(partial(self.selection_changed, self.grid_monitors))
        self.style_grid(self.grid_monitors)
        ml.addWidget(self.grid_monitors, 1)

        row = QHBoxLayout()
        bt_delete_monitor_item = QPushButton("Delete")
        apply_style(bt_delete_monitor_item, STYLE_WARNING_BUTTON)
        bt_delete_monitor_item.clicked.connect(self.click_delete_monitor_item)
        bt_kill_monitor_item = QPushButton("Kill")
        apply_style(bt_kill_monitor_item, STYLE_WARNING_BUTTON)
        bt_kill_monitor_item.setToolTip("Kills the selected monitor thread - used for debugging purposes.")
        bt_kill_monitor_item.clicked.connect(self.click_kill_monitor_item)
        bt_add_trigger = QPushButton("Add trigger")
        bt_add_trigger.clicked.connect(self.click_add_trigger)
        bt_add_monitor = QPushButton("Add log monitor")
        bt_add_monitor.clicked.connect(self.click_add_monitor)
        row.addWidget(bt_delete_monitor_item)
        row.addWidget(bt_kill_monitor_item)
        row.addStretch(1)
        row.addWidget(bt_add_monitor)
        row.addWidget(bt_add_trigger)
        ml.addLayout(row)
        left.addWidget(self.monitor_frame, 1)

        # Steps ---------------------------------------------------
        self.steps_frame = QGroupBox("Steps")
        sl = QVBoxLayout(self.steps_frame)
        self.grid_steps = StepGrid()
        self.grid_steps.set_on_moved(self.sort_steps)
        self.style_grid(self.grid_steps)
        self.grid_steps.selection_changed.connect(partial(self.selection_changed, self.grid_steps))
        sl.addWidget(self.grid_steps, 1)

        # Add menu to steps grid
        m = self.grid_steps.get_menu()
        m.addAction("Copy", self.click_steps_copy)
        m.addAction("Paste", self.click_steps_paste)

        row = QHBoxLayout()
        self.bt_delete_step = QPushButton("Delete")
        apply_style(self.bt_delete_step, STYLE_WARNING_BUTTON)
        self.bt_delete_step.clicked.connect(self.delete_selected_step)
        row.addWidget(self.bt_delete_step)
        row.addStretch(1)

        add_step_choices = {
            "Key": partial(self.add_step, ScriptKey),
            "Launch App": partial(self.add_step, ScriptLaunchApp),
            "Loop": partial(self.add_step, ScriptLoop),
            "Label": partial(self.add_step, ScriptLabel),
            "RDK Command": partial(self.add_step, ScriptRdkCommand),
            "SSH Command": partial(self.add_step, ScriptSshCommand),
            "ADB Command": partial(self.add_step, ScriptAdbCommand),
            "Command Alias": partial(self.add_step, ScriptCommandAlias),
            "Check JSON": partial(self.add_step, ScriptCheckJsonResult),
            "Check Raw": partial(self.add_step, ScriptCheckRawResult),
            "Check Time Interval": partial(self.add_step, ScriptCheckTimeInterval),
            "Check Monitor": partial(self.add_step, ScriptCheckMonitorState),
            "Reboot Device": partial(self.add_step, ScriptReboot),
            "Flash Device": partial(self.add_step, ScriptFlash),
            "Sniff WS": partial(self.add_step, ScriptSniffWebsocket),
            "Health Check Logs": partial(self.add_step, ScriptHealthcheckLogs)
        }
        self.button_add_step_choices = ChoiceButton(prompt="Add step...", entries=add_step_choices,
                                                    button_prompt="+")
        row.addWidget(self.button_add_step_choices)
        sl.addLayout(row)

        row = QHBoxLayout()
        row.addStretch(1)
        self.bt_add_state_validator = QPushButton("Add validator")
        self.bt_add_state_validator.clicked.connect(self.click_add_validator)
        row.addWidget(self.bt_add_state_validator)
        self.bt_paste_keys = QPushButton("Paste keys")
        self.bt_paste_keys.clicked.connect(self.click_paste_key_recording)
        row.addWidget(self.bt_paste_keys)
        sl.addLayout(row)
        self.paste_update_state()
        left.addWidget(self.steps_frame, 2)

        pane.add(frm_1, 2)

        # Right split view ====================================================================
        frm_2 = QWidget()
        right = QVBoxLayout(frm_2)
        right.setContentsMargins(0, 0, 0, 0)

        self.right_tabs = QTabWidget()
        self.properties = PropertySheet()
        self.properties_results = PropertySheet()  # The PropertySheet showing the results of the selected item
        self.right_tabs.addTab(self._scrolling(self.properties), "Edit")
        self.right_tabs.addTab(self._scrolling(self.properties_results), "Results")
        right.addWidget(self.right_tabs, 1)

        # Property table - not widget
        props_table = PropertyDescriptorTable()
        self.props_table = props_table
        props_table.add_style_template("highlight", PropertyStyle(prompt_text_color="darkorange"))
        props_table.add_style_template("lowlight", PropertyStyle(prompt_text_color="gray"))
        ScriptStep.monitor_label_generator = self.generate_monitor_labels
        ScriptStep.destination_label_generator = self.generate_step_labels
        props_table.add(Result, PropertyDescriptor("error_num", read_only=True))
        props_table.add(Result, PropertyDescriptor("error_text", read_only=True))
        props_table.add(Result, PropertyDescriptor("text", read_only=True, lines=10))
        props_table.add(Result, PropertyDescriptor("format", read_only=True))

        # File buttons ----------------------------------
        row = QHBoxLayout()
        bt_new = QPushButton("New")
        bt_new.clicked.connect(self.click_new)
        bt_open = QPushButton("Open...")
        bt_open.clicked.connect(self.click_open)
        self.bt_save = QPushButton("Save")
        self.bt_save.setEnabled(False)
        self.bt_save.clicked.connect(self.click_save)
        bt_save_as = QPushButton("Save as...")
        bt_save_as.clicked.connect(self.click_save_as)
        bt_upload_script = QPushButton("Upload script to TestRails")
        bt_upload_script.clicked.connect(self.click_upload_script)
        bt_upload_results = QPushButton("Upload results to TestRails...")
        bt_upload_results.clicked.connect(self.click_upload_results_to_testrail)
        for b in (bt_new, bt_open, self.bt_save, bt_save_as, bt_upload_script):
            row.addWidget(b)
        row.addStretch(1)
        row.addWidget(bt_upload_results)
        right.addLayout(row)

        # Playback buttons ----------------------------------
        row = QHBoxLayout()
        self.bt_reset = QPushButton("Reset")
        self.bt_reset.setEnabled(False)
        self.bt_reset.clicked.connect(self.click_reset)
        self.bt_play = QPushButton("▶︎")
        self.bt_play.setDefault(True)
        self.bt_play.clicked.connect(self.click_play)
        row.addWidget(self.bt_reset)
        row.addWidget(self.bt_play)
        row.addStretch(1)
        right.addLayout(row)

        # Reporting
        self.reporting_frame = QGroupBox("Reporting")
        rg = QGridLayout(self.reporting_frame)
        level = settings.get(settings.REPORTING_LEVEL, default=1) if settings else 1
        self.reporting_level = QButtonGroup(self)
        for ident, text in ((1, "None"), (2, "Full"), (3, "Custom")):
            rd = QRadioButton(text)
            self.reporting_level.addButton(rd, ident)
            rg.addWidget(rd, ident - 1, 0)
            if ident == level:
                rd.setChecked(True)
        if self.reporting_level.checkedId() < 0:
            self.reporting_level.button(1).setChecked(True)
        self.reporting_level.idClicked.connect(lambda _id: self.report_level_changed())
        self.bt_reporting_edit = QPushButton("Edit...")
        self.bt_reporting_edit.clicked.connect(self.click_edit_reporting)
        rg.addWidget(self.bt_reporting_edit, 2, 1)
        rg.setColumnStretch(1, 1)

        self.label_reporting_status = QLabel("-")
        self.label_reporting_status.setStyleSheet("color: gray;")
        rg.addWidget(self.label_reporting_status, 3, 0, 1, 2)
        right.addWidget(self.reporting_frame)

        # IP selector
        ip_row = QHBoxLayout()
        ip_row.addStretch(1)
        ip_row.addWidget(DeviceIpSelector(frm_2, self, self.settings, self.llama))
        ip_row.addStretch(1)
        right.addLayout(ip_row)

        pane.add(frm_2, 5)

        # Force UI update
        self.report_level_changed()
