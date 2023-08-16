import os as os

from simple_settings import SimpleSettings


class GlassUiSettings(SimpleSettings):
    """
    Glass specific settings

    Defs to avoid client code understanding json structure.
    """

    OUTPUT_FORMAT = "output_format"
    IP = "ip"
    CHERRY_IMAGE_PATH = "cherry_image_path"
    LLAMA_IMAGE_PATH = "llama_image_path"
    LOGS_PATH = "logs_path"
    PROCESS_LOGS_PATH = "process_logs_path"

    def __init__(self):
        path = os.path.join(os.getcwd(), "glass_ui_settings.json")
        super().__init__(path)

        self.ip = self.get(self.IP, default="192.168.1.20")
