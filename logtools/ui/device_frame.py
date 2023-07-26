import json
import pprint
import tkinter
import tkinter as tk
from tkinter import ttk, scrolledtext
import logtools.glass_commands as glass
# from logtools.glass_ui import llama
from logtools.ui.commands_frame import CommandsFrame
from logtools.ui.output_frame import OutputFrame
from logtools.ui.video_frame import VideoFrame


class DeviceFrame(ttk.Frame):

    def click_info(self):
        print("Info")
        json_str = '{"jsonrpc":"2.0","id":"3","method": "DeviceInfo.1.systeminfo"}'
        cmd = glass.generate_curl_rpc(json_str)
        self.run_glass_cmd(cmd)

    def run_glass_cmd(self, cmd, cmd_type="ssh", output_is_json=True):
        # FIXME: Review commands vs strings and who handles output?

        # Interesting idea - handle multiple types, but not yet needed
        # if type(cmd) == glass.Command:
        #     print("Command")
        #
        # else:
        #     print("String")

        # TODO: Option for non-ssh commands (i.e. Cherry/ADB etc)
        if cmd_type == "adb":
            llama_ip = self.settings.get(self.settings.IP)
            response_array_err = self.llama.post_local_command("adb connect " + llama_ip)
            response_array = self.llama.post_local_command(cmd)
        else:
            if cmd_type == "raw":
                response_array = self.llama.post_local_command(cmd)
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
        vdb_frame.grid(column=0, row=1, columnspan=3, sticky=tk.W + tk.E)  # Pad is outer
        vdb_frame.columnconfigure(0, weight=2)

        # Info =====
        vdb_overlay_off = ttk.Button(left_frame, text="System info", padding=10, command=self.click_info)
        vdb_overlay_off.grid(column=0, row=3)

        # Cmds =====
        commands_frame = CommandsFrame(left_frame, llama=llama)
        commands_frame.grid(column=0, row=4, columnspan=3, pady=10, sticky=tk.W + tk.E)
        self.columnconfigure(0, weight=2)
        # Command delegate
        commands_frame.run_glass_command = self.run_glass_cmd

        left_frame.pack(side=tk.LEFT, anchor=tk.NW, padx=10)

        # RIGHT HAND PANEL ============================

        # Output =====
        self.output_frame = OutputFrame(self, settings=settings)
        self.output_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.output_frame.copy_to_clipboard = copy_to_clipboard




