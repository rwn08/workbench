import os as os

import file_utils
from simple_settings import SimpleSettings


class GlassUiSettings(SimpleSettings):
    """
    Glass specific settings

    Defs to avoid client code understanding json structure.

    Settings need creating after tk initialisation - the styles require tk styles DB.
    """

    OUTPUT_FORMAT = "output_format"
    IP = "ip"
    CHERRY_IMAGE_PATH = "cherry_image_path"
    LLAMA_IMAGE_PATH = "llama_image_path"
    RCU_IMAGE_PATH = "rcu_image_path"
    LOGS_PATH = "logs_path"
    LOGS_FOLDER_NAME_LLAMA = "logs_folder_name_llama"
    LOGS_FOLDER_NAME_CHERRY = "logs_folder_name_cherry"
    PROCESS_LOGS_PATH = "process_logs_path"
    SCREEN_CAPTURE_PATH = "screen_capture_path"

    PRESET_DEVICES = "preset_devices"

    USER_CMD_PREFIX = "user_cmd_"

    REPORT_PATH = "report_path"
    REPORTING_LEVEL = "reporting_level"

    TESTRAIL_URL = "testrail_url"
    TESTRAIL_USER = "testrail_user"
    TESTRAIL_KEY = "testrail_key"

    TESTRAIL_PROJECT = "testrail_project"
    TESTRAIL_PROJECT_ID = "testrail_project_id"
    TESTRAIL_RUN = "testrail_run"
    TESTRAIL_RUN_ID = "testrail_run_id"

    TESTRAIL_SCRIPTS_DOWNLOAD_PATH = "testrail_scripts_download_path"

    ROBOT_OUTPUT_FILE_RENAME = "robot_output_file_rename"
    ROBOT_OUTPUT_PATH = "robot_output_file_path"
    ROBOT_SCRIPTS_PATH = "robot_scripts_folder_path"
    ROBOT_LIBS_PATH = "robot_libs_folder_path"
    ROBOT_COMMAND_TEMPLATE = "robot_command_template"

    ENABLE_DEVELOPER_COMMAND = "developer_commands_enabled"

    default = None

    @classmethod
    def get_default(cls) -> "GlassUiSettings" or None:
        """
        Follows the iOS/Swift pattern of resource locator for a default instance (first created).
        """
        if not cls.default:
            cls.default = GlassUiSettings()

        return GlassUiSettings.default

    def __init__(self):
        path = os.path.join(file_utils.get_project_root(), "src")
        path = os.path.join(path, "glass_ui_settings.json")

        super().__init__(path)
        self.ip = self.get(self.IP, default="192.168.1.20")

        if not GlassUiSettings.default:
            GlassUiSettings.default = self


def get_testrail_config_from_settings(settings: GlassUiSettings):
    """
    Utility to get the TestRail configuration from the settings.
    @param settings:
    @return: tuple of url, user, key
    """
    url = settings.get(GlassUiSettings.TESTRAIL_URL, "https://testrail.slb.sky/")
    user = settings.get(GlassUiSettings.TESTRAIL_USER, "")
    key = settings.get_decoded(GlassUiSettings.TESTRAIL_KEY, "")
    return url, user, key


def populate_missing_testrails_params(url, user, key) -> (str, str, str):
    """
    Populates missing TestRails parameters from glass_UI_settings.json.
    """
    settings = GlassUiSettings.get_default()
    if not settings:
        print("Error: GlassUiSettings not found. Please ensure the settings file exists.")
        return url, user, key
    url1, user1, key1 = get_testrail_config_from_settings(settings)
    if not url:
        url = url1
    if not user:
        user = user1
    if not key:
        key = key1
    return url, user, key
