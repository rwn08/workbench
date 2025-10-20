"""
A form to allow preset devices (name + ip) to be managed.
"""
import tkinter as tk
from tkinter import ttk

from ui.object_listbox import ScrollingObjectListBox
from ui.property_sheet import PropertySheet, PropertyItem, PropertyDescriptor
from ui.selection_state_enable_list import SelectionStateEnableList
from ui.style_utils import STYLE_TOGGLE_BUTTON, STYLE_WARNING_BUTTON, UiPalette
from ui.tk_utils import TkUtils
from ui.ui_components import WbWindow


class DevicePresetsView(WbWindow):
    TAG_NAME = "DevicePresets"

    def get_single_selection(self):
        """
        Get the (single) selected item from the list.
        None selected or multi-selection returns None.
        @return: obj
        """
        result = None
        selection = self.list_devices.get_selected()
        if len(selection) == 1:
            result = selection[0]
        return result

    def selection_changed(self, event):
        print("Presets selection changed: " + str(event))
        item = self.get_single_selection()

        if item:
            self.prop_ip.set_value(item.get("ip"))
            self.prop_name.set_value(item.get("name"))
            self.prop_relay.set_value(item.get("relay", 0))
        else:
            self.prop_ip.set_value("")
            self.prop_name.set_value("")

        self.button_enable_list.auto_update_states()

    def set_presets(self, presets):
        self.presets = presets
        self.refresh_presets()

    def refresh_presets(self):
        selected_indices = self.list_devices.curselection()

        self.list_devices.listbox.empty()

        for item in self.presets:
            name = item.get("name")
            ip = item.get("ip")
            relay = item.get("relay")

            relay_prompt = " (*relay)" if relay else ""

            entry = name + " : " + ip + relay_prompt
            self.list_devices.listbox.add_object(item, entry)

        for idx in selected_indices:
            self.list_devices.select_set(idx)

    def on_changed_property(self, prop: PropertyItem):
        item = self.get_single_selection()
        if item:
            if prop.tag == "name":
                item["name"] = prop.get_value()
            if prop.tag == "ip":
                item["ip"] = prop.get_value()
            if prop.tag == "relay":
                item["relay"] = prop.get_value()
            # It's a bit overkill to refresh the whole list for every text update can we lazy update?
            self.refresh_presets()

    def click_new(self):
        ip = self.prop_ip.get_value()
        name = self.prop_name.get_value()
        if not name:
            name = "<New>"
        self.presets.append({"ip": ip, "name": name, "relay": 0})
        self.refresh_presets()

    def click_delete(self):
        indices = self.list_devices.curselection()
        for i in reversed(indices):
            self.presets.pop(i)
        self.refresh_presets()
        self.button_enable_list.auto_update_states()

    def click_close(self):
        self.on_close()

    def on_close(self):
        print("Closing")
        if self.on_close_command:
            self.on_close_command()
        self.destroy()

    def selection_move(self, dir):
        indices = self.list_devices.curselection()
        if len(indices) == 1:
            index = indices[0]

            dest = index + dir
            if dest < 0:
                print("<End")
                return
            if dest >= self.list_devices.size():
                print("End>")
                return

            preset = self.presets[index]
            self.presets.pop(index)
            self.presets.insert(index + dir, preset)

            self.list_devices.select_clear(0, tk.END)
            self.list_devices.select_set(index + dir)

            self.refresh_presets()

    def click_move_down(self):
        self.selection_move(1)

    def click_move_up(self):
        self.selection_move(-1)

    def click_apply(self):
        print("Apply")
        if self.on_apply_command:
            indices = self.list_devices.curselection()
            if len(indices) == 1:
                self.on_apply_command(indices[0])
        else:
            print("No device preset apply handler")

    def set_import_ip(self):
        """
        The "import ip" (poorly named) is the IP that the user has edited in the main UI - which we will take, so
        they don't have re-enter
        @return:
        """

    def __init__(self, root, *, llama, win_id, on_close_command=None, on_apply_command=None, import_ip="",
                 enable_developer_commands=False, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("Device Presets")
        self.set_size(640, 300)

        self.on_close_command = on_close_command
        self.on_apply_command = on_apply_command
        self.import_ip = import_ip

        self.presets = []
        warning_style = STYLE_WARNING_BUTTON
        toggle_style = STYLE_TOGGLE_BUTTON

        pane = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        pane.pack(fill=tk.BOTH, expand=True)

        frm_left = ttk.Frame(pane)
        frm_left.pack(side=tk.LEFT, fill=tk.BOTH)
        pane.add(frm_left)

        self.list_devices = ScrollingObjectListBox(frm_left, width=30, height=6, exportselection=False,
                                                   selectmode=tk.EXTENDED)
        self.list_devices.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.list_devices.bind('<<ListboxSelect>>', self.selection_changed)

        # Example of UNICODE (16bit) char https://www.compart.com/en/unicode/U+25BC text=chr(0x25BC)
        # self.button_down = ttk.Button(frm_left, text=chr(0x25BE), command=self.click_new, width=2, style=toggle_style)

        self.button_down = ttk.Button(frm_left, text="▼", command=self.click_move_down, width=2, style=toggle_style)
        self.button_down.pack(side=tk.LEFT, padx=10)
        self.button_up = ttk.Button(frm_left, text="▲", command=self.click_move_up, width=2, style=toggle_style)
        self.button_up.pack(side=tk.RIGHT, padx=10)

        frm_right = ttk.Frame(pane)
        frm_right.pack(side=tk.RIGHT, fill=tk.X, expand=True)

        pane.add(frm_right)

        # pane.sashpos(0, self.winfo_width()/2)
        # pane.sashpos(0, 100)
        # This "works" BUT illustrates that at creation time the geometry isn't calculated - the delay is a fudge.
        # self.after(50, lambda: pane.sashpos(0, 100))

        self.frm_edit = ttk.LabelFrame(frm_right, text="Edit")
        self.frm_edit.pack(side=tk.TOP, padx=(0, 10), pady=10, fill=tk.X, expand=True)

        pal: UiPalette = TkUtils.get_default_palette()
        warning_color = pal.label_highlight

        self.properties = PropertySheet(self.frm_edit, on_changed=self.on_changed_property)
        self.prop_ip = self.properties.add_entry("IP", value=self.import_ip, tag="ip")
        self.prop_name = self.properties.add_entry("Name", value="", tag="name")

        enable_developer_commands = self.settings.get(self.settings.ENABLE_DEVELOPER_COMMAND, default=False)
        if enable_developer_commands:
            descriptor = PropertyDescriptor(attribute="",
                                            annotation="Only check this if you have installed\nan RDK relay server (unlikely).",
                                            annotation_color=warning_color)
            self.prop_relay = self.properties.add_check("Use relay", value=0, tag="relay", v_space=20,
                                                        descriptor=descriptor)

        self.properties.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.X)

        self.button_new = ttk.Button(frm_right, text="New", command=self.click_new)
        self.button_new.pack(side=tk.TOP)
        self.button_delete = ttk.Button(frm_right, text="Delete", command=self.click_delete, style=warning_style)
        self.button_delete.pack(side=tk.TOP)

        self.button_apply = ttk.Button(self, text="Apply", command=self.click_apply, style=toggle_style)
        self.button_apply.pack(side=tk.LEFT, padx=10, pady=10)
        self.button_close = ttk.Button(self, text="Close", command=self.click_close)
        self.button_close.pack(side=tk.RIGHT, padx=10, pady=10)

        self.button_enable_list = SelectionStateEnableList(self.list_devices)
        self.button_enable_list.add(self.button_delete, ">0")
        self.button_enable_list.add(self.button_apply, "=1")
        self.button_enable_list.add(self.button_down, "=1")
        self.button_enable_list.add(self.button_up, "=1")
        self.button_enable_list.auto_update_states()

        self.protocol("WM_DELETE_WINDOW", self.on_close)
