import datetime
import json
import os.path
from time import sleep

import file_utils
import glass_commands
import monitor_websocket
from log_file_llama_utils import file_list_for_observations, observations, summerise_observations, \
    extract_telemetry_json_from_log, find_ave_and_max_telemetry_field, capture_observations, telemetry_frequency_report, \
    detect_telemetry
from script_step import ScriptStep
from process_utils import Result
from llama_device import LlamaDevice
from log_file import LogFile
from log_file_llama import LogFileLlama
from log_file_cherry import LogFileCherry
from json_utils import write_json_file
from ui.property_sheet import IDescribableProperties, PropertyDescriptorTable, PropertyDescriptor
from ui.script_reporting_options import ReportingOptions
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

    def play(self) -> Result:
        """
        Runs the command and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama
        self.result = None

        wb_temp_path = None

        reporting_options: ReportingOptions or None = None

        if self.parent and self.parent.reporting_options_delegate:
            reporting_options = self.parent.reporting_options_delegate.get_reporting_options()
            print(f"Reporting options: {reporting_options}")
            if reporting_options:
                wb_temp_path = reporting_options.report_path
            else:
                wb_temp_path = None
        try:

            while not self.result:
                # Create/clean a tmp folder
                if not wb_temp_path:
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
                llama_files = file_list_for_observations(observations, "llama")
                llama_logs_path = os.path.join(wb_temp_llama_path, "logs")
                llama_paths = [os.path.join(llama_logs_path, name) for name in llama_files]
                combined_log_llama = LogFile.combine_logs(files_list=llama_paths, log_class=LogFileLlama)

                cherry_files = file_list_for_observations(observations, "cherry")
                cherry_logs_path = os.path.join(wb_temp_cherry_path, "logs")
                cherry_paths = [os.path.join(cherry_logs_path, name) for name in cherry_files]
                combined_log_cherry = LogFile.combine_logs(files_list=cherry_paths, log_class=LogFileCherry)

                obs_llama = capture_observations(observations, combined_log_llama, target_type="llama")
                obs_cherry = capture_observations(observations, combined_log_cherry, target_type="cherry")

                obs_llama_json = summerise_observations(obs_llama)
                obs_cherry_json = summerise_observations(obs_cherry)

                json_array = extract_telemetry_json_from_log(combined_log_cherry)
                if json_array:
                    node = {}
                    ave, max = find_ave_and_max_telemetry_field(json_array, "SYS_INFO_CPU_Load_split")
                    node["Av. CPU %"] = ave
                    node["Max CPU %"] = max
                    ave, max = find_ave_and_max_telemetry_field(json_array, "SYS_INFO_GPU_Load_split")
                    node["Av. GPU %"] = ave
                    node["Max GPU %"] = max
                    ave, max = find_ave_and_max_telemetry_field(json_array, "TMP_INFO_CAMERA_TempCurrent_split")
                    node["Av. Cam Temp C"] = ave
                    ave, max = find_ave_and_max_telemetry_field(json_array, "TMP_INFO_CAMERA_TempMax_split")
                    node["Max Cam Temp C"] = max
                    ave, max = find_ave_and_max_telemetry_field(json_array, "TMP_INFO_FAN_RpmMax_split")
                    node["Max Fan RPM"] = max
                    ave, max = find_ave_and_max_telemetry_field(json_array, "PWR_INFO_USB_Power_split")
                    node["Av. USB Power W"] = ave
                    ave, max = find_ave_and_max_telemetry_field(json_array, "PWR_INFO_USB_MaxPower_split")
                    node["Max USB Power W"] = max

                    obs_cherry_json["telemetry"] = node

                telemetry_tups = detect_telemetry(combined_log_cherry)
                telemetry_json = telemetry_frequency_report(telemetry_tups, datetime.timedelta(minutes=20))
                obs_cherry_json["telemetry_frequency"] = telemetry_json

                llama_obs_path = os.path.join(wb_temp_path, "summary_llama.json")
                cherry_obs_path = os.path.join(wb_temp_path, "summary_cherry.json")

                write_json_file(obs_llama_json, llama_obs_path)
                write_json_file(obs_cherry_json, cherry_obs_path)

                # JSON to result text
                text = ""
                json_result = {"llama": obs_llama_json, "cherry": obs_cherry_json}
                text += json.dumps(json_result, indent=4)

                # FIXME: Have some failing conditions
                self.result = Result(0, text)

                print("Waiting...")
                sleep(0.2)
        except Exception as e:
            print(f"Exception: {e}")
            # Print call stack for debugging
            import traceback
            traceback.print_exc()
            if hasattr(e, '__traceback__'):
                print(f"  File: {e.__traceback__.tb_frame.f_code.co_filename}, Line: {e.__traceback__.tb_lineno}")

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
