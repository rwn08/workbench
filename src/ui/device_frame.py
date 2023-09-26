import tkinter as tk
import webbrowser
from tkinter import ttk

import glass_commands as glass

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
        info, is_json = self.llama.process_glass_alias_async("ASInformation")
        j_info = self.string_to_json(info)

        device_mac, is_json = self.llama.process_glass_alias_async("deviceMAC")
        device_info = self.string_to_json(device_mac)

        device_version, is_json = self.llama.process_glass_alias_async("firmwareVersion")
        device_version = self.string_to_json(device_version)

        appcat, is_json = self.llama.process_glass_alias_async("ASAppCatalogue")
        appcat = self.string_to_json(appcat)

        result = []
        result.append("Glass MAC: " + j_info.get('MACAddress'))
        result.append("Glass version: " + j_info.get('modelNumber'))

        result.append("Live MAC:  " + get_json_node(device_info, ["result", "deviceMAC"], default=""))
        result.append("Live version:  " + get_json_node(device_version, ["result", "firmwareVersion"], default=""))

        result.append("AppCat URI:  " + get_json_node(appcat, ["appCatalogueURI"], default=""))

        self.output_frame.update_output_panel("\n".join(result), is_json=False)

    def click_entitlements(self):
        print("Entitlements")
        result, is_json = self.llama.process_glass_alias_async("ASEntitlements")
        self.output_frame.update_output_panel(result, is_json=False)

    def click_glass_top(self):
        print("Glass top")
        result, is_json = self.llama.process_glass_alias_async("LlamaTop")
        self.output_frame.update_output_panel(result, is_json=False)

    def click_live_top(self):
        """
        Cherry Top processes
        """
        print("Live top")
        result, is_jspn = self.llama.process_glass_alias_async("CherryTop")
        self.output_frame.update_output_panel(result, is_json=False)

    def run_glass_cmd(self, cmd, cmd_type="ssh", output_is_json=True):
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
            response_array = self.llama.post_local_command(cmd)
        else:
            if cmd_type == "raw":
                cmd = cmd.replace('\n', '')
                cmd = cmd.replace('$LLAMA_IP', self.llama.ip)
                response_array = self.llama.post_local_command(cmd)
            else:
                if cmd_type == "url":
                    response_array = ['See browser']
                    # We're getting \n at the end of our url - remove it
                    cmd = cmd.replace('\n', '')
                    cmd = cmd.replace('$LLAMA_IP', self.llama.ip)
                    webbrowser.open_new_tab(cmd)
                    output_is_json = False
                else:
                    response_array = self.llama.post_ssh_command(cmd)
        if len(response_array) > 0:
            self.output_frame.raw_text_output = "".join(response_array)
            self.output_frame.update_output_panel(self.output_frame.raw_text_output, output_is_json)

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
        links_frame.grid(column=0, row=3, columnspan=3)
        info = ttk.Button(links_frame, text="System info", padding=10, command=self.click_info)
        info.grid(column=0, row=3)

        adb_fix = ttk.Button(links_frame, text="ADB Fix", padding=10, command=self.click_adb_fix)
        adb_fix.grid(column=1, row=3)

        bt0 = ttk.Button(links_frame, text="Summary", padding=10, command=self.click_summary)
        bt0.grid(column=0, row=4)
        bt0 = ttk.Button(links_frame, text="Entitlements", padding=10, command=self.click_entitlements)
        bt0.grid(column=1, row=4)

        bt1 = ttk.Button(links_frame, text="Glass Top", padding=10, command=self.click_glass_top)
        bt1.grid(column=2, row=3)
        bt2 = ttk.Button(links_frame, text="Live Top", padding=10, command=self.click_live_top)
        bt2.grid(column=2, row=4)

        # Cmds =====
        commands_frame = CommandsFrame(left_frame, llama=llama)
        commands_frame.grid(column=0, row=5, columnspan=3, pady=10, sticky=tk.EW)
        self.columnconfigure(0, weight=2)
        # Command delegate
        commands_frame.run_glass_command = self.run_glass_cmd

        left_frame.pack(side=tk.LEFT, anchor=tk.NW, padx=10)

        # RIGHT HAND PANEL ============================

        # Output =====
        self.output_frame = OutputFrame(self, settings=settings)
        self.output_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.output_frame.copy_to_clipboard = copy_to_clipboard
