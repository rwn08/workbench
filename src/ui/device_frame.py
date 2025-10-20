import json
import tkinter
import tkinter as tk
from datetime import datetime, timezone
from functools import partial
from tkinter import ttk, messagebox

import file_utils
import glass_commands as glass
import string_utils
from glassuisettings import GlassUiSettings
from json_utils import get_json_node
from .commands_frame import CommandsFrame
# from glass_ui import llama
# from ui.commands_frame import CommandsFrame
from .output_frame import OutputFrame
from .tooltip import Tooltip
from .video_frame import VideoFrame


class DeviceFrame(ttk.Frame):
    class InfoAliasButton(ttk.Button):
        """
        A button that runs a Glass command when clicked.
        But also shows the command details when shift-clicked.
        """

        def __init__(self, parent, delegate: "DeviceFrame", alias, *args, **kwargs):
            """
            Constructor for InfoAliasButton.
            @param parent:
            @param delegate: The DeviceFrame instance that will handle the commands.
            @param alias:
            @param args:
            @param kwargs:
            """
            super().__init__(parent, *args, **kwargs)
            self.alias = alias
            self.configure(command=partial(delegate.run_glass_cmd_alias, alias))
            self.tooltip = Tooltip(self, text=f"Run command: {alias}\n[Shift-click] to show command details")

            # Bind shift click to show command details
            self.bind("<Shift-Button-1>", partial(delegate.click_shift_glass_cmd_alias, alias))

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

                epg_version = self.llama.run_glass_command_by_alias("EPGVersion")
                epg_version_text = epg_version.get_text()
                result.append("EPG Version: " + epg_version_text)

                now = datetime.now(timezone.utc)
                result.append("Time now (UTC):  " + str(now))

            except BaseException as e:
                result.append(info_text)
                result.append(str(e))
        self.output_frame.set_text("\n".join(result), is_json=False)

    def map_command_result_to_json(self, master_json, alias, json_path, node_key):
        """
        Runs a command and maps a node in the result to a JSON key in the master_json.
        @param master_json: The master JSON object to update.
        @param alias: The command alias to run. MUST return JSON.
        @param json_path: The path in the JSON to extract the value.
        @param node_key: The key under which the value will be stored.
        """
        response = self.llama.run_glass_command_by_alias(alias)
        if response:
            json_result = response.get_json()
            value = get_json_node(json_result, json_path, default="")
            master_json[node_key] = value
        return master_json

    def vdec_status_to_json(self):
        """
        Runs the VdecStatus command and maps the result to a JSON object.
        @param master_json: The master JSON object to update.
        """
        result = {}
        response = self.llama.run_glass_command_by_alias("VdecStatus")
        if response:
            text = response.get_text()
            for line in text.splitlines():
                if line.startswith("Vdec"):
                    continue

                kv = line.split(":", 1)
                key = kv[0].strip()
                value = kv[1].strip() if len(kv) > 1 else ""
                if key and value:
                    result[key] = value

        return result

    def click_PqInfo(self):
        ...
        """
        Click PQ Info
        """
        result = {}

        _ = self.llama.run_glass_command_by_alias("*Moduleactivate:FrameRate")

        result = self.map_command_result_to_json(result, "getDisplayFrameRate", "result.framerate",
                                                 "Display Frame Rate")
        result = self.map_command_result_to_json(result, "getQuantizationRange", "result", "Quantization Range")
        result = self.map_command_result_to_json(result, "getVideoFormat", "result.currentVideoFormat", "Video Format")
        result = self.map_command_result_to_json(result, "getColorSpace", "result", "Color Space")
        result = self.map_command_result_to_json(result, "getColourDepth", "result", "Color Depth")
        result = self.map_command_result_to_json(result, "getColorimetry", "result", "Colorimetry")
        result = self.map_command_result_to_json(result, "getEotf", "result", "EOTF")
        result = self.map_command_result_to_json(result, "getFramerate", "result", "Frame Rate")
        result = self.map_command_result_to_json(result, "getHdrSetting", "result", "HDR Setting")
        result = self.map_command_result_to_json(result, "getVerticalFreq", "result", "Vertical Frequency")
        result = self.map_command_result_to_json(result, "getPortName", "result", "Port Name")
        result = self.map_command_result_to_json(result, "getTvCapabilities", "result", "TV Capabilities")
        result = self.map_command_result_to_json(result, "getVideoResolution", "result.currentVideoResolution",
                                                 "Video Resolution")
        result = self.map_command_result_to_json(result, "getPictureMode", "result.pictureMode", "Picture Mode")
        result = self.map_command_result_to_json(result, "getSaturation", "result.Saturation.Setting",
                                                 "Picture Saturation")
        result = self.map_command_result_to_json(result, "getSharpness", "result.Sharpness.Setting",
                                                 "Picture Sharpness")

        vdec_status = self.vdec_status_to_json()
        if vdec_status:
            result["Device name"] = vdec_status.get("device name", "")
            result["Frame width"] = vdec_status.get("frame width", "")
            result["Frame height"] = vdec_status.get("frame height", "")
            result["Frame rate"] = vdec_status.get("frame rate", "")
            result["Bit rate"] = vdec_status.get("bit rate", "")
            result["Frame count"] = vdec_status.get("frame count", "")

        # Save result to temp pq_info.json file
        import os
        path = os.path.join(file_utils.get_user_home(), "pq_info.json")
        from json_utils import write_json_file
        write_json_file(result, path)

        # XXX: PQ file upload
        self.llama.scp_upload(path, "/opt/pq_info.json")

        self.output_frame.set_text(json.dumps(result), is_json=True)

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
                result.append(
                    "https://etwiki.sys.comcast.net/display/RDKAR/WhoAmI+configuration+-+List+of+EntOs+devices")
            except BaseException as e:
                result.append(info_text)
                result.append(str(e))
        self.output_frame.set_text("\n".join(result), is_json=False)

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

        response = self.llama.run_command(cmd_line, cmd_type=cmd_type, output_is_json=output_is_json,
                                          line_handler=None, switches=switches)

        if len(response.get_text()) > 0:
            self.output_frame.set_text(response.get_text(), response.is_json())

    def run_glass_cmd_alias(self, alias, show_command_details=False):
        """
        Runs the command (via LlamaDevice) and captures output to text window.
        @param alias:
        @param show_command_details:
        @return:
        """
        self.output_frame.set_text("", False)

        if show_command_details:
            cmd = glass.get_default_commands().get_cmd_by_alias(alias)
            if cmd:
                self.commands_frame.show_command(cmd)

        response = self.llama.run_glass_command_by_alias(alias, line_handler=None)

        if len(response.get_text()) > 0:
            self.output_frame.set_text(response.get_text(), response.is_json())

    def click_shift_glass_cmd_alias(self, alias, evt=None):
        """
        Runs the command (via LlamaDevice) and captures output to text window.
        @param alias:
        @param evt: The event that triggered this function (unused)
        """
        print("Shift Glass Cmd Alias: " + str(evt.widget))

        self.run_glass_cmd_alias(alias, show_command_details=True)

    def click_user(self, button_id="Undefined", show_command_details=False):
        """
        Click user button
        """
        print("User: " + button_id)
        button = self.user_map.get(button_id)
        cmd = self.get_command_from_settings(button_id)
        if cmd:
            if show_command_details:
                self.commands_frame.show_command(cmd)

            self.run_glass_cmd(cmd.generate_full_command(), cmd.get_target(), cmd.get_response_is_json(),
                               switches=cmd.get_switches())
        else:
            tk.messagebox.showwarning("Warning",
                                      "No command assigned.\n\n"
                                      "To enable User Commands, select a command and 'Assign' it to a button.")

    def click_shift_user(self, button_id="Undefined", _evt=None):
        """
        Click with shift held - user button
        """
        print("Shift User: " + button_id)

        self.click_user(button_id, show_command_details=True)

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

    def output_handler(self, text, is_json=False):
        self.output_frame.set_text(text, is_json)

    def __init__(self, parent, llama, settings, copy_to_clipboard):
        super().__init__(parent, borderwidth=1, padding=(0, 10, 10, 10))
        self.llama = llama
        self.settings = settings

        # LEFT PANEL ==================================
        left_frame = ttk.Frame(self)
        # Video =====
        vdb_frame = VideoFrame(left_frame, llama=llama)
        vdb_frame.grid(column=0, row=1, columnspan=3, sticky=tk.EW)  # Pad is outer
        vdb_frame.columnconfigure(0, weight=2)

        tab_commands = ttk.Notebook(left_frame, padding=(0, 15, 0, 10))
        tab_commands.grid(column=0, row=2, columnspan=3, sticky=tk.EW)
        # tab_commands.bind("<<NotebookTabChanged>>", self.tab_changed)

        # Info =====
        links_tab = ttk.Frame(tab_commands)
        links_tab.pack(side=tk.TOP, pady=0)
        tab_commands.add(links_tab, text="Common")

        hdmi_tab = ttk.Frame(tab_commands)
        hdmi_tab.pack(side=tk.TOP, pady=0)
        tab_commands.add(hdmi_tab, text="HDMI")

        service_tab = ttk.Frame(tab_commands)
        service_tab.pack(side=tk.TOP, pady=0)
        tab_commands.add(service_tab, text="App Service Dumps")

        pq_tab = ttk.Frame(tab_commands)
        pq_tab.pack(side=tk.TOP, pady=0)
        tab_commands.add(pq_tab, text="PQ")

        display_tab = ttk.Frame(tab_commands)
        display_tab.pack(side=tk.TOP, pady=0)
        tab_commands.add(display_tab, text="Display")

        links_frame = ttk.Frame(links_tab)
        links_frame.pack(side=tk.TOP, pady=5)

        hdmi_frame = ttk.Frame(hdmi_tab)
        hdmi_frame.pack(side=tk.TOP, pady=5)

        service_frame = ttk.Frame(service_tab)
        service_frame.pack(side=tk.TOP, pady=5)

        pq_frame = ttk.Frame(pq_tab)
        pq_frame.pack(side=tk.TOP, pady=5)

        display_frame = ttk.Frame(display_tab)
        display_frame.pack(side=tk.TOP, pady=5)

        fm = links_frame

        pad = 5

        # Common quick buttons
        bt00 = self.InfoAliasButton(fm, text="System info", padding=pad, delegate=self, alias="SystemInfo")
        bt00.grid(column=0, row=0, sticky=tk.EW)
        bt10 = self.InfoAliasButton(fm, text="Glass Version", padding=pad, delegate=self, alias="GlassVersion")
        bt10.grid(column=1, row=0, sticky=tk.EW)
        bt20 = ttk.Button(fm, text="Who am i", padding=pad, command=self.click_whoami)
        bt20.grid(column=2, row=0, sticky=tk.EW)
        bt30 = self.InfoAliasButton(fm, text="Glass Process Tree", padding=pad, delegate=self, alias="LlamaTree")
        bt30.grid(column=3, row=0, sticky=tk.EW)
        bt40 = self.InfoAliasButton(fm, text="Glass Top", padding=pad, delegate=self, alias="LlamaTop")
        bt40.grid(column=4, row=0, sticky=tk.EW)

        bt01 = ttk.Button(fm, text="Summary", padding=pad, command=self.click_summary)
        bt01.grid(column=0, row=1, sticky=tk.EW)
        bt11 = self.InfoAliasButton(fm, text="AS Information", padding=pad, delegate=self, alias="ASInformation")
        bt11.grid(column=1, row=1, sticky=tk.EW)
        bt21 = self.InfoAliasButton(fm, text="Entitlements", padding=pad, delegate=self, alias="ASEntitlements")
        bt21.grid(column=2, row=1, sticky=tk.EW)
        bt31 = self.InfoAliasButton(fm, text="AS Inputs", padding=pad, delegate=self, alias="ASInputs")
        bt31.grid(column=3, row=1, sticky=tk.EW)
        bt41 = self.InfoAliasButton(fm, text="Live Top", padding=pad, delegate=self, alias="CherryTop")
        bt41.grid(column=4, row=1, sticky=tk.EW)

        fm = hdmi_frame

        # HDMI buttons
        bt00 = self.InfoAliasButton(fm, text="Player 1 Stop", padding=pad, delegate=self, alias="ASPlayer1Stop")
        bt00.grid(column=0, row=0, sticky=tk.EW)
        bt10 = self.InfoAliasButton(fm, text="Player 1 HDMI1", padding=pad, delegate=self, alias="ASPlayer1WatchHdmi1")
        bt10.grid(column=1, row=0, sticky=tk.EW)
        bt20 = self.InfoAliasButton(fm, text="Player 1 HDMI2", padding=pad, delegate=self, alias="ASPlayer1WatchHdmi2")
        bt20.grid(column=2, row=0, sticky=tk.EW)
        bt30 = self.InfoAliasButton(fm, text="Player 1 HDMI3", padding=pad, delegate=self, alias="ASPlayer1WatchHdmi3")
        bt30.grid(column=3, row=0, sticky=tk.EW)
        bt40 = self.InfoAliasButton(fm, text="HDMI CEC Devices", padding=pad, delegate=self,
                                    alias="HdmiCecSink.getDeviceList")
        bt40.grid(column=4, row=0, sticky=tk.EW)

        bt01 = self.InfoAliasButton(fm, text="Player 2 Stop", padding=pad, delegate=self, alias="ASPlayer2Stop")
        bt01.grid(column=0, row=1, sticky=tk.EW)
        bt11 = self.InfoAliasButton(fm, text="Player 2 HDMI1", padding=pad, delegate=self, alias="ASPlayer2WatchHdmi1")
        bt11.grid(column=1, row=1, sticky=tk.EW)
        bt21 = self.InfoAliasButton(fm, text="Player 2 HDMI2", padding=pad, delegate=self, alias="ASPlayer2WatchHdmi2")
        bt21.grid(column=2, row=1, sticky=tk.EW)
        bt31 = self.InfoAliasButton(fm, text="Player 2 HDMI3", padding=pad, delegate=self, alias="ASPlayer2WatchHdmi3")
        bt31.grid(column=3, row=1, sticky=tk.EW)
        bt41 = self.InfoAliasButton(fm, text="AS Inputs", padding=pad, delegate=self, alias="ASInputs")
        bt41.grid(column=4, row=1, sticky=tk.EW)

        fm = service_frame

        # Service buttons
        bt00 = self.InfoAliasButton(fm, text="All", padding=pad, delegate=self, alias="AppServiceDumpAll")
        bt00.grid(column=0, row=0, sticky=tk.EW)
        bt10 = self.InfoAliasButton(fm, text="Package Manager", padding=pad, delegate=self,
                                    alias="AppServiceDumpPackageManager")
        bt10.grid(column=1, row=0, sticky=tk.EW)
        bt20 = self.InfoAliasButton(fm, text="SoftCat", padding=pad, delegate=self, alias="AppServiceDumpSoftCat")
        bt20.grid(column=2, row=0, sticky=tk.EW)
        bt30 = self.InfoAliasButton(fm, text="Apps Manager", padding=pad, delegate=self,
                                    alias="AppServiceDumpSystemAppsManager")
        bt30.grid(column=3, row=0, sticky=tk.EW)
        bt40 = self.InfoAliasButton(fm, text="Thunder Services", padding=pad, delegate=self,
                                    alias="AppServiceDumpThunderServiceManager")
        bt40.grid(column=4, row=0, sticky=tk.EW)

        bt01 = self.InfoAliasButton(fm, text="Window Manager", padding=pad, delegate=self,
                                    alias="AppServiceDumpWindowManager")
        bt01.grid(column=0, row=1, sticky=tk.EW)
        bt11 = self.InfoAliasButton(fm, text="Runtime Manager", padding=pad, delegate=self,
                                    alias="AppServiceDumpRuntimeManager")
        bt11.grid(column=1, row=1, sticky=tk.EW)
        bt21 = self.InfoAliasButton(fm, text="Platform", padding=pad, delegate=self, alias="AppServiceDumpPlatform")
        bt21.grid(column=2, row=1, sticky=tk.EW)
        bt31 = self.InfoAliasButton(fm, text="Power State Mgr", padding=pad, delegate=self,
                                    alias="AppServiceDumpPowerStateManager")
        bt31.grid(column=3, row=1, sticky=tk.EW)
        bt41 = self.InfoAliasButton(fm, text="Input Handler", padding=pad, delegate=self,
                                    alias="AppServiceDumpInputHandler")
        bt41.grid(column=4, row=1, sticky=tk.EW)

        fm = pq_frame
        # PQ buttons
        bt00 = ttk.Button(fm, text="PQ Info", padding=pad, command=partial(self.click_PqInfo))
        bt00.grid(column=0, row=0, sticky=tk.EW)
        bt10 = self.InfoAliasButton(fm, text="Vdec Status", padding=pad, delegate=self, alias="VdecStatus")
        bt10.grid(column=1, row=0, sticky=tk.EW)
        bt20 = self.InfoAliasButton(fm, text="Vdec Core", padding=pad, delegate=self, alias="VdecCore")
        bt20.grid(column=2, row=0, sticky=tk.EW)
        bt30 = self.InfoAliasButton(fm, text="Video Format", padding=pad, delegate=self, alias="getVideoFormat")
        bt30.grid(column=3, row=0, sticky=tk.EW)
        bt40 = self.InfoAliasButton(fm, text="Video Frame Rate", padding=pad, delegate=self, alias="getVideoFrameRate")
        bt40.grid(column=4, row=0, sticky=tk.EW)
        bt01 = self.InfoAliasButton(fm, text="Video Resolution", padding=pad, delegate=self, alias="getVideoResolution")
        bt01.grid(column=0, row=1, sticky=tk.EW)
        bt11 = self.InfoAliasButton(fm, text="Picture Mode", padding=pad, delegate=self, alias="getPictureMode")
        bt11.grid(column=1, row=1, sticky=tk.EW)
        bt21 = self.InfoAliasButton(fm, text="Picture Saturation", padding=pad, delegate=self, alias="getSaturation")
        bt21.grid(column=2, row=1, sticky=tk.EW)
        bt31 = self.InfoAliasButton(fm, text="Picture Sharpness", padding=pad, delegate=self, alias="getSharpness")
        bt31.grid(column=3, row=1, sticky=tk.EW)

        fm = display_frame
        # Display buttons
        bt00 = self.InfoAliasButton(fm, text="Color Space", padding=pad, delegate=self, alias="getColorSpace")
        bt00.grid(column=0, row=0, sticky=tk.EW)
        bt10 = self.InfoAliasButton(fm, text="Color Depth", padding=pad, delegate=self, alias="getColourDepth")
        bt10.grid(column=1, row=0, sticky=tk.EW)
        bt20 = self.InfoAliasButton(fm, text="Colorimetry", padding=pad, delegate=self, alias="getColorimetry")
        bt20.grid(column=2, row=0, sticky=tk.EW)
        bt30 = self.InfoAliasButton(fm, text="Eotf", padding=pad, delegate=self, alias="getEotf")
        bt30.grid(column=3, row=0, sticky=tk.EW)
        bt40 = self.InfoAliasButton(fm, text="Frame Rate", padding=pad, delegate=self, alias="getFramerate")
        bt40.grid(column=4, row=0, sticky=tk.EW)
        bt01 = self.InfoAliasButton(fm, text="Hdr Setting", padding=pad, delegate=self, alias="getHdrSetting")
        bt01.grid(column=0, row=1, sticky=tk.EW)
        bt11 = self.InfoAliasButton(fm, text="Vertical Freq", padding=pad, delegate=self, alias="getVerticalFreq")
        bt11.grid(column=1, row=1, sticky=tk.EW)
        bt21 = self.InfoAliasButton(fm, text="Port Name", padding=pad, delegate=self, alias="getPortName")
        bt21.grid(column=2, row=1, sticky=tk.EW)
        bt31 = self.InfoAliasButton(fm, text="TV Capabilities", padding=pad, delegate=self, alias="getTvCapabilities")
        bt31.grid(column=3, row=1, sticky=tk.EW)
        bt41 = self.InfoAliasButton(fm, text="Quantization Range", padding=pad, delegate=self,
                                    alias="getQuantizationRange")
        bt41.grid(column=4, row=1, sticky=tk.EW)

        # Cmds =====
        self.commands_frame = CommandsFrame(left_frame, llama=llama)
        self.commands_frame.grid(column=0, row=5, columnspan=3, pady=10, sticky=tk.EW)
        self.columnconfigure(0, weight=2)
        # Command delegate
        self.commands_frame.run_glass_command = self.run_glass_cmd
        # Output delegate
        self.commands_frame.output_delegate = self.output_handler

        # User buttons =====
        user_frame = ttk.LabelFrame(left_frame, text="User commands")
        user_frame.grid(column=0, row=6, columnspan=3, pady=10, sticky=tk.EW)

        buttons_frame = ttk.Frame(user_frame)
        self.bt_user1 = ttk.Button(buttons_frame, text="User 1", padding=pad, command=partial(self.click_user, "1"))
        self.bt_user1.grid(column=0, row=0, sticky=tk.EW)
        self.bt_user2 = ttk.Button(buttons_frame, text="User 2", padding=pad, command=partial(self.click_user, "2"))
        self.bt_user2.grid(column=1, row=0, sticky=tk.EW)
        self.bt_user3 = ttk.Button(buttons_frame, text="User 3", padding=pad, command=partial(self.click_user, "3"))
        self.bt_user3.grid(column=2, row=0, sticky=tk.EW)
        self.bt_user4 = ttk.Button(buttons_frame, text="User 4", padding=pad, command=partial(self.click_user, "4"))
        self.bt_user4.grid(column=0, row=1, sticky=tk.EW)
        self.bt_user5 = ttk.Button(buttons_frame, text="User 5", padding=pad, command=partial(self.click_user, "5"))
        self.bt_user5.grid(column=1, row=1, sticky=tk.EW)
        self.bt_user6 = ttk.Button(buttons_frame, text="User 6", padding=pad, command=partial(self.click_user, "6"))
        self.bt_user6.grid(column=2, row=1, sticky=tk.EW)
        buttons_frame.pack(side=tk.TOP, pady=10, padx=10)
        Tooltip(self.bt_user1, text="User button 1")
        Tooltip(self.bt_user2, text="User button 2")
        Tooltip(self.bt_user3, text="User button 3")
        Tooltip(self.bt_user4, text="User button 4")
        Tooltip(self.bt_user5, text="User button 5")
        Tooltip(self.bt_user6, text="User button 6")
        self.bt_user1.bind("<Shift-Button-1>", partial(self.click_shift_user, "1"))
        self.bt_user2.bind("<Shift-Button-1>", partial(self.click_shift_user, "2"))
        self.bt_user3.bind("<Shift-Button-1>", partial(self.click_shift_user, "3"))
        self.bt_user4.bind("<Shift-Button-1>", partial(self.click_shift_user, "4"))
        self.bt_user5.bind("<Shift-Button-1>", partial(self.click_shift_user, "5"))
        self.bt_user6.bind("<Shift-Button-1>", partial(self.click_shift_user, "6"))

        assign_frm = ttk.Frame(user_frame)
        lb = ttk.Label(assign_frm, text="Save current command to button...")
        lb.pack(side=tk.LEFT, padx=(0, 5))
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
