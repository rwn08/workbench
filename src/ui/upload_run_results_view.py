"""
A form to select a folder to upload test run results and monitor progress.
"""
import os
import tarfile
import tkinter as tk
from tkinter import ttk, messagebox

import archive_utils
import file_utils
from test_run import TestRun
from testrail_utils import TestRailResult, TestRailStatus, TestRailApis
from ui.path_widget import PathWidget
from ui.style_utils import STYLE_TOGGLE_BUTTON, STYLE_WARNING_BUTTON, UiPalette
from ui.tk_ui_utils import tk_set_text
from ui.tk_utils import TkUtils
from ui.ui_components import WbWindow
from ui.ui_ids import WinIds
from ui.wbscrolledtext import WbScrolledText
from workbench_test_summary import WorkbenchTestSummary, TestState


class UploadRunResultsView(WbWindow):
    TAG_NAME = WinIds.UploadRunResultsView
    # This is the same as in TestRunView - could be refactored
    SETTING_KEY = "test_scripts_path"

    def click_close(self):
        self.on_close()

    def on_close(self):
        print("Closing")
        if self.on_close_command:
            self.on_close_command()
        self.destroy()

    def click_upload(self):
        self.on_upload()

    def on_upload(self):
        print("Uploading")
        self.upload_results_to_testrail()

    def on_path_changed_handler(self, path):
        print("Path changed: " + path)
        if self.settings and UploadRunResultsView.SETTING_KEY:
            self.settings.set(UploadRunResultsView.SETTING_KEY, path)

        print("Files refreshing")
        # The checked file list doesn't refresh synchronously, so we need to wait for it to update.
        # This is a bit of a kludge.

        self.refresh()

    def refresh(self):
        path = self.path_widget.get_folder()
        self.reload_summaries(path)
        self.update_upload_counts()

    def reload_summaries(self, folder_path):
        self.test_summaries = []
        print(f"Reloading summaries from {folder_path}")

        test_results_files = file_utils.create_file_path_list(folder_path, pattern=WorkbenchTestSummary.SUMMARY_FILE)

        for results_file in test_results_files:
            test_summary = WorkbenchTestSummary(file_path=results_file)
            self.test_summaries.append(test_summary)

    def update_upload_counts(self):
        """
        Given the test summaries, update counts of pending uploads.
        @return:
        """

        file_count = len(self.test_summaries)
        pending_count = 0

        for summary_file in self.test_summaries:
            state: TestState = summary_file.state
            if TestState.has_completed(state) and not summary_file.uploaded:
                pending_count += 1

        print(f"Files: {file_count}, Pending: {pending_count}")
        tk_set_text(self.run_count_label, str(file_count))
        tk_set_text(self.run_pending_label, str(pending_count))

        pal: UiPalette = TkUtils.get_default_palette()

        highlight = pal.label_highlight
        normal = pal.control_text
        text_color = highlight if pending_count > 0 else normal
        self.pending_prompt_label.configure(foreground=text_color)
        self.run_pending_label.configure(foreground=text_color)

        self.progress_bar.configure(maximum=file_count, value=file_count - pending_count)

        return

    def upload_results_to_testrail(self):

        self.output_window.clear()

        uploaded = False
        for summary in self.test_summaries:
            logs_with_successes = self.var_include_logs_on_success.get() != 0
            keep_going = self.upload_single_result_to_testrail(summary, logs_with_successes)
            if not keep_going:
                uploaded = False
                break
            uploaded = True

        if uploaded:
            self.report_line_handler("All results uploaded.")

    def upload_single_result_to_testrail(self, test_summary: WorkbenchTestSummary, logs_with_successes: bool) -> bool:
        """
        Uploads the test results to TestRail.
        @param test_summary:
        @param logs_with_successes:
        @return: True if successful or localized failure. False if terminal (no point going on)
        """

        if test_summary.state == TestState.not_run:
            self.report_line_handler("No results found. Test in not_run state.")
            return True

        if test_summary.uploaded:
            print(f"Results already uploaded: {test_summary.file_path}")
            self.report_line_handler(f"Results already uploaded: {test_summary.file_path}.")
            return True

        test_case_id = test_summary.test_case_id

        if not test_case_id or test_case_id == -1:
            messagebox.showerror("TestRail error", "No valid test case ID set.")
            return True

        from glassuisettings import get_testrail_config_from_settings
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

        # Set additional pass/fail... states
        if test_summary.state == TestState.passed:
            result_status = TestRailStatus.Passed
        elif test_summary.state == TestState.failed:
            result_status = TestRailStatus.Failed
        else:
            # Not in a result state (not run etc)
            return True

        # Add detailed results
        comment = test_summary.comment
        test_result = TestRailResult(result_status, comment, elapsed='')

        # XXX: Capture timings too...

        result = client.add_result_for_case(test_summary.test_run_id, test_case_id, test_result)
        result_id = result.get('id')

        print(f"Uploaded: {result_id}")

        # Update the test summary with result (id)
        test_summary.set_result_id(result_id)
        test_summary.save()

        # Upload all artifacts
        folder_path = test_summary.folder_path
        test_artifacts = file_utils.create_file_path_list(folder_path, exclusion_list=WorkbenchTestSummary.SUMMARY_FILE,
                                                          recursive=False)

        # If we have cherry/llama folders and NO .tgz - we need to create one
        tgz_files = file_utils.create_file_path_list(folder_path, pattern=".tgz", recursive=False)
        if len(tgz_files) == 0:
            print("No .tgz files found. Creating one.")
            # Create the .tgz file

            tgz_file_path = os.path.join(folder_path, "cherry_logs.tgz")
            log_folder_path = os.path.join(folder_path, "cherry")
            try:
                archive_utils.make_tarfile(tgz_file_path, log_folder_path)
                test_artifacts.append(tgz_file_path)
            except (tarfile.CompressionError, Exception) as e:
                print("Failed to create .tgz file.")
                self.report_line_handler(f"Failed to create .tgz file {folder_path} {e}.")

            tgz_file_path = os.path.join(folder_path, "llama_logs.tgz")
            log_folder_path = os.path.join(folder_path, "llama")
            try:
                tgz_result = archive_utils.make_tarfile(tgz_file_path, log_folder_path)
                test_artifacts.append(tgz_file_path)
            except (tarfile.CompressionError, Exception) as e:
                print("Failed to create .tgz file.")
                self.report_line_handler(f"Failed to create .tgz file {folder_path} {e}.")

        print(f"Folder: {folder_path}")
        print(f"Artifacts: {test_artifacts}")
        if len(test_artifacts) == 0:
            print("No result artifact files found.")
            self.report_line_handler(f"No result artifact files found {folder_path}.")

        # Remove the tgz files from the list
        if result_status == TestRailStatus.Passed and not logs_with_successes:
            # Remove the tgz files from the list
            test_artifacts = [artifact for artifact in test_artifacts if not artifact.endswith(".tgz")]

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

        self.update_upload_counts()
        return True

    def report_line_handler(self, line):
        print(line)
        self.output_window.insert(tk.END, line + "\n")
        self.output_window.see(tk.END)
        self.update()

    def __init__(self, root, *, settings, win_id, on_close_command=None, import_path=None, **kwargs):
        super().__init__(root, settings=settings, win_id=win_id, **kwargs)
        """
        We can edit an existing test run or create a new one using the settings folder.
        """

        self.title("Upload Test Run Results")
        self.set_size(680, 520)
        self.minsize(560, 510)

        self.on_close_command = on_close_command
        self.import_path = import_path  # Path to import test scripts from - override the settings path

        self.test_summaries = []

        # The working path is either:
        # 1. The import path, if it exists
        # 2. The last used path, if it exists is settings
        # 3. The default path
        path = self.import_path
        if path and not os.path.exists(path):
            path = None

        if not path:
            path = settings.get(UploadRunResultsView.SETTING_KEY)
            if not path:
                path = os.path.join(os.curdir, "test_scripts")

        self.presets = []
        warning_style = STYLE_WARNING_BUTTON
        toggle_style = STYLE_TOGGLE_BUTTON

        about = ttk.Label(self,
                          text="Select the root folder for TestRails run results. Then select 'Upload' to upload the results to TestRails.",
                          wraplength=540)
        about.pack(side=tk.TOP, padx=10, pady=10, fill=tk.X, expand=False, anchor=tk.N)
        # Neat technique to make the label use the full width
        # https://stackoverflow.com/a/71599924/3193623
        about.bind('<Configure>', lambda e: about.config(wraplength=about.winfo_width()))

        self.path_widget = PathWidget(self, text="Search for uploads path", path=path,
                                      on_changed=self.on_path_changed_handler)
        self.path_widget.pack(side=tk.TOP, fill=tk.X, expand=False, padx=10, pady=10)

        # Show the test run ID
        fm = ttk.Frame(self)
        label = ttk.Label(fm, text="Test results found: ")
        label.grid(row=0, column=0, padx=0, pady=0, sticky=tk.W)
        self.run_count_label = ttk.Label(fm, text="")
        self.run_count_label.grid(row=0, column=1, padx=0, pady=0, sticky=tk.W)
        self.pending_prompt_label = ttk.Label(fm, text="Test results pending upload: ")
        self.pending_prompt_label.grid(row=1, column=0, padx=0, pady=0, sticky=tk.W)
        self.run_pending_label = ttk.Label(fm, text="")
        self.run_pending_label.grid(row=1, column=1, padx=0, pady=0, sticky=tk.W)

        fm.pack(side=tk.TOP, fill=tk.X, padx=10, expand=False, anchor=tk.N)

        self.progress_bar = ttk.Progressbar(self, orient=tk.HORIZONTAL, length=200, maximum=100, mode='determinate')
        self.progress_bar.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        self.output_window = WbScrolledText(self, width=80, height=6)
        self.output_window.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=(10, 0), pady=5)

        self.var_include_logs_on_success = tk.IntVar()
        self.checkbox_include_logs_on_success = ttk.Checkbutton(self, text="Include logs with success results",
                                                                variable=self.var_include_logs_on_success,
                                                                state=tk.NORMAL)
        self.checkbox_include_logs_on_success.pack(side=tk.TOP, padx=10, pady=(5, 0), anchor=tk.W)

        exclude = [TestRun.RUN_CONFIG_FILE]

        fm = ttk.Frame(self)
        fm.pack(side=tk.BOTTOM, padx=10, pady=(5, 10), fill=tk.X, expand=False, anchor=tk.S)
        self.button_close = ttk.Button(fm, text="Close", command=self.click_close)
        self.button_close.pack(side=tk.RIGHT, padx=10)
        self.button_ok = ttk.Button(fm, text="Upload", command=self.click_upload, style=STYLE_TOGGLE_BUTTON,
                                    default="active")
        self.button_ok.pack(side=tk.RIGHT, padx=10)

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.refresh()
