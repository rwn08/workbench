from functools import partial

from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QWidget, QGridLayout, QLabel, QLineEdit

from glassuisettings import GlassUiSettings
from ui.device_presets_view import DevicePresetsView
from ui.drop_menu_button import DropMenuButton
from ui.ui_components import WbWindow


class DeviceIpSelector(QWidget):
    """
    This is that "Glass IP: xx.xx.x.x" widget with the edit field and the drop-down menu for presets.
    """

    def __init__(self, parent, root, settings, llama):
        super().__init__(parent)

        self.root = root
        self.device_presets_view = None
        self.settings = settings
        self.llama = llama

        grid = QGridLayout(self)
        label = QLabel("Glass IP")
        f = QFont(label.font())
        f.setPointSize(16)
        label.setFont(f)
        grid.addWidget(label, 0, 0)

        mono_font = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
        mono_font.setPointSize(14)
        self.ip_entry = QLineEdit(llama.ip)
        self.ip_entry.setFont(mono_font)
        self.ip_entry.setMinimumWidth(200)
        grid.addWidget(self.ip_entry, 0, 1)
        self.ip_entry.textEdited.connect(self.key_ip)

        self.ip_name_label = QLabel("<known>")
        small = QFont(self.ip_name_label.font())
        small.setPointSize(max(8, small.pointSize() - 2))
        self.ip_name_label.setFont(small)
        grid.addWidget(self.ip_name_label, 1, 1)

        self.identify_known_ip_name(llama.ip)

        # Preset devices menu
        self.bt_pop = DropMenuButton(self, pre_open_command=self.on_devices_pre_open)
        grid.addWidget(self.bt_pop, 0, 2)

    def on_devices_pre_open(self, drop_button):
        m = drop_button.get_menu()
        m.clear()

        presets = self.get_device_presets()
        self.settings.save()
        m.addAction("Edit presets...", partial(self.show_device_presets, presets))
        m.addSeparator()

        for index, item in enumerate(presets):
            m.addAction(item.get("name") or "", partial(self.set_device_preset, index))

    def set_device_preset(self, index):
        preset = self.get_device_presets()[index]

        ip = preset.get("ip")
        name = preset.get("name")
        relay = preset.get("relay", 0) == 1

        self.ip_entry.setText(ip)
        self.ip_name_label.setText(name or "")
        self.update_relay(relay)
        self.update_ip(ip)

    def get_device_presets(self):
        presets = self.settings.get(GlassUiSettings.PRESET_DEVICES, default=[])
        return presets

    def show_device_presets(self, presets):
        # Ensure single instance
        win = WbWindow.find_window(self.root, DevicePresetsView.TAG_NAME)
        if win:
            win.lift()
        else:
            self.device_presets_view = DevicePresetsView(self.root, llama=self.llama, win_id=DevicePresetsView.TAG_NAME,
                                                         settings=self.settings,
                                                         on_apply_command=self.set_device_preset,
                                                         on_close_command=self.on_device_presets_close_handler,
                                                         import_ip=self.ip_entry.text())
            self.device_presets_view.set_presets(presets)
            self.device_presets_view.show()

    def key_ip(self, ip):
        """
        Handler for any user edit to the IP address field.
        """
        # Ordering important - first disable relay, then update IP. This IP update uses the relay state.
        self.update_relay(False)
        self.update_ip(ip)

    def update_ip(self, ip):
        self.llama.ip = ip
        self.settings.set(self.settings.IP, ip)
        self.identify_known_ip_name(ip)

    def update_relay(self, relay):
        self.llama.relay = relay

    def identify_known_ip_name(self, ip):
        """
        Sets the name of the preset device - if the IP is a known preset
        @param ip:
        @return:
        """
        relay = self.llama.relay

        name = ""
        presets = self.get_device_presets()
        for preset in presets:
            if preset.get("ip") == ip and (preset.get("relay", 0) == (1 if relay else 0)):
                name = preset.get("name")
                # name can be None
                break
        self.ip_name_label.setText(name or "")

    def on_device_presets_close_handler(self):
        print("on_device_presets_close_handler - saving")
        self.settings.save()

    # END - IP
