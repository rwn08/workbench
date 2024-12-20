from file_utils import FileSystemObject


class TestRun:
    def __init__(self):
        self.test_run_id = None
        self.test_run_name = None
        self.test_run_description = None
        self.test_run_status = None
        self.script_files = []
        self.current_script_idx = -1

        self.path = None

    def add_script_file(self, script_file):
        self.script_files.append(script_file)
        if self.current_script_idx == -1:
            self.current_script_idx = 0

    def __str__(self):
        return f"TestRun({self.test_run_id}, {self.test_run_name}, {self.test_run_description}, {self.test_run_status})"

    def __repr__(self):
        return f"TestRun({self.test_run_id}, {self.test_run_name}, {self.test_run_description}, {self.test_run_status})"

    def get_current_script(self):
        if self.current_script_idx < 0:
            return None
        return self.script_files[self.current_script_idx]

    def get_next_script(self):
        self.current_script_idx += 1
        if self.current_script_idx >= len(self.script_files):
            return None
        return self.script_files[self.current_script_idx]

    def get_previous_script(self):
        self.current_script_idx -= 1
        if self.current_script_idx < 0:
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

    def find_script(self, script: FileSystemObject):
        for s in self.script_files:
            if s.path == script.path:
                return s
        return None

    def refresh_files(self, file_objs: [FileSystemObject]):
        self.flag_all_missing()

        for file_obj in file_objs:
            script = self.find_script(file_obj)
            if script:
                script.set_present_flag(True)
            else:
                self.add_script_file(file_obj)
                file_obj.set_present_flag(True)

        self.remove_missing()
