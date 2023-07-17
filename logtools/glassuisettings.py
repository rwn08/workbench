import os as os

from logtools.simple_settings import SimpleSettings


class GlassUiSettings(SimpleSettings):
    """
    Glass specific settings

    Mostly wrapper functions to avoid client code understanding json structure.
    """

    def __init__(self):
        path = os.path.join(os.getcwd(), "glass_ui_settings.json")
        super().__init__(path)

        self.ip = self.get('ip', "192.168.1.20")

    def set_ip(self, ip):
        self.set("ip", ip)

    def get_ip(self):
        return self.get("ip")

    def set_output_format(self, output_format):
        self.set("output_format", output_format)

    def get_output_format(self):
        return self.get("output_format")
