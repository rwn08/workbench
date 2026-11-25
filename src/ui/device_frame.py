import json
from datetime import datetime, timezone
from functools import partial

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QPushButton, QGridLayout, QVBoxLayout, QHBoxLayout, QTabWidget, QGroupBox,
                               QLabel, QComboBox, QMessageBox)

import file_utils
import glass_commands as glass
import string_utils
from glassuisettings import GlassUiSettings
from json_utils import get_json_node
from .commands_frame import CommandsFrame
from .output_frame import OutputFrame
from .tooltip import Tooltip
from .video_frame import VideoFrame


class DeviceFrame(QWidget):
    class InfoAliasButton(QPushButton):
        """
        A button that runs a Glass command when clicked.
        But also shows the command details when shift-clicked.
        """

        def __init__(self, parent, delegate: "DeviceFrame", alias, text=""):
            super().__init__(text, parent)
            self.alias = alias
            self.delegate = delegate
            self.setToolTip(f"Run command: {alias}\n[Shift-click] to show command details")
            self.clicked.connect(self._clicked)

        def _clicked(self):
            from PySide6.QtWidgets import QApplication
            shift = bool(QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier)
            self.delegate.run_glass_cmd_alias(self.alias, show_command_details=shift)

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

    def run_glass_cmd(self, cmd_line, cmd_type="ssh", output_is_json=True, switches=None, alias=None):
        """
        Runs the command (via LlamaDevice) and captures output to text window.
        @param alias: the command's alias (if known) - used by the mock device
        @param switches:
        @param cmd_line:
        @param cmd_type:
        @param output_is_json:
        @return:
        """
        self.output_frame.set_text("", False)

        response = self.llama.run_command(cmd_line, cmd_type=cmd_type, output_is_json=output_is_json,
                                          line_handler=None, switches=switches, alias=alias)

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

    def click_user(self, button_id="Undefined"):
        """
        Click user button (shift-click also shows the command details)
        """
        from PySide6.QtWidgets import QApplication
        show_command_details = bool(QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier)
        print("User: " + button_id)
        button = self.user_map.get(button_id)
        cmd = self.get_command_from_settings(button_id)
        if cmd:
            if show_command_details:
                self.commands_frame.show_command(cmd)

            self.run_glass_cmd(cmd.generate_full_command(), cmd.get_target(), cmd.get_response_is_json(),
                               switches=cmd.get_switches(), alias=cmd.get_alias())
        else:
            QMessageBox.warning(self, "Warning",
                                "No command assigned.\n\n"
                                "To enable User Commands, select a command and 'Assign' it to a button.")

    def click_assign(self):
        """
        Assign user button
        """
        cmd_title = self.commands_frame.current_command_title()
        cmd = glass.get_default_commands().get_cmd_by_title(title=cmd_title)
        print("assign")
        val = self.combo_assign_user.currentText()
        if not cmd or not val:
            return
        self.user_button_set_from_command(val, cmd)
        self.user_button_write_settings(val, cmd)

    def user_button_set_from_command(self, val, cmd):
        button = self.user_map.get(val)
        if button:
            button.setText(cmd.get_title())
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

    def _build_button_tab(self, tab_widget, title, rows):
        page = QWidget()
        grid = QGridLayout(page)
        for r, row in enumerate(rows):
            for c, item in enumerate(row):
                text, alias = item[0], item[1]
                if alias:
                    bt = self.InfoAliasButton(page, self, alias, text)
                else:
                    bt = QPushButton(text, page)
                    bt.clicked.connect(getattr(self, item[2]))
                grid.addWidget(bt, r, c)
        tab_widget.addTab(page, title)

    BUTTON_TABS = {'Common': [[('System info', 'SystemInfo'), ('Glass Version', 'GlassVersion'), ('Who am i', None, 'click_whoami'), ('Glass Process Tree', 'LlamaTree'), ('Glass Top', 'LlamaTop')], [('Summary', None, 'click_summary'), ('AS Information', 'ASInformation'), ('Entitlements', 'ASEntitlements'), ('AS Inputs', 'ASInputs'), ('Live Top', 'CherryTop')]], 'HDMI': [[('Player 1 Stop', 'ASPlayer1Stop'), ('Player 1 HDMI1', 'ASPlayer1WatchHdmi1'), ('Player 1 HDMI2', 'ASPlayer1WatchHdmi2'), ('Player 1 HDMI3', 'ASPlayer1WatchHdmi3'), ('HDMI CEC Devices', 'HdmiCecSink.getDeviceList')], [('Player 2 Stop', 'ASPlayer2Stop'), ('Player 2 HDMI1', 'ASPlayer2WatchHdmi1'), ('Player 2 HDMI2', 'ASPlayer2WatchHdmi2'), ('Player 2 HDMI3', 'ASPlayer2WatchHdmi3'), ('AS Inputs', 'ASInputs')]], 'App Service Dumps': [[('All', 'AppServiceDumpAll'), ('Package Manager', 'AppServiceDumpPackageManager'), ('SoftCat', 'AppServiceDumpSoftCat'), ('Apps Manager', 'AppServiceDumpSystemAppsManager'), ('Thunder Services', 'AppServiceDumpThunderServiceManager')], [('Window Manager', 'AppServiceDumpWindowManager'), ('Runtime Manager', 'AppServiceDumpRuntimeManager'), ('Platform', 'AppServiceDumpPlatform'), ('Power State Mgr', 'AppServiceDumpPowerStateManager'), ('Input Handler', 'AppServiceDumpInputHandler')]], 'PQ': [[('PQ Info', None, 'click_PqInfo'), ('Vdec Status', 'VdecStatus'), ('Vdec Core', 'VdecCore'), ('Video Format', 'getVideoFormat'), ('Video Frame Rate', 'getVideoFrameRate')], [('Video Resolution', 'getVideoResolution'), ('Picture Mode', 'getPictureMode'), ('Picture Saturation', 'getSaturation'), ('Picture Sharpness', 'getSharpness')]], 'Display': [[('Color Space', 'getColorSpace'), ('Color Depth', 'getColourDepth'), ('Colorimetry', 'getColorimetry'), ('Eotf', 'getEotf'), ('Frame Rate', 'getFramerate')], [('Hdr Setting', 'getHdrSetting'), ('Vertical Freq', 'getVerticalFreq'), ('Port Name', 'getPortName'), ('TV Capabilities', 'getTvCapabilities'), ('Quantization Range', 'getQuantizationRange')]]}

    def __init__(self, parent, llama, settings, copy_to_clipboard):
        super().__init__(parent)
        self.llama = llama
        self.settings = settings

        main = QHBoxLayout(self)

        # LEFT PANEL ==================================
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)

        left_layout.addWidget(VideoFrame(left, llama=llama))

        tab_commands = QTabWidget()
        for title, rows in self.BUTTON_TABS.items():
            self._build_button_tab(tab_commands, title, rows)
        left_layout.addWidget(tab_commands)

        # Cmds =====
        self.commands_frame = CommandsFrame(left, llama=llama)
        left_layout.addWidget(self.commands_frame)
        # Command delegate
        self.commands_frame.run_glass_command = self.run_glass_cmd
        # Output delegate
        self.commands_frame.output_delegate = self.output_handler

        # User buttons =====
        user_frame = QGroupBox("User commands")
        user_layout = QVBoxLayout(user_frame)
        grid = QGridLayout()
        self.user_map = {}
        for i in range(6):
            bid = str(i + 1)
            bt = QPushButton(f"User {bid}")
            bt.setToolTip(f"User button {bid}\n[Shift-click] to show command details")
            bt.clicked.connect(partial(self.click_user, bid))
            grid.addWidget(bt, i // 3, i % 3)
            self.user_map[bid] = bt
        user_layout.addLayout(grid)

        assign = QHBoxLayout()
        assign.addStretch(1)
        assign.addWidget(QLabel("Save current command to button..."))
        self.combo_assign_user = QComboBox()
        self.combo_assign_user.addItems(["1", "2", "3", "4", "5", "6"])
        self.combo_assign_user.setCurrentIndex(-1)
        assign.addWidget(self.combo_assign_user)
        self.bt_assign = QPushButton("Assign")
        self.bt_assign.clicked.connect(self.click_assign)
        assign.addWidget(self.bt_assign)
        assign.addStretch(1)
        user_layout.addLayout(assign)
        left_layout.addWidget(user_frame)
        left_layout.addStretch(1)

        for but_id in range(1, 7):
            self.user_button_set_from_settings(str(but_id))

        main.addWidget(left, 0)

        # RIGHT HAND PANEL ============================
        self.output_frame = OutputFrame(self, settings=settings, text="Response")
        self.output_frame.copy_to_clipboard = copy_to_clipboard
        main.addWidget(self.output_frame, 1)
