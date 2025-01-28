import json
import os.path
import tkinter as tk
from copy import copy
from functools import partial
from pprint import pprint
from time import sleep
from tkinter import ttk, filedialog, messagebox

import file_utils
import string_utils
from dict_serialisable import DictSerialisable
from log_monitor import LogMonitor, StateTrigger
from file_utils import get_project_root, FileSystemObject
from process_utils import Result
from script_flash import ScriptFlash
from script_reboot import ScriptReboot
from testrail_utils import TestRailApis, find_project_by_name, find_run_by_name, TestRailResult, TestRailStatus
from ui.device_ip_selector import DeviceIpSelector
from ui.property_adaptor import PropertyAdaptorEntry, PropertyAdaptor, FieldDescriptor
from script_check_json_result import ScriptCheckJsonResult
from script_check_raw_result import ScriptCheckRawResult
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
from ui.edit_text import EditText
from ui.monitor_grid import MonitorGrid
from ui.object_grid import ObjectGrid
from ui.script_reporting_options import ReportingOptions
from ui.script_reporting_view import ScriptReportingView
from ui.step_grid import StepGrid
from ui.property_sheet import PropertySheet, PropertyItem, PropertyDescriptorTable, PropertyStyle, PropertyDescriptor
from ui.style_utils import STYLE_TOGGLE_BUTTON, set_buttons_enable, STYLE_WARNING_BUTTON
from test_run import TestRun
from ui.test_run_view import TestRunView
from ui.tk_ui_utils import tk_set_text, bool_to_state, set_enabled_state
from ui.tk_utils import TkUtils
from ui.tooltip import Tooltip
from ui.ui_components import WbWindow, WbPanedWindow
from ui.wbscrolledtext import WbScrolledText
from workbench_test_summary import WorkbenchTestSummary, TestState
from worker_thread import WorkerState


# TODO: Sub-class paned window - to make split visible. The ttk style is not working with Mac 'aqua' theme.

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
        if open_script_path:
            editor.open_run_config_view(open_script_path)

    @staticmethod
    def open_script_window(root, settings, llama, editor_window: "ScriptView" = None):
        files = [('Scripts', '*.json'),
                 ('All Files', '*.*')]
        file_path = tk.filedialog.askopenfilename(filetypes=files)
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

    def selection_changed(self, event: tk.Event):
        """
        Called when the selection changes in the either step or monitor grids.
        @param event:
        """
        grid: ObjectGrid = event.widget
        # print("rpc selection changed: " + str(event))
        selection = grid.get_selected_objects()

        if len(selection) == 1:
            item: DictSerialisable = selection[0]

            raw_fields = item.serialise_dict()
            fields = []
            for key, value in raw_fields.items():
                fields.append((key, key))
            self.properties.empty()
            adaptor = PropertyAdaptor(item, self.properties, fields, descriptor_table=self.props_table)
            adaptor.bind()
            self.properties.set_on_changed(partial(self.object_updated, grid=grid))
            self.update_idletasks()  # This fixes the property sheet NOT updating until pointer hover leaves this widget. Phew!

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

                    self.update_idletasks()  # This fixes the property sheet NOT updating until pointer hover leaves this widget. Phew!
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

        self.bt_save.config(state=bool_to_state(self.framework.has_path()))
        self.update_title()

    def update_title(self):
        title = "Script Editor"
        path = self.framework.json_path
        if path:
            file = os.path.basename(path)
            title += " [" + file + "]"
        self.winfo_toplevel().title(title)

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
            self.grid_steps.delete(iid)
            self.framework.script.steps.remove(obj)

    def click_delete_monitor_item(self):
        selected = self.grid_monitors.selection()
        for iid in selected:
            obj = self.grid_monitors.get_object(iid)
            if type(obj) is LogMonitor:
                self.framework.monitors.remove(obj)
            elif type(obj) is StateTrigger:
                monitor_iid = self.grid_monitors.parent(iid)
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
            messagebox.showwarning("Nothing to do", "No monitor selected.")
            return

        iid = iids[0]
        obj = self.grid_monitors.get_object(iid)
        monitor: LogMonitor or None = None
        if type(obj) is LogMonitor:
            print("Monitor")
            monitor = obj
        elif type(obj) is StateTrigger:
            print("Trigger")
            p_iid = self.grid_monitors.parent(iid)
            monitor = self.grid_monitors.get_object(p_iid)

        if monitor:
            monitor_iid = self.grid_monitors.find_object_id(monitor)
            trigger = StateTrigger()
            monitor.add_state_trigger(trigger)
            self.grid_monitors.add_trigger(monitor_iid, monitor, trigger)

    def click_add_validator(self):
        iids = self.grid_steps.selection()
        if len(iids) == 0:
            messagebox.showwarning("Nothing to do", "No step selected.")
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
            p_iid = self.grid_steps.parent(iid)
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
        file_path = filedialog.asksaveasfilename(initialdir=dir_path, initialfile=name, defaultextension='.json')
        # Cancel produced '' path - which is False, but not None
        if not file_path:
            return None

        self.framework.save_as(file_path)
        # Side-effect - enable the "save" button
        self.bt_save.config(state=bool_to_state(self.framework.has_path()))
        self.update_title()

    def open_run_config_view(self, open_script_path=None):
        self.test_run_form = TestRunView(self.root, settings=self.settings, win_id=TestRunView.TAG_NAME,
                                         test_run=self.test_run,
                                         on_apply_command=self.on_run_selected, import_path=open_script_path)
        print("Opening TestRunView - lifting")
        # Lift the window to the top.
        # Crudely, we do this after a delay - if this is called from the TestRailConfig this window takes longer to
        # layout/paint, so we get the wrong window z-order.
        self.test_run_form.after(250, self.test_run_form.lift)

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
            messagebox.showerror("TestRail error", "No valid test case ID set.")
            return

        # We need to save the file first to ensure the file is current.
        # FIXME: Should we save to a tmp file (enforcing filename)?
        self.click_save()

        from ui.testrail_config_view import get_testrail_config_from_settings
        url, user, key = get_testrail_config_from_settings(self.settings)

        client = TestRailApis(url, user, key)

        accessible = client.is_accessible()
        print(f"Accessible: {accessible}")
        access_error = client.access_error

        if not accessible:
            messagebox.showerror("TestRail access error",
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
            answer = messagebox.askokcancel("Script already uploaded",
                                            "Script already uploaded to TestRail.\nDo you want to update it?")
            if not answer:
                return

        # Upload script
        result = client.add_attachment_for_case(test_case_id, script_path)
        print(f"Uploaded: {result}")

        if attachment_id:
            # Delete the legacy script
            result = client.delete_attachment(attachment_id)
            print(f"Updated: {result}")

        messagebox.showinfo("Script uploaded", "Script uploaded to TestRail.")

    def click_upload_results_to_testrail(self):
        run = self.test_run

        if not run:
            messagebox.showerror("No test run", "No test run object created when returning from TestRunView.")
            return

        run_folder = run.path
        print(f"Run folder: {run_folder}")

        test_results_files = file_utils.create_file_path_list(run_folder, pattern=WorkbenchTestSummary.SUMMARY_FILE)
        if len(test_results_files) == 0:
            messagebox.showerror("No results", "No results files found.")
            return

        uploaded = False
        for results_file in test_results_files:
            keep_going = self.upload_results_to_testrail(results_file)
            if not keep_going:
                uploaded = False
                break
            uploaded = True

        if uploaded:
            messagebox.showinfo("Results uploaded", "Results uploaded to TestRail.")

    def upload_results_to_testrail(self, results_file_path) -> bool:
        """
        Uploads the test results to TestRail.
        @param results_file_path: The results file to upload.
        @return: True if successful or localized failure. False if terminal (no point going on)
        """

        # Bit of a hack - reload the results_file_path
        test_summary = WorkbenchTestSummary(file_path=results_file_path)
        if test_summary.state == TestState.not_run:
            self.report_line_handler("No results found. Test in not_run state.")
            return True

        if test_summary.uploaded:
            print(f"Results already uploaded: {results_file_path}")

        test_case_id = test_summary.test_case_id

        if not test_case_id or test_case_id == -1:
            messagebox.showerror("TestRail error", "No valid test case ID set.")
            return True

        from ui.testrail_config_view import get_testrail_config_from_settings
        url, user, key = get_testrail_config_from_settings(self.settings)

        client = TestRailApis(url, user, key)

        accessible = client.is_accessible()
        print(f"Accessible: {accessible}")
        access_error = client.access_error

        if not accessible:
            messagebox.showerror("TestRail access error",
                                 "Can't reach Testrail. You may need to confirm network/VPN access.\n\n" + str(
                                     access_error))
            return False

        # XXX: Do we have a test run????

        # Upload results
        run = self.test_run
        if not run:
            messagebox.showerror("No test run", "No test run object created. Try 'Configure run...'")
            return False

        # Set additional pass/fail... states
        comment = ""
        if test_summary.state == TestState.passed:
            result_status = TestRailStatus.Passed
            comment = "Test passed"
        elif test_summary.state == TestState.failed:
            result_status = TestRailStatus.Failed
            comment = "Test failed"
        else:
            # Not in a result state (not run etc)
            return True

        # XXX: Add detailed results

        test_result = TestRailResult(result_status, comment, elapsed='')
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

        comment = test_summary.comment
        test_result.set_comment(comment)

        # XXX: Capture timings too...

        self.junk_create_custom_steps(test_result)

        result = client.add_result_for_case(run.test_run_id, test_case_id, test_result)
        result_id = result.get('id')

        print(f"Uploaded: {result_id}")

        # Update the test summary with result (id)
        test_summary.set_result_id(result_id)
        test_summary.save()

        # Upload all artifacts
        folder_path = test_summary.folder_path
        test_artifacts = file_utils.create_file_path_list(folder_path, exclusion_list=WorkbenchTestSummary.SUMMARY_FILE)

        print(f"Folder: {folder_path}")
        print(f"Artifacts: {test_artifacts}")
        if len(test_artifacts) == 0:
            print("No result artifact files found.")
            self.report_line_handler(f"No result artifact files found {folder_path}.")

        for artifact_path in test_artifacts:
            print(f"Uploading artifact: {result_id} {artifact_path}")
            try:
                result = client.add_attachment_for_result(result_id, artifact_path)
                print(f"Uploaded: {result}")
                self.report_line_handler(f"Uploaded: {artifact_path}")
            except Exception as e:
                print(f"Upload failed: {e}")
                answer = messagebox.askyesno("Upload failed", f"Upload failed: {e}\n\nContinue with other artifacts?")
                return answer

        # Update the test summary
        test_summary.set_uploaded(True)
        test_summary.save()
        self.report_line_handler(f"Result id:{result_id} uploaded to TestRail.")

        return True

    def junk_create_custom_steps(self, test_result):
        """
        Create some custom steps for the test result. This is TEST CODE and needs the steps to have been created in
        TestRail.
        @param test_result:
        @return:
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
            messagebox.showerror("No test run", "No test run object created when returning from TestRunView.")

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

    def on_focus_handler(self, event):
        # print("Focus" + str(event))
        self.paste_update_state()

    def paste_update_state(self):
        text = TkUtils.paste_from_clipboard()
        clip_contents_good = (text.find("ScriptKey") != -1)
        set_enabled_state(self.bt_paste_keys, clip_contents_good)

    def click_paste_key_recording(self):
        """
        script.add_step(ScriptKey("HOME", delay_ms=1365))
        script.add_step(ScriptKey("VOLPLUS", delay_ms=2149))
        script.add_step(ScriptKey("VOLPLUS", delay_ms=774))
        script.add_step(ScriptKey("VOLPLUS", delay_ms=689))
        """
        text = TkUtils.paste_from_clipboard()
        lines = text.splitlines()
        for line in lines:
            key = string_utils.extract_between(line, 'ScriptKey("', '"')
            delay_text = string_utils.extract_between(line, 'delay_ms=', '))')
            if key and delay_text:
                try:
                    delay = int(delay_text)
                    self.add_step(ScriptKey, key, delay_ms=delay)
                except ValueError:
                    messagebox.showerror("Problem with clipboard contents - sorry")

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
        self.framework.set_on_step_result_callback(self.on_step_result_handler)
        self.framework.set_on_pre_step_callback(self.on_step_handler)
        self.framework.set_on_finished_callback(self.update_playback_thread_finished)
        self.framework.set_on_hit_callback(self.on_hit_handler)
        self.framework.set_on_hit_reset_callback(self.on_reset_hit_handler)
        self.framework.set_on_validator_callback(self.on_validator_handler)
        self.framework.set_on_validator_reset_callback(self.on_reset_validator_handler)
        self.framework.set_on_heartbeat_callback(self.on_heartbeat_handler)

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
        self.framework.post_run_report(self.report_line_handler)

        # XXX: If we are in a run - step through to the next test.
        if self.test_run:
            next_script = self.test_run.get_next_script()
            if next_script:
                self.open_and_set_script(next_script.path)
                self.refresh_run_arrows()

                self.click_play()

    def report_line_handler(self, text, color_style="text"):
        color = TkUtils.default_palette_text_to_color(color_style)
        self.label_reporting_status.configure(foreground=color)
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

    def play_state_to_prompt(self):
        state = self.framework.script.state
        prompt = "-"
        if state == WorkerState.RUNNING:
            prompt = "Pause"
        elif state == WorkerState.PAUSED or state == WorkerState.FINISHED:
            prompt = "▶︎"
        return prompt

    def on_title_changed(self, event):
        text = event.widget.get_text()
        self.framework.title = text
        print(text)

    def on_description_changed(self, event):
        text = event.widget.get_text()
        self.framework.description = text
        print(text)

    def on_test_case_code_changed(self, event):
        text = event.widget.get_text()
        self.framework.test_case_code = text
        print(text)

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
            TkUtils.copy_to_clipboard(text)

    def click_steps_paste(self):
        text = TkUtils.paste_from_clipboard()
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

    def on_reporting_editor_close_handler(self):
        print("Report Editor Closed")
        # Bit of a fudge - these items are 'per'-report, but we want them to be global, so just copy the custom
        # options to the full.
        self.reporting_options_full.report_path = self.reporting_options_custom.report_path
        self.reporting_options_full.dir_template = self.reporting_options_custom.dir_template

    def report_level_changed(self):
        level = self.reporting_level.get()
        print(f"Level {level}")

        if level == 1:
            self.framework.set_reporting_options(None)
        elif level == 2:
            # The 'custom' path holds the edited path, so patch the (otherwise fixed) full report object.
            self.reporting_options_full.report_path = self.reporting_options_custom.report_path
            self.framework.set_reporting_options(self.reporting_options_full)
        elif level == 3:
            self.framework.set_reporting_options(self.reporting_options_custom)

    def __init__(self, root, settings, llama, win_id, **kwargs):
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
        report_path = ""
        if settings:
            report_path = settings.get(settings.REPORT_PATH, default="")
            self.reporting_options_custom.report_path = report_path
            self.reporting_options_full.report_path = report_path

        button_style = STYLE_TOGGLE_BUTTON
        warning_style = STYLE_WARNING_BUTTON

        # Run frame ----------------------------------
        self.run_frame = ttk.Frame(self, padding=(10, 5, 10, 5), style="TFrame")
        self.run_frame.pack(side=tk.TOP, fill=tk.X)
        fm = self.run_frame

        self.run_label = ttk.Label(fm, text="A group of scripts can be selected to form a 'run'.")
        bt_open_run = ttk.Button(fm, text="Configure run...", command=self.click_open_run)
        Tooltip(bt_open_run, text="Select a group of scripts to run together.")
        bt_open_run.pack(side=tk.LEFT, padx=(0, 0), anchor=tk.W)
        self.run_label.pack(side=tk.LEFT, padx=(10, 5))
        self.run_prev_button = ttk.Button(fm, text="❮", command=self.click_prev_run, state=tk.DISABLED,
                                          style=button_style)
        self.run_next_button = ttk.Button(fm, text="❯", command=self.click_next_run, state=tk.DISABLED,
                                          style=button_style)
        self.run_x_of_y_label = ttk.Label(fm, text="0 of 0")
        self.run_next_button.pack(side=tk.RIGHT, padx=(0, 0))
        self.run_x_of_y_label.pack(side=tk.RIGHT, padx=(0, 5))
        self.run_prev_button.pack(side=tk.RIGHT, padx=(0, 5))

        run_div = ttk.Separator(self, orient=tk.HORIZONTAL)
        run_div.pack(side=tk.TOP, fill=tk.X, pady=(0, 10))

        # Paned window ----------------------------------
        pane = WbPanedWindow(self, orient=tk.HORIZONTAL)
        pane.pack(fill=tk.BOTH, expand=True)
        self.pane = pane

        # LEFT
        frm_1 = ttk.Frame(pane)
        frm_1.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        pane.add(frm_1, weight=2)

        fm = frm_1

        # FRAME: Details -----------------
        self.frm_details = ttk.LabelFrame(fm, text="Script Details", padding=10)
        self.frm_details.pack(side=tk.TOP, padx=(10, 10), pady=(5, 10), fill=tk.BOTH)

        fm = self.frm_details
        fm.columnconfigure(0, pad=4)
        fm.columnconfigure(1, weight=1)
        self.label_title_prompt = ttk.Label(fm, text="Title")
        self.text_title = EditText(fm, height=1)
        self.text_title.bind("<<TextModified>>", self.on_title_changed)
        self.label_description_prompt = ttk.Label(fm, text="Description")
        self.text_description = WbScrolledText(fm, height=5)
        self.text_description.bind("<<TextModified>>", self.on_description_changed)

        self.label_case_num_prompt = ttk.Label(fm, text="Test case #")
        self.text_case_num = WbScrolledText(fm, height=1)
        self.text_case_num.bind("<<TextModified>>", self.on_test_case_code_changed)
        Tooltip(self.text_case_num, text="Optional to support TestRails test results uploads, e.g. C4042073")

        # Layout ---
        self.label_title_prompt.grid(column=0, row=0, sticky=tk.W)
        self.text_title.grid(column=1, row=0, sticky=tk.NSEW)
        self.label_description_prompt.grid(column=0, row=1, sticky=tk.NW)
        self.text_description.grid(column=1, row=1, sticky=tk.NSEW)
        self.label_case_num_prompt.grid(column=0, row=2, sticky=tk.NW)
        self.text_case_num.grid(column=1, row=2, sticky=tk.NSEW)

        # Monitor pane -----------------------------------------

        fm = frm_1

        self.monitor_frame = ttk.LabelFrame(fm, text="Monitor", padding=10)
        self.monitor_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)

        fm = self.monitor_frame
        self.grid_monitors = MonitorGrid(fm, selectmode=tk.NONE, height=4)
        self.grid_monitors.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.grid_monitors.bind('<<TreeviewSelect>>', self.selection_changed)
        self.style_grid(self.grid_monitors)

        # Add monitor/trigger buttons ----------------------------------
        self.monitor_controls_frame = ttk.Frame(fm)
        self.monitor_controls_frame.pack(side=tk.TOP, fill=tk.X, pady=(5, 0))
        fm = self.monitor_controls_frame

        bt_delete_monitor_item = ttk.Button(fm, text="Delete", command=self.click_delete_monitor_item,
                                            style=warning_style)
        bt_kill_monitor_item = ttk.Button(fm, text="Kill", command=self.click_kill_monitor_item,
                                          style=warning_style)
        Tooltip(bt_kill_monitor_item, text="Kills the selected monitor thread - used for debugging purposes.")

        bt_add_trigger = ttk.Button(fm, text="Add trigger", command=self.click_add_trigger)
        bt_add_monitor = ttk.Button(fm, text="Add log monitor", command=self.click_add_monitor)

        bt_delete_monitor_item.pack(side=tk.LEFT, padx=(0, 5))
        bt_kill_monitor_item.pack(side=tk.LEFT, padx=(0, 5))
        bt_add_trigger.pack(side=tk.RIGHT, padx=(0, 5))
        bt_add_monitor.pack(side=tk.RIGHT, padx=(0, 5))

        fm = frm_1

        self.steps_frame = ttk.LabelFrame(fm, text="Steps", padding=10)
        self.steps_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)

        fm = self.steps_frame
        self.grid_steps = StepGrid(fm, selectmode=tk.NONE, height=6)

        grid = self.grid_steps
        grid.set_on_moved(self.sort_steps)
        self.style_grid(grid)
        self.grid_steps.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 5))
        self.grid_steps.bind('<<TreeviewSelect>>', self.selection_changed)

        # Add menu to steps grid
        m = grid.get_menu()
        m.add_command(label="Copy", command=self.click_steps_copy)
        m.add_command(label="Paste", command=self.click_steps_paste)

        # Steps controls frame ----------------------------------------------------------------
        frm_steps_buttons = ttk.Frame(fm)
        frm_steps_buttons.pack(side=tk.TOP, fill=tk.X)
        fm = frm_steps_buttons

        self.bt_delete_step = ttk.Button(fm, text="Delete", style=warning_style, command=self.delete_selected_step)
        self.bt_delete_step.pack(side=tk.LEFT)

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
            "Reboot Device": partial(self.add_step, ScriptReboot),
            "Flash Device": partial(self.add_step, ScriptFlash)
        }
        self.button_add_step_choices = ChoiceButton(fm, prompt="Add step...", entries=add_step_choices,
                                                    button_prompt="+")
        self.button_add_step_choices.pack(side=tk.RIGHT)

        frm_steps_buttons2 = ttk.Frame(self.steps_frame)
        frm_steps_buttons2.pack(side=tk.TOP, fill=tk.X, pady=(5, 0))
        fm = frm_steps_buttons2

        self.bt_paste_keys = ttk.Button(fm, text="Paste keys", style=button_style,
                                        command=self.click_paste_key_recording)
        self.bt_paste_keys.pack(side=tk.RIGHT, padx=(10, 0))
        self.paste_update_state()

        self.bt_add_state_validator = ttk.Button(fm, text="Add validator", style=button_style,
                                                 command=self.click_add_validator)
        self.bt_add_state_validator.pack(side=tk.RIGHT, padx=(10, 5))

        # Right split view ====================================================================
        frm_2 = ttk.Frame(pane, relief="raised", borderwidth=0, padding=(0, 0, 10, 0))
        frm_2.pack(side=tk.TOP)
        pane.add(frm_2, weight=5)

        fm = frm_2

        # DIVIDER =========
        # s = ttk.Separator(fm, orient=tk.VERTICAL)
        # s.pack(side=tk.LEFT, fill=tk.Y)
        s = tk.Frame(fm, bg="#202020", width=1, bd=0)
        s.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10), pady=(60, 60))

        # Tabbed view
        self.right_tabs = ttk.Notebook(fm, padding=10)
        tabs = self.right_tabs

        fm_edit = ttk.Frame(fm)
        fm_results = ttk.Frame(fm)
        tabs.add(fm_edit, text="Edit")
        tabs.add(fm_results, text="Results")
        tabs.pack(side=tk.TOP, fill=tk.BOTH)

        fm = fm_edit
        self.properties = PropertySheet(fm)
        self.properties.pack(side=tk.TOP, fill=tk.BOTH)

        # Property table - not widget
        props_table = PropertyDescriptorTable()
        self.props_table = props_table
        props_table.add_style_template("highlight", PropertyStyle(prompt_text_color="darkorange"))
        props_table.add_style_template("lowlight", PropertyStyle(prompt_text_color="gray"))
        ScriptStep.monitor_label_generator = self.generate_monitor_labels
        ScriptStep.destination_label_generator = self.generate_step_labels
        props_table.add(Result, PropertyDescriptor("error_num", read_only=True))
        props_table.add(Result, PropertyDescriptor("error_text", read_only=True))
        props_table.add(Result, PropertyDescriptor("text", read_only=True, lines=5))
        props_table.add(Result, PropertyDescriptor("format", read_only=True))

        fm = fm_results
        self.properties_results = PropertySheet(fm)  # The PropertySheet showing the results of the selected item
        self.properties_results.pack(side=tk.TOP, fill=tk.BOTH)

        # File buttons ----------------------------------
        self.file_frame = ttk.Frame(self, padding=10)
        self.file_frame.pack(side=tk.TOP, fill=tk.X)
        fm = self.file_frame

        self.bt_save = ttk.Button(fm, text="Save", command=self.click_save, state=tk.DISABLED, style=button_style)
        bt_save_as = ttk.Button(fm, text="Save as...", command=self.click_save_as)
        bt_open = ttk.Button(fm, text="Open...", command=self.click_open)
        bt_new = ttk.Button(fm, text="New", command=self.click_new)

        bt_upload_script = ttk.Button(fm, text="Upload script to TestRails", command=self.click_upload_script)
        # XXX: Change button___________
        bt_upload_results = ttk.Button(fm, text="Upload results to TestRails...",
                                       command=self.click_upload_results_to_testrail)

        bt_new.pack(side=tk.LEFT, padx=(0, 5))
        bt_open.pack(side=tk.LEFT, padx=(0, 5))
        self.bt_save.pack(side=tk.LEFT, padx=(0, 5))
        bt_save_as.pack(side=tk.LEFT)
        bt_upload_script.pack(side=tk.LEFT, padx=(10, 0))
        bt_upload_results.pack(side=tk.RIGHT, padx=(10, 0))

        # Playback buttons ----------------------------------
        fm = frm_2

        self.playback_frame = ttk.Frame(fm, padding=(0, 20, 0, 10))
        self.playback_frame.pack(side=tk.BOTTOM, fill=tk.X)
        fm = self.playback_frame

        self.bt_reset = ttk.Button(fm, text="Reset", command=self.click_reset, state=tk.DISABLED, style=button_style)
        self.bt_play = ttk.Button(fm, text="▶︎", command=self.click_play, style=button_style, default="active")

        self.bt_reset.pack(side=tk.LEFT, padx=(0, 5))
        self.bt_play.pack(side=tk.LEFT, padx=(0, 5))

        # Reporting
        fm = frm_2

        self.reporting_frame = ttk.LabelFrame(fm, text="Reporting", padding=10)
        self.reporting_frame.pack(side=tk.BOTTOM, fill=tk.X)

        fm = self.reporting_frame
        self.reporting_level = tk.IntVar()
        rd_none = ttk.Radiobutton(fm, text="None", variable=self.reporting_level, value=1,
                                  command=self.report_level_changed)
        rd_full = ttk.Radiobutton(fm, text="Full", variable=self.reporting_level, value=2,
                                  command=self.report_level_changed)
        rd_custom = ttk.Radiobutton(fm, text="Custom", variable=self.reporting_level, value=3,
                                    command=self.report_level_changed)
        self.bt_reporting_edit = ttk.Button(fm, text="Edit...", command=self.click_edit_reporting, style=button_style)
        rd_none.grid(column=0, row=0, sticky=tk.EW, pady=(0, 6))
        rd_full.grid(column=0, row=1, sticky=tk.EW)
        rd_custom.grid(column=0, row=2, sticky=tk.EW, pady=(6, 0))
        self.bt_reporting_edit.grid(column=1, row=2, sticky=tk.E, padx=0)
        self.reporting_frame.columnconfigure(index=1, weight=2)
        self.reporting_level.set(1)

        self.label_reporting_status = ttk.Label(fm, text="-", foreground="gray")
        self.label_reporting_status.grid(column=0, row=3, columnspan=2, sticky=tk.W, pady=(8, 0))

        # IP selector
        fm = frm_2

        ip_frame = DeviceIpSelector(fm, root, self.settings, self.llama)
        ip_frame.pack(side=tk.BOTTOM, padx=10, pady=10)

        # Refresh 'paste' on focus (mouse hover)
        self.bind("<FocusIn>", self.on_focus_handler)
