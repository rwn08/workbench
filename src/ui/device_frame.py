import tkinter as tk
import webbrowser
from functools import partial
from tkinter import ttk

import glass_commands as glass
from glassuisettings import GlassUiSettings

from .commands_frame import CommandsFrame
# from glass_ui import llama
# from ui.commands_frame import CommandsFrame
from .output_frame import OutputFrame
from .video_frame import VideoFrame
from json_utils import get_json_node


class DeviceFrame(ttk.Frame):

    def click_info(self):
        print("Info")
        json_str = '{"jsonrpc":"2.0","id":"3","method": "DeviceInfo.1.systeminfo"}'
        cmd = glass.generate_curl_rpc(json_str)
        self.run_glass_cmd(cmd)

    def click_adb_fix(self):
        """
        Restart the ADB server
            adb kill-server
            adb start-server
        """
        print("ADB Kick")
        self.run_glass_cmd("adb kill-server", "adb", output_is_json=False)
        self.run_glass_cmd("adb start-server", "adb", output_is_json=False)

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

        info, is_json = self.llama.run_glass_command_by_alias("ASInformation")
        if info:
            j_info = self.string_to_json(info)

            device_mac, is_json = self.llama.run_glass_command_by_alias("deviceMAC")
            device_info = self.string_to_json(device_mac)

            device_version, is_json = self.llama.run_glass_command_by_alias("firmwareVersion")
            device_version = self.string_to_json(device_version)

            app_cat, is_json = self.llama.run_glass_command_by_alias("ASAppCatalogue")
            j_app_cat = self.string_to_json(app_cat)

            result.append("Glass MAC: " + j_info.get('MACAddress'))
            result.append("Glass version: " + j_info.get('modelNumber'))

            result.append("Live MAC:  " + get_json_node(device_info, ["result", "deviceMAC"], default=""))
            result.append("Live version:  " + get_json_node(device_version, ["result", "firmwareVersion"], default=""))

            result.append("AppCat URI:  " + get_json_node(j_app_cat, ["appCatalogueURI"], default=""))

        self.output_frame.update_output_panel("\n".join(result), is_json=False)

    def click_entitlements(self):
        print("Entitlements")
        result, is_json = self.llama.run_glass_command_by_alias("ASEntitlements")
        self.output_frame.update_output_panel(result, is_json=False)

    def click_glass_top(self):
        print("Glass top")
        result, is_json = self.llama.run_glass_command_by_alias("LlamaTop")
        self.output_frame.update_output_panel(result, is_json=False)

    def click_live_top(self):
        """
        Cherry Top processes
        """
        print("Live top")
        result, is_jspn = self.llama.run_glass_command_by_alias("CherryTop")
        self.output_frame.update_output_panel(result, is_json=False)

    def run_glass_cmd_ORIGINAL_DEPRECATE(self, cmd_line, cmd_type="ssh", output_is_json=True):
        # Review commands vs strings and who handles output?

        # Interesting idea - handle multiple types, but not yet needed
        # if type(cmd) == glass.Command:
        #     print("Command")
        # else:
        #     print("String")

        self.output_frame.update_output_panel("", False)

        # Option for non-ssh commands (i.e. Cherry/ADB etc)
        if cmd_type == "adb":
            llama_ip = self.settings.get(self.settings.IP)
            response_array_err = self.llama.post_local_command("adb connect " + llama_ip)
            response_array = self.llama.post_local_command(cmd_line)
        else:
            if cmd_type == "raw":
                cmd_line = cmd_line.replace('\n', '')
                cmd_line = cmd_line.replace('$LLAMA_IP', self.llama.ip)
                response_array = self.llama.post_local_command(cmd_line)
            else:
                if cmd_type == "url":
                    response_array = ['See browser']
                    # We're getting \n at the end of our url - remove it
                    cmd_line = cmd_line.replace('\n', '')
                    cmd_line = cmd_line.replace('$LLAMA_IP', self.llama.ip)
                    webbrowser.open_new_tab(cmd_line)
                    output_is_json = False
                else:
                    response_array = self.llama.post_ssh_command(cmd_line)
        if len(response_array) > 0:
            self.output_frame.set_text("".join(response_array), output_is_json)

    def run_glass_cmd(self, cmd_line, cmd_type="ssh", output_is_json=True):
        """
        Runs the command (via LlamaDevice) and captures output to text window.
        @param cmd_line:
        @param cmd_type:
        @param output_is_json:
        @return:
        """
        self.output_frame.update_output_panel("", False)

        response_array, output_is_json = self.llama.run_command(cmd_line, cmd_type, output_is_json, None)

        if len(response_array) > 0:
            self.output_frame.set_text("".join(response_array), output_is_json)

    def click_user(self, button_id="Undefined"):
        """
        Click user button
        """
        print("User: " + button_id)
        button = self.user_map.get(button_id)
        cmd = self.get_command_from_settings(button_id)
        if cmd:
            self.run_glass_cmd(cmd.generate_full_command(), cmd.get_target(), cmd.get_response_is_json())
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
        super().__init__(parent, borderwidth=1, padding=10)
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
        links_frame.grid(column=0, row=3, columnspan=3, pady=10)

        info = ttk.Button(links_frame, text="System info", padding=5, command=self.click_info)
        info.grid(column=0, row=0, sticky=tk.EW)
        adb_fix = ttk.Button(links_frame, text="ADB Fix", padding=5, command=self.click_adb_fix)
        adb_fix.grid(column=1, row=0, sticky=tk.EW)
        bt1 = ttk.Button(links_frame, text="Glass Top", padding=5, command=self.click_glass_top)
        bt1.grid(column=3, row=0, sticky=tk.EW)

        bt0 = ttk.Button(links_frame, text="Summary", padding=5, command=self.click_summary)
        bt0.grid(column=0, row=1, sticky=tk.EW)
        bt0 = ttk.Button(links_frame, text="Entitlements", padding=5, command=self.click_entitlements)
        bt0.grid(column=1, row=1, sticky=tk.EW)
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
        user_frame.grid(column=0, row=6, columnspan=3, pady=10)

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
        for id in button_ids:
            self.user_button_set_from_settings(str(id))

        # RIGHT HAND PANEL ============================

        # Output =====
        self.output_frame = OutputFrame(self, settings=settings, text="Response")
        self.output_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.output_frame.copy_to_clipboard = copy_to_clipboard
