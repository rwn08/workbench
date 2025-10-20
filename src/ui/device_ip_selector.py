import tkinter as tk
from copy import copy
from functools import partial
from tkinter import ttk

from glassuisettings import GlassUiSettings
from ui.device_presets_view import DevicePresetsView
from ui.drop_menu_button import DropMenuButton
from ui.tk_ui_utils import tk_set_text
from ui.ui_components import WbWindow


class DeviceIpSelector(ttk.Frame):
    """
    This is that "Glass IP: xx.xx.x.x" widget with the edit field and the drop-down menu for presets.
    """

    def __init__(self, fm, root, settings, llama, **kwargs):
        from llama_device import LlamaDevice

        super().__init__(fm, **kwargs)

        self.root = root
        self.device_presets_view = None
        self.settings = settings
        self.llama = llama
        # if not self.llama:
        #     self.llama = copy(LlamaDevice.default())
        ip_frame = self

        ttk.Label(ip_frame, text="Glass IP", font=("Arial", 16), padding=5).grid(column=0, row=0, sticky=tk.W)
        from tkinter import font

        # Can't use the builtin font aliases in tuples (e.g. inc size): TkDefaultFont, TkFixedFont
        mono_font = tk.font.nametofont("TkFixedFont").copy()
        mono_font.configure(size=14)
        self.ip_entry = ttk.Entry(ip_frame, font=mono_font)
        self.ip_entry.grid(column=1, row=0, columnspan=2)
        # ip = settings.get(settings.IP)
        ip = llama.ip
        self.ip_entry.insert(0, ip)
        # This fires AFTER the entry is updated! - just what we need.
        # All event bindings here: https://python-course.eu/tkinter/events-and-binds-in-tkinter.php
        self.ip_entry.bind("<KeyRelease>", self.key_ip)

        self.ip_name_label = ttk.Label(ip_frame, text="<known>", font="TkSmallCaptionFont")
        self.ip_name_label.grid(column=1, row=1, sticky=tk.W)

        self.identify_known_ip_name(ip)

        # Preset devices menu
        self.bt_pop = DropMenuButton(ip_frame, pre_open_command=self.on_devices_pre_open)
        self.bt_pop.grid(column=3, row=0, ipadx=0)

    def on_devices_pre_open(self, drop_button):
        m = drop_button.get_menu()

        m.delete(0, tk.END)

        presets = self.get_device_presets()
        self.settings.save()
        m.add_command(label="Edit presets...", command=partial(self.show_device_presets, presets))
        m.add_separator()

        index = 0
        for item in presets:
            m.add_command(label=item.get("name"), command=partial(self.set_device_preset, index))
            index += 1

    def set_device_preset(self, index):
        print("Preset " + str(index))
        preset = self.get_device_presets()[index]

        ip = preset.get("ip")
        name = preset.get("name")
        relay = preset.get("relay", 0) == 1

        tk_set_text(self.ip_entry, ip)
        tk_set_text(self.ip_name_label, name)
        self.update_relay(relay)
        self.update_ip(ip)

    def get_device_presets(self):
        presets = self.settings.get(GlassUiSettings.PRESET_DEVICES, default=[])
        return presets

    def show_device_presets(self, presets):
        # Ensure single instance
        win = WbWindow.find_window(self.root, DevicePresetsView.TAG_NAME)
        if win:
            # Bring to front
            win.lift()
        else:
            import_ip = self.ip_entry.get()
            self.device_presets_view = DevicePresetsView(self.root, llama=self.llama, win_id=DevicePresetsView.TAG_NAME,
                                                         settings=self.settings,
                                                         on_apply_command=self.set_device_preset,
                                                         on_close_command=self.on_device_presets_close_handler,
                                                         import_ip=import_ip)
            self.device_presets_view.set_presets(presets)

    def focus_out_ip(self, val):
        """
        Focus out only fires when something else gets keyboard focus.
        So if you change IP value and exit this doesn't trigger (see key_ip)
        """
        print('focus out - disabled')
        return

    def key_ip(self, event):
        """
        Key handler for any change to the IP address field.
        """
        ip = event.widget.get()
        print('key: ' + ip)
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
        tk_set_text(self.ip_name_label, name)

    def on_device_presets_close_handler(self):
        print("on_device_presets_close_handler - saving")
        self.settings.save()

    # END - IP
