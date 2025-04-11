import json
import os.path

import json_utils
from dict_serialisable import DictSerialisable
from file_utils import FileSystemObject, ensure_folder_exists
from ui.iobserve import IObservable


class TestRunFile(FileSystemObject):
    """
    A container for a script file.
    But also contains the test run results.
    """

    def __init__(self, path: str):
        super().__init__(path)
        self.script_name = None
        self.script_description = None
        self.script_status = None
        print(f"Hello file: {path}")

        from workbench_test_summary import WorkbenchTestSummary
        self.test_summary: WorkbenchTestSummary = None  # The test summary for this script

    def __str__(self):
        return f"TestRunFile({self.path}, {self.script_name}, {self.script_description}, {self.script_status})"

    def __repr__(self):
        return f"TestRunFile({self.path}, {self.script_name}, {self.script_description}, {self.script_status})"


class TestRun(DictSerialisable, IObservable):
    """
    A container for a collection of script files.
    """
    RUN_CONFIG_FILE = "run_config.json"

    def __init__(self):
        IObservable.__init__(self)

        self.project_name = None
        self.project_id = None
        self.test_run_id = None
        self.test_run_name = None
        self.test_run_description = None
        self.test_run_status = None
        self.script_files: [TestRunFile] = []
        self.current_script_idx = -1

        self.path = None  # The path to the test run folder

    def add_script_file(self, script_file: FileSystemObject):
        self.script_files.append(script_file)
        if self.current_script_idx == -1:
            self.current_script_idx = 0

    def __str__(self):
        return f"TestRun({self.test_run_id}, {self.test_run_name}, {self.test_run_description}, {self.test_run_status})"

    def __repr__(self):
        return f"TestRun({self.test_run_id}, {self.test_run_name}, {self.test_run_description}, {self.test_run_status})"

    @staticmethod
    def get_runfile_path(folder_path):
        return os.path.join(folder_path, TestRun.RUN_CONFIG_FILE)

    def get_current_script(self):
        if self.current_script_idx < 0:
            return None
        return self.script_files[self.current_script_idx]

    def get_next_script(self):
        self.current_script_idx += 1
        count = len(self.script_files)
        if self.current_script_idx >= count:
            self.current_script_idx = count - 1
            return None
        return self.script_files[self.current_script_idx]

    def get_previous_script(self):
        self.current_script_idx -= 1
        if self.current_script_idx < 0:
            self.current_script_idx = 0
            return None
        return self.script_files[self.current_script_idx]

    def has_previous_script(self):
        return self.current_script_idx > 0

    def has_next_script(self):
        return self.current_script_idx < len(self.script_files) - 1

    def get_script_count(self):
        return len(self.script_files)

    def flag_all_missing(self):
        for script in self.script_files:
            script.flag_missing()

    def remove_missing(self):
        self.script_files = [script for script in self.script_files if not script.is_missing()]

    def find_script_with_matching_path(self, script: FileSystemObject):
        for s in self.script_files:
            if s.path == script.path:
                return s
        return None

    def refresh_files(self, file_objs: [FileSystemObject]):
        self.flag_all_missing()

        for file_obj in file_objs:
            script = self.find_script_with_matching_path(file_obj)
            if script:
                script.set_present_flag(True)
            else:
                self.add_script_file(file_obj)
                file_obj.set_present_flag(True)

        self.remove_missing()

    def set_folder_path(self, path):
        self.path = path

    def save(self):
        file_path = TestRun.get_runfile_path(self.path)
        json_data = self.to_json_data()
        ensure_folder_exists(self.path)
        open(file_path, "w").write(json.dumps(json_data, sort_keys=True, indent=4))

    def load(self, path):
        file_path = TestRun.get_runfile_path(path)
        if not os.path.exists(file_path):
            return

        json_data = json.loads(open(file_path, "r").read())
        self.from_json(json_data)

    def from_json(self, json_data):
        """
        {
            "class": "TestRun",
            "path": "/Users/rwn08/Downloads/demos2024/script_test2",
            "project_id": 12,
            "project_name": "Cherry",
            "script_files": [
                {
                    "class": "FileSystemObject",
                    "path": "/Users/rwn08/Downloads/demos2024/script_test2/test_script1.py"
                },
                {
                    "class": "FileSystemObject"
                    "path": "/Users/rwn08/Downloads/demos2024/script_test2/test_script2.py"
                }
            ],
            "test_run_id": 18781,
            "test_run_name": "RichW Automation2 10/01/2025",
            "test_run_status": null
        }
        @param json_data:
        @return:
        """
        self.project_name = json_data.get("project_name", None)
        self.project_id = json_data.get("project_id", None)
        self.test_run_id = json_data.get("test_run_id", None)
        self.test_run_name = json_data.get("test_run_name", None)
        self.test_run_description = json_data.get("test_run_description", None)
        self.test_run_status = json_data.get("test_run_status", None)
        self.current_script_idx = json_data.get("current_script_idx", -1)
        self.path = json_data.get("path", None)
        self.script_files = []

        file_json_list: list = json_utils.get_json_node(json_data, ["script_files"])
        if file_json_list:
            for file_json in file_json_list:
                path = json_utils.get_json_node(file_json, ["path"])
                if path:
                    obj: TestRunFile = TestRunFile(path)
                    self.add_script_file(obj)

    @staticmethod
    def serialise_dict():
        """
        Returns a dictionary of attributes with the (constructor) default attributes.
        @return:
        """
        result = {
            "project_name": None,
            "project_id": None,
            "test_run_id": "",
            "test_run_name": None,
            "test_run_description": None,
            "test_run_status": False,
            "script_files": [],
            "path": ""
        }
        return result
