import tkinter as tk
from datetime import datetime, timezone
from functools import partial
from tkinter import ttk

import glass_commands as glass
import string_utils
from glassuisettings import GlassUiSettings
from json_utils import get_json_node
from .commands_frame import CommandsFrame
# from glass_ui import llama
# from ui.commands_frame import CommandsFrame
from .output_frame import OutputFrame
from .video_frame import VideoFrame


class DeviceFrame(ttk.Frame):

    def click_glass_version(self):
        """
        Dump the /opt/logs/version.txt file
        """
        print("Glass version")
        result = self.llama.run_glass_command_by_alias("GlassVersion")
        self.output_frame.set_text(result.get_text(), is_json=False)

    @staticmethod
    def string_to_json(text):
        """
        Sanitise text to extract blob of JSON (everything before opening '{' is ignored).
        """
        left_curl = text.find('{')
        body = text[left_curl:]
        from json import loads
        j = loads(body)
        return j

    def click_summary(self):
        print("Summary")
        result = []

        info = self.llama.run_glass_command_by_alias("ASInformation")
        info_text = info.get_text()
        if info_text:
            try:
                j_info = self.string_to_json(info_text)

                device_mac = self.llama.run_glass_command_by_alias("deviceMAC")
                device_info = self.string_to_json(device_mac.get_text())

                device_version = self.llama.run_glass_command_by_alias("firmwareVersion")
                device_version = self.string_to_json(device_version.get_text())

                app_cat = self.llama.run_glass_command_by_alias("ASAppCatalogue")
                j_app_cat = self.string_to_json(app_cat.get_text())

                result.append("Glass MAC: " + str(get_json_node(j_info, ['MACAddress'], default="")))
                result.append("Glass version: " + str(get_json_node(j_info, ['modelNumber'], default="")))

                result.append("Live MAC:  " + str(get_json_node(device_info, ["result", "deviceMAC"], default="")))
                result.append(
                    "Live version:  " + str(get_json_node(device_version, ["result", "firmwareVersion"], default="")))

                result.append("AppCat URI:  " + str(get_json_node(j_app_cat, ["appCatalogueURI"], default="")))
                result.append("AS Version:  " + str(get_json_node(j_info, ["ASVersion"], default="")))

                now = datetime.now(timezone.utc)
                result.append("Time now (UTC):  " + str(now))

            except BaseException as e:
                result.append(info_text)
                result.append(str(e))
        self.output_frame.set_text("\n".join(result), is_json=False)


    def click_whoami(self):
        print("Who am i")
        result = []

        info = self.llama.run_glass_command_by_alias("ASInformation")
        info_text = info.get_text()
        if info_text:
            try:
                j_info = self.string_to_json(info_text)

                # PMI
                pmi_resp = self.llama.run_glass_command_by_alias("DeviceDetails")
                resp_text = pmi_resp.get_text()
                pmi_text = string_utils.extract_between(resp_text, "model_number=", "\n")
                result.append("PMI:         " + pmi_text)

                # SOCId
                soc_resp = self.llama.run_glass_command_by_alias("DeviceProvisioningSOCId")
                j_soc = self.string_to_json(soc_resp.get_text())
                result.append("SOCId:       " + str(get_json_node(j_soc, ["result", "socid"], default="")))

                # Serial
                soc_resp = self.llama.run_glass_command_by_alias("SerialNumber")
                j_soc = self.string_to_json(soc_resp.get_text())
                result.append("Serial num:  " + str(get_json_node(j_soc, ["result", "serialNumber"], default="")))

                result.append("Glass MAC:   " + str(get_json_node(j_info, ['MACAddress'], default="")))
                result.append("")
                result.append("https://etwiki.sys.comcast.net/display/RDKAR/WhoAmI+configuration+-+List+of+EntOs+devices")
            except BaseException as e:
                result.append(info_text)
                result.append(str(e))
        self.output_frame.set_text("\n".join(result), is_json=False)

    def click_as_info(self):
        print("AS Info")
        result = self.llama.run_glass_command_by_alias("ASInformation")
        self.output_frame.set_text(result.get_text(), is_json=False)

    def click_entitlements(self):
        print("Entitlements")
        result = self.llama.run_glass_command_by_alias("ASEntitlements")
        self.output_frame.set_text(result.get_text(), is_json=False)

    def click_glass_top(self):
        print("Glass top")
        result = self.llama.run_glass_command_by_alias("LlamaTop")
        self.output_frame.set_text(result.get_text(), is_json=False)

    def click_live_top(self):
        """
        Cherry Top processes
        """
        print("Live top")
        result = self.llama.run_glass_command_by_alias("CherryTop")
        self.output_frame.set_text(result.get_text(), is_json=False)

    def run_glass_cmd(self, cmd_line, cmd_type="ssh", output_is_json=True, switches=None):
        """
        Runs the command (via LlamaDevice) and captures output to text window.
        @param switches:
        @param cmd_line:
        @param cmd_type:
        @param output_is_json:
        @return:
        """
        self.output_frame.set_text("", False)

        response = self.llama.run_command(cmd_line, cmd_type, output_is_json, line_handler=None, switches=switches)

        if len(response.get_lines()) > 0:
            self.output_frame.set_text(response.get_text(), response.is_json())

    def run_glass_cmd_alias(self, alias):
        """
        Runs the command (via LlamaDevice) and captures output to text window.
        @param alias:
        @return:
        """
        self.output_frame.set_text("", False)

        response = self.llama.run_glass_command_by_alias(alias, line_handler=None)

        if len(response.get_lines()) > 0:
            self.output_frame.set_text(response.get_text(), response.is_json())

    def click_user(self, button_id="Undefined"):
        """
        Click user button
        """
        print("User: " + button_id)
        button = self.user_map.get(button_id)
        cmd = self.get_command_from_settings(button_id)
        if cmd:
            self.run_glass_cmd(cmd.generate_full_command(), cmd.get_target(), cmd.get_response_is_json(),
                               switches=cmd.get_switches())
        else:
            tk.messagebox.showwarning("Warning",
                                      "No command assigned.\n\n"
                                      "To enable User Commands, select a command and 'Assign' it to a button.")

    def click_assign(self):
        """
        Assign user button
        """
        cmd_title = self.commands_frame.combo_cmd.get()
        cmd = glass.get_default_commands().get_cmd_by_title(title=cmd_title)
        print("assign")
        val = self.combo_assign_user.get()
        self.user_button_set_from_command(val, cmd)
        self.user_button_write_settings(val, cmd)

    def user_button_set_from_command(self, val, cmd):
        button = self.user_map.get(val)
        if button:
            button.configure(text=cmd.get_title())
            cmd_alias = cmd.get_alias()
            setting_entry = GlassUiSettings.USER_CMD_PREFIX + val
            self.settings.set(setting_entry, cmd_alias)

    def get_command_from_settings(self, val):
        cmd = None
        setting_entry = GlassUiSettings.USER_CMD_PREFIX + val
        cmd_alias = self.settings.get(setting_entry)
        if cmd_alias:
            cmd = glass.get_default_commands().get_cmd_by_alias(alias=cmd_alias)
        return cmd

    def user_button_set_from_settings(self, val):
        cmd = self.get_command_from_settings(val)
        if cmd:
            self.user_button_set_from_command(val, cmd)

    def user_button_write_settings(self, val, cmd):
        cmd_alias = cmd.get_alias()
        setting_entry = GlassUiSettings.USER_CMD_PREFIX + val
        self.settings.set(setting_entry, cmd_alias)

    def __init__(self, parent, llama, settings, copy_to_clipboard):
        super().__init__(parent, borderwidth=1, padding=(0, 10, 10, 0))
        self.llama = llama
        self.settings = settings

        # LEFT PANEL ==================================
        left_frame = ttk.Frame(self)
        # Video =====
        vdb_frame = VideoFrame(left_frame, llama=llama)
        vdb_frame.grid(column=0, row=1, columnspan=3, sticky=tk.EW)  # Pad is outer
        vdb_frame.columnconfigure(0, weight=2)

        # Info =====
        links_frame = ttk.Frame(left_frame)
        links_frame.grid(column=0, row=3, columnspan=4, pady=10)

        # Quick buttons
        info = ttk.Button(links_frame, text="System info", padding=5,
                          command=partial(self.run_glass_cmd_alias, "SystemInfo"))
        info.grid(column=0, row=0, sticky=tk.EW)
        adb_fix = ttk.Button(links_frame, text="Glass Version", padding=5, command=self.click_glass_version)
        adb_fix.grid(column=1, row=0, sticky=tk.EW)
        adb_fix = ttk.Button(links_frame, text="Who am i", padding=5, command=self.click_whoami)
        adb_fix.grid(column=2, row=0, sticky=tk.EW)
        bt1 = ttk.Button(links_frame, text="Glass Top", padding=5, command=self.click_glass_top)
        bt1.grid(column=3, row=0, sticky=tk.EW)

        bt0 = ttk.Button(links_frame, text="Summary", padding=5, command=self.click_summary)
        bt0.grid(column=0, row=1, sticky=tk.EW)
        bt0 = ttk.Button(links_frame, text="AS Information", padding=5, command=self.click_as_info)
        bt0.grid(column=1, row=1, sticky=tk.EW)
        bt0 = ttk.Button(links_frame, text="Entitlements", padding=5, command=self.click_entitlements)
        bt0.grid(column=2, row=1, sticky=tk.EW)
        bt2 = ttk.Button(links_frame, text="Live Top", padding=5, command=self.click_live_top)
        bt2.grid(column=3, row=1, sticky=tk.EW)

        # Cmds =====
        self.commands_frame = CommandsFrame(left_frame, llama=llama)
        self.commands_frame.grid(column=0, row=5, columnspan=3, pady=10, sticky=tk.EW)
        self.columnconfigure(0, weight=2)
        # Command delegate
        self.commands_frame.run_glass_command = self.run_glass_cmd

        # User buttons =====
        user_frame = ttk.LabelFrame(left_frame, text="User commands")
        user_frame.grid(column=0, row=6, columnspan=3, pady=10, sticky=tk.EW)

        buttons_frame = ttk.Frame(user_frame)
        self.bt_user1 = ttk.Button(buttons_frame, text="User 1", padding=5, command=partial(self.click_user, "1"))
        self.bt_user1.grid(column=0, row=0, sticky=tk.EW)
        self.bt_user2 = ttk.Button(buttons_frame, text="User 2", padding=5, command=partial(self.click_user, "2"))
        self.bt_user2.grid(column=1, row=0, sticky=tk.EW)
        self.bt_user3 = ttk.Button(buttons_frame, text="User 3", padding=5, command=partial(self.click_user, "3"))
        self.bt_user3.grid(column=2, row=0, sticky=tk.EW)
        self.bt_user4 = ttk.Button(buttons_frame, text="User 4", padding=5, command=partial(self.click_user, "4"))
        self.bt_user4.grid(column=0, row=1, sticky=tk.EW)
        self.bt_user5 = ttk.Button(buttons_frame, text="User 5", padding=5, command=partial(self.click_user, "5"))
        self.bt_user5.grid(column=1, row=1, sticky=tk.EW)
        self.bt_user6 = ttk.Button(buttons_frame, text="User 6", padding=5, command=partial(self.click_user, "6"))
        self.bt_user6.grid(column=2, row=1, sticky=tk.EW)
        buttons_frame.pack(side=tk.TOP, pady=10, padx=10)

        assign_frm = ttk.Frame(user_frame)
        lb = ttk.Label(assign_frm, text="Save current command to button...")
        lb.pack(side=tk.LEFT)
        combo_user_button_list = list(["1", "2", "3", "4", "5", "6"])
        self.combo_assign_user = ttk.Combobox(assign_frm, values=combo_user_button_list, state="readonly", width=5)
        self.combo_assign_user.pack(side=tk.LEFT)
        self.bt_assign = ttk.Button(assign_frm, text="Assign", command=self.click_assign)
        self.bt_assign.pack(side=tk.LEFT, padx=10)
        assign_frm.pack(side=tk.TOP, pady=(0, 10))

        left_frame.pack(side=tk.LEFT, anchor=tk.NW, padx=10)

        self.user_map = {
            "1": self.bt_user1,
            "2": self.bt_user2,
            "3": self.bt_user3,
            "4": self.bt_user4,
            "5": self.bt_user5,
            "6": self.bt_user6
        }

        button_ids = range(1, 7)
        for but_id in button_ids:
            self.user_button_set_from_settings(str(but_id))

        # RIGHT HAND PANEL ============================

        # Output =====
        self.output_frame = OutputFrame(self, settings=settings, text="Response")
        self.output_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.output_frame.copy_to_clipboard = copy_to_clipboard
