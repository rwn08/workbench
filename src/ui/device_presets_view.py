"""
A form to allow preset devices (name + ip) to be managed.
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QVBoxLayout, QHBoxLayout, QPushButton, QGroupBox, QWidget

from ui.object_listbox import ObjectListBox
from ui.property_sheet import PropertySheet, PropertyItem, PropertyDescriptor
from ui.selection_state_enable_list import SelectionStateEnableList
from ui.style_utils import STYLE_WARNING_BUTTON, UiPalette, apply_style
from ui.ui_components import WbWindow, WbSplitter
from ui.ui_utils import UiUtils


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

    def selection_changed(self):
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

        self.list_devices.blockSignals(True)
        self.list_devices.empty()

        for item in self.presets:
            name = item.get("name")
            ip = item.get("ip")
            relay = item.get("relay")

            relay_prompt = " (*relay)" if relay else ""

            entry = name + " : " + ip + relay_prompt
            self.list_devices.add_object(item, entry)

        for idx in selected_indices:
            self.list_devices.select_set(idx)
        self.list_devices.blockSignals(False)
        self.button_enable_list.auto_update_states()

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
        self.close()

    def on_close(self):
        if self.on_close_command:
            self.on_close_command()
        return True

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

            self.list_devices.select_clear()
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

    def __init__(self, root, *, llama, win_id, settings=None, on_close_command=None, on_apply_command=None,
                 import_ip="", **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, settings=settings, **kwargs)

        self.title("Device Presets")
        self.set_size(640, 300)

        self.on_close_command = on_close_command
        self.on_apply_command = on_apply_command
        self.import_ip = import_ip
        self.presets = []

        outer = QVBoxLayout(self)
        pane = WbSplitter(Qt.Orientation.Horizontal)
        outer.addWidget(pane, 1)

        # LEFT: list + move buttons
        frm_left = QWidget()
        left = QVBoxLayout(frm_left)
        self.list_devices = ObjectListBox(multi_select=True)
        left.addWidget(self.list_devices, 1)
        row = QHBoxLayout()
        self.button_down = QPushButton("▼")
        self.button_down.clicked.connect(self.click_move_down)
        self.button_up = QPushButton("▲")
        self.button_up.clicked.connect(self.click_move_up)
        row.addWidget(self.button_down)
        row.addStretch(1)
        row.addWidget(self.button_up)
        left.addLayout(row)
        pane.add(frm_left, 1)

        # RIGHT: edit
        frm_right = QWidget()
        right = QVBoxLayout(frm_right)
        frm_edit = QGroupBox("Edit")
        edit_layout = QVBoxLayout(frm_edit)

        pal: UiPalette = UiUtils.get_default_palette()
        warning_color = pal.label_highlight

        self.properties = PropertySheet(frm_edit, on_changed=self.on_changed_property)
        self.prop_ip = self.properties.add_entry("IP", value=self.import_ip, tag="ip")
        self.prop_name = self.properties.add_entry("Name", value="", tag="name")

        enable_developer_commands = self.settings.get(self.settings.ENABLE_DEVELOPER_COMMAND, default=False)
        if enable_developer_commands:
            descriptor = PropertyDescriptor(attribute="",
                                            annotation="Only check this if you have installed\nan RDK relay server (unlikely).",
                                            annotation_color=warning_color)
            self.prop_relay = self.properties.add_check("Use relay", value=0, tag="relay", v_space=20,
                                                        descriptor=descriptor)
        else:
            self.prop_relay = PropertyItem(self.properties, "Use relay")  # Detached stand-in (never shown)
        edit_layout.addWidget(self.properties)
        right.addWidget(frm_edit)

        self.button_new = QPushButton("New")
        self.button_new.clicked.connect(self.click_new)
        self.button_delete = QPushButton("Delete")
        apply_style(self.button_delete, STYLE_WARNING_BUTTON)
        self.button_delete.clicked.connect(self.click_delete)
        row = QHBoxLayout()
        row.addWidget(self.button_new)
        row.addWidget(self.button_delete)
        right.addLayout(row)
        right.addStretch(1)
        pane.add(frm_right, 1)

        row = QHBoxLayout()
        self.button_apply = QPushButton("Apply")
        self.button_apply.clicked.connect(self.click_apply)
        self.button_close = QPushButton("Close")
        self.button_close.clicked.connect(self.click_close)
        row.addWidget(self.button_apply)
        row.addStretch(1)
        row.addWidget(self.button_close)
        outer.addLayout(row)

        self.button_enable_list = SelectionStateEnableList(self.list_devices)
        self.button_enable_list.add(self.button_delete, ">0")
        self.button_enable_list.add(self.button_apply, "=1")
        self.button_enable_list.add(self.button_down, "=1")
        self.button_enable_list.add(self.button_up, "=1")
        self.button_enable_list.auto_update_states()

        self.list_devices.itemSelectionChanged.connect(self.selection_changed)
