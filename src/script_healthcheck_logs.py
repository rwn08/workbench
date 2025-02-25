import os.path
from time import sleep

import file_utils
import glass_commands
import monitor_websocket
from log_file_llama_utils import file_list_for_observations, observations, summerise_observations
from script_step import ScriptStep
from process_utils import Result
from llama_device import LlamaDevice
from log_file import LogFile
from log_file_llama import LogFileLlama
from log_file_cherry import LogFileCherry
from ui.property_sheet import IDescribableProperties, PropertyDescriptorTable, PropertyDescriptor
from ws_commands import as_ws_commands


class ScriptHealthcheckLogs(ScriptStep, IDescribableProperties):
    """
    Pull a subset of logs and perform some checks on them.
    """

    def __init__(self, check: str = "", **kwargs):
        """
        @param check: str the device to check logs
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.check = check

    def async_line_update(self, response):
        print(f"Response: {response}")
        self.result = Result(0, response)

    def play(self) -> Result:
        """
        Runs the command and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama
        self.result = None
        try:

            while not self.result:
                # Create/clean a tmp folder
                home_path = file_utils.get_user_home()
                wb_temp_path = os.path.join(home_path, "workbench")
                wb_temp_path = os.path.join(wb_temp_path, "temp")

                wb_temp_llama_path = os.path.join(wb_temp_path, "llama")
                wb_temp_cherry_path = os.path.join(wb_temp_path, "cherry")

                file_utils.ensure_folder_exists(wb_temp_llama_path, clean_folder=True)
                file_utils.ensure_folder_exists(wb_temp_cherry_path, clean_folder=True)

                # Pull logs
                result = llama.cherry_logs_copy(local_target=wb_temp_cherry_path, line_handler=self.async_line_update)
                result = llama.logs_copy(local_target=wb_temp_llama_path, line_handler=self.async_line_update)

                # Check logs
                """
                ctrlm_log.txt - 444
                """
                # files = ["messages.txt", "ctrlm_log.txt"]
                files = file_list_for_observations(observations, "llama")
                llama_logs_path = os.path.join(wb_temp_llama_path, "logs")
                paths = [os.path.join(llama_logs_path, name) for name in files]
                combined_log_llama = LogFile.combine_logs(files_list=paths, log_class=LogFileLlama)

                """
                zygote64.log - "signal 9 (Killed)"
                ServiceManagement.log - Fatal signal 6 (SIGABRT),
                AndroidRuntime.log - Process 2152 exited due to signal 9 (Killed)
                cherry/logs/crash_dump64.log - crash_dump64
                """
                # files = ["zygote64.log", "ServiceManagement.log", "AndroidRuntime.log", "crash_dump64.log",
                #          "slXConfMgrService.log"]
                files = file_list_for_observations(observations, "cherry")
                cherry_logs_path = os.path.join(wb_temp_cherry_path, "logs")
                paths = [os.path.join(cherry_logs_path, name) for name in files]
                combined_log_cherry = LogFile.combine_logs(files_list=paths, log_class=LogFileCherry)

                obs_llama = summerise_observations(observations, combined_log_llama)
                obs_cherry = summerise_observations(observations, combined_log_cherry)

                print("Waiting...")
                sleep(0.2)
        except Exception as e:
            print(f"Exception: {e}")
            self.result = Result(1, str(e))
        return self.result

    def to_value(self):
        return f"{self.check}"

    @staticmethod
    def serialise_dict():
        result = {"check": None}
        result.update(ScriptStep.serialise_dict())
        return result

    def is_valid(self):
        if self.check:
            return True
        return False

    @classmethod
    def get_check_generator(cls, prop_item):
        names = ["Llama", "Cherry", "Both"]
        return names

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("check", force_type=list, style="highlight",
                               options_generator=cls.get_check_generator, options_filter=True,
                               tip_text=""),
            PropertyDescriptor("monitor_label", hidden=True)
        ]
        property_table.add(cls, props)
