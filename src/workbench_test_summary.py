import json
import os
from enum import StrEnum


class TestState(StrEnum):
    """
    The state of the test run

    not_run is initial state and also covers "cancelled".
    """
    not_run = "not run"
    running = "running"
    passed = "passed"
    failed = "failed"


class WorkbenchTestSummary:
    """
    The test summary is a working file for the state of the test run. It summarises only one test
    (one execution of one script).
    """

    SUMMARY_FILE = "workbench_test_summary.json"

    def __init__(self, folder_path=None, file_path=None):
        self.state = TestState.not_run
        self.uploaded = False
        self.script_path = ""
        self.result_id = None
        self.test_case_id = None

        self.folder_path = None
        self.file_path = file_path
        if file_path:
            self.folder_path = os.path.dirname(file_path)
        else:
            self.set_folder_path(folder_path)

        self.comment = None  # The comment as it will appear in the testrails run report

        # The summary is the dictionary that is saved to the file
        self.summary = {}

        self.load()

    def set_folder_path(self, folder_path):
        self.folder_path = folder_path
        if folder_path:
            self.file_path = os.path.join(folder_path, WorkbenchTestSummary.SUMMARY_FILE)

    def set_state(self, state):
        self.state = state
        self.summary["state"] = state

    def set_uploaded(self, uploaded):
        self.uploaded = uploaded
        self.summary["uploaded"] = uploaded

    def set_result_id(self, result_id):
        self.result_id = result_id
        self.summary["result_id"] = result_id

    def set_test_case_id(self, test_case_id):
        self.test_case_id = test_case_id
        self.summary["test_case_id"] = test_case_id

    def set_script_path(self, script_path):
        self.script_path = script_path
        self.summary["script_path"] = script_path

    def set_comment(self, comment):
        self.comment = comment
        self.summary["comment"] = comment

    def save(self):
        if not self.file_path:
            raise ValueError("No file path set")

        with open(self.file_path, "w") as file:
            json.dump(self.summary, file, indent=4)

    def load(self):
        if not self.file_path:
            print("No file path set")
            return

        if not os.path.exists(self.file_path):
            print(f"File does not exist {self.file_path}")
            return

        with open(self.file_path, "r") as file:
            raw_json = file.read()
            raw_json = raw_json.strip()
            print(f"Summary JSON:\n{raw_json}")
            self.summary = json.loads(raw_json)
            self.state = self.summary.get("state", TestState.not_run)
            self.uploaded = self.summary.get("uploaded", False)
            self.script_path = self.summary.get("script_path", "")
            self.test_case_id = self.summary.get("test_case_id", None)
            self.result_id = self.summary.get("result_id", None)
            self.comment = self.summary.get("comment", None)
