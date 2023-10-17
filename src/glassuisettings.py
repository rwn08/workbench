import os as os
from tkinter import ttk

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
    LOGS_PATH = "logs_path"
    LOGS_FOLDER_NAME_LLAMA = "logs_folder_name_llama"
    LOGS_FOLDER_NAME_CHERRY = "logs_folder_name_cherry"
    PROCESS_LOGS_PATH = "process_logs_path"
    SCREEN_CAPTURE_PATH = "screen_capture_path"

    USER_CMD_PREFIX = "user_cmd_"

    STYLE_WARNING_BUTTON = "Warning.TButton"
    STYLE_TOGGLE_BUTTON = "Toggle.TButton"

    def __init__(self):
        path = os.path.join(os.getcwd(), "glass_ui_settings.json")
        super().__init__(path)

        self.ip = self.get(self.IP, default="192.168.1.20")

        # Debatable if styles are part of settings

        # Button colors - don't play well with Mac, button backgrounds doesn't work although foreground does.
        style = ttk.Style()
        style.configure("Warning.TButton", foreground="#900")
        style.configure("Toggle.TButton", foreground="#ddd")

        # Debug ONLY - highlight UI layout regions (doesn't work on Mac - but very colourful on PC).
        # style.configure("TLabelframe", background="red", foreground="blue", bordercolor="green")
        # style.configure("TFrame", background="red", foreground="blue", bordercolor="green")

        # ttk styles are pretty poorly documented, some good supplementary documentation here:
        # https://ultrapythonic.com/ttk-and-ttk-style/
        # Note: active is hover state - NOT just 'normal' which isn't a state.
        style.map(
            "Toggle.TButton", foreground=[("active", "#eee"), ("disabled", "#888")]
        )
