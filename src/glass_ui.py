import atexit
import json
import sys
from functools import partial
from json import JSONDecodeError

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (QApplication, QMainWindow, QMessageBox, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout,
                               QMenu)

import llama_device as ll
from glass_commands import get_default_commands
from glassuisettings import GlassUiSettings
from ui.device_ip_selector import DeviceIpSelector
from ui.capture_frame import CaptureFrame
from ui.device_frame import DeviceFrame
from ui.images_frame import ImagesFrame
from ui.logs_frame import LogsFrame
from ui.process_logs_frame import ProcessLogsFrame
from ui.websocket_frame import WebsocketFrame
from ui.ui_utils import UiUtils


class GlassUI(QMainWindow):
    """
    # CL:     UK Beyond TV Software – Camera

    FEATURE: Realtime monitor of logs (tail -f feeding a non-terminating process)
    FEATURE: tail -f -n +1 {filename} - reads the while file then follows
    Like WS above - maybe in its own tab allowing you real-time monitoring os certain/selected?
    log files. Has the same requirement for a long-running process method.

    FEATURE: List of search items (greps) to highlight in imported logs.

    FEATURE: Periodic updates on commands (Marta's request) + tracking a history/graphing?

    FEATURE: "Notes" section - free text editor
      Single click add log time now
      Checks log size (so you know if reset is good idea)
    """

    """
    Future: 
    Make a note of anything speculative here.
    """

    # TODO: Pull in MARK, GOOD, BAD, OK, FIX.ME tokens as line annotations (VS Code TodoTree plugin)
    # TODO: Commands that require custom code - e.g. strip the stem version from the response

    # FIXME: The "filter" function is almost useless - consider a check list of modules.

    # TODO: Add some kind of flagging on the log's name for detected fatals, active masks, filters etc - so you know what's been done to it
    # FEATURE: Consider other tools that could be exposed...'strace'...?

    # TODO: Summary panel along-side Glass IP (refresh button)
    # TODO: Grep terms
    #   File, regex, Glass/Live

    ssh_timeout_signal = Signal()

    def ssh_timeout(self):
        """
        Callback function for ssh failures (can be called from a worker thread - hence the signal)
        """
        self.ssh_timeout_signal.emit()

    def _show_ssh_timeout(self):
        QMessageBox.warning(self, "Warning",
                            "Unable to communicate with Glass device. Please check the Glass IP.\n\nVPN "
                            "use can also cause this.")

    def closeEvent(self, event):
        """
        On app exit - confirm. (Settings are saved by the Program exit handler.)
        """
        answer = QMessageBox.question(self, "Quit", "Do you want to quit?")
        if answer == QMessageBox.StandardButton.Yes:
            event.accept()
            QApplication.quit()
        else:
            event.ignore()

    def show_remote(self):
        from ui.remote_control import RemoteControl
        # Ensure single instance
        win = RemoteControl.find_window(self, RemoteControl.TAG_NAME)
        if win:
            win.lift()
        else:
            self.remote = RemoteControl(self, self.llama, win_id=RemoteControl.TAG_NAME)
            self.remote.show()

    def show_new_script_editor(self):
        from ui.script_view import ScriptView
        ScriptView.new_script_window(self, self.settings, self.llama)

    def show_open_script_editor(self):
        from ui.script_view import ScriptView
        ScriptView.open_script_window(self, self.settings, self.llama)

    def show_testrails_config(self):
        from ui.testrail_config_view import TestRailConfigView
        # Ensure single instance
        win = TestRailConfigView.find_window(self, TestRailConfigView.TAG_NAME)
        if win:
            win.lift()
        else:
            self.testrail_config_view = TestRailConfigView(self, llama=self.llama, settings=self.settings,
                                                           win_id=TestRailConfigView.TAG_NAME)
            self.testrail_config_view.show()

    def show_testrails_upload_view(self):
        from ui.upload_run_results_view import UploadRunResultsView
        # Ensure single instance
        win = UploadRunResultsView.find_window(self, UploadRunResultsView.TAG_NAME)
        if win:
            win.lift()
        else:
            self.upload_view = UploadRunResultsView(self, llama=self.llama, settings=self.settings,
                                                    win_id=UploadRunResultsView.TAG_NAME)
            self.upload_view.show()

    def dialog_about(self):
        python_version = f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        import PySide6
        qt_version = f"PySide6 {PySide6.__version__}"
        message = (f"Glass Workbench\n2025\n\nRichard Wakelin\n\n"
                   f"https://wiki.at.sky/display/~RWN08/Glass+Workbench\n\n{python_version}\n{qt_version}")
        QMessageBox.information(self, "About", message)

    def restart_glass(self):
        self.llama.restart()

    def glass_standby(self):
        self.llama.run_glass_command_by_alias("STANDBY")

    def glass_deep_sleep(self):
        self.llama.run_glass_command_by_alias("DEEP_SLEEP")

    def glass_light_sleep(self):
        self.llama.run_glass_command_by_alias("LIGHT_SLEEP")

    def glass_on(self):
        self.llama.run_glass_command_by_alias("ON")

    def glass_wake_on_lan(self):
        self.llama.wake_on_lan()

    def restart_cherry(self):
        self.llama.cherry_restart()

    def wipe_cherry(self):
        self.llama.run_glass_command_by_alias("Wipedeviceforpairing")

    def set_output_text(self, text, is_json=False, append=True):
        if self.output_frame_delegate:
            self.output_frame_delegate.add_text(text, is_json, overwrite)

    def remove_ssh_key(self):
        response = self.llama.run_glass_command_by_alias("FixSshKey")
        self.set_output_text(response.get_text(), response.is_json())

    def restart_adb(self):
        result = self.llama.ensure_adb_connected()
        if result.is_success():
            result = self.llama.post_local_command("adb kill-server")
            if result.is_success():
                result = self.llama.post_local_command("adb start-server")
        return result

    def report_as_commands(self):
        response = self.llama.run_glass_command_by_alias("ASMethods")
        if response.is_success():
            try:
                json_resp = json.loads(response.get_text())
                requests_node = json_resp.get("requests")
                self.set_output_text(
                    "AS HTTP methods (as reported by /as/methods) which have no built-in Workbench support:")
                count = 0
                total_urls = 0
                total_ws = 0
                found_urls = []
                for request in requests_node:
                    url = request.get("url")
                    method = request.get("method")
                    if url:
                        total_urls += 1
                        if method != "WS":
                            if url in found_urls:
                                continue
                            else:
                                found_urls.append(url)
                            found = get_default_commands().get_cmd_name_list(attribute="command", value=url,
                                                                             exact_match=False)
                            if not found:
                                count += 1
                                self.set_output_text(url, append=True)
                        else:
                            total_ws += 1

                self.set_output_text("Total unsupported:        " + str(count), append=True)
                self.set_output_text("Total WS:                 " + str(total_ws), append=True)
                self.set_output_text("Total URLs (ws/POST/GET): " + str(total_urls), append=True)

            except JSONDecodeError as error:
                self.set_output_text(error)
        else:
            self.set_output_text(response.get_text(), response.is_json())

    def toggle_developer_commands(self, checked=False):
        self.settings.set(GlassUiSettings.ENABLE_DEVELOPER_COMMAND, bool(checked))

    def check_debug_ssh(self):
        """
        Switch to Device tab and run command - outputting to window
        """
        self.tab_control.setCurrentWidget(self.frm_device)
        self.frm_device.run_glass_cmd_alias("TestSsh")

    def ws_print(self, text):
        print(text)

    def run_alias(self, alias: str):
        self.llama.run_glass_command_by_alias(alias)

    def ssh_shell_command(self):
        return f'ssh -t -oHostKeyAlgorithms=+ssh-rsa -p 10022 root@{self.llama.ip} "alias ll=\'ls -l\'; sh -i"'

    def adb_shell_command(self):
        return f'adb connect {self.llama.ip}:5555 ; adb -s {self.llama.ip}:5555 shell'

    @staticmethod
    def _add(menu: QMenu, label, fn):
        action = menu.addAction(label)
        action.triggered.connect(lambda _checked=False: fn())
        return action

    def _build_menus(self):
        bar = self.menuBar()
        add = self._add

        file_menu = bar.addMenu("File")
        exit_action = add(file_menu, "Exit", self.close)
        exit_action.setMenuRole(QAction.MenuRole.QuitRole)

        device_menu = bar.addMenu("Device")
        add(device_menu, "Restart Glass", self.restart_glass)
        add(device_menu, "Restart Live", self.restart_cherry)
        device_menu.addSeparator()
        llama_menu = device_menu.addMenu("Glass (Llama)")
        add(llama_menu, "Standby", self.glass_standby)
        add(llama_menu, "Deep sleep", self.glass_deep_sleep)
        add(llama_menu, "Light sleep", self.glass_light_sleep)
        add(llama_menu, "On", self.glass_on)
        cherry_menu = device_menu.addMenu("Live (Cherry)")
        add(cherry_menu, "Wipe for pairing", self.wipe_cherry)
        device_menu.addSeparator()
        add(device_menu, "Copy ssh shell command to clipboard",
            lambda: UiUtils.copy_to_clipboard(self.ssh_shell_command()))
        add(device_menu, "Copy adb shell command to clipboard",
            lambda: UiUtils.copy_to_clipboard(self.adb_shell_command()))

        view_menu = bar.addMenu("View")
        add(view_menu, "Remote control", self.show_remote)

        scripting_menu = bar.addMenu("Scripting")
        add(scripting_menu, "New script...", self.show_new_script_editor)
        add(scripting_menu, "Open script...", self.show_open_script_editor)
        scripting_menu.addSeparator()
        add(scripting_menu, "Configure TestRails...", self.show_testrails_config)
        add(scripting_menu, "Upload results to TestRails...", self.show_testrails_upload_view)

        trouble_menu = bar.addMenu("Troubleshoot")
        add(trouble_menu, "SSH remove device", self.remove_ssh_key)
        add(trouble_menu, "Test/debug SSH connection to Llama", self.check_debug_ssh)
        add(trouble_menu, "Cherry restart ADB", self.restart_adb)
        trouble_menu.addSeparator()
        add(trouble_menu, "Report on unsupported AS commands", self.report_as_commands)
        trouble_menu.addSeparator()
        dev_action = trouble_menu.addAction("Enable developer commands")
        dev_action.setCheckable(True)
        dev_action.setChecked(bool(self.settings.get(GlassUiSettings.ENABLE_DEVELOPER_COMMAND, default=False)))
        dev_action.toggled.connect(self.toggle_developer_commands)
        self.enable_developer_commands = dev_action

        go_menu = bar.addMenu("Go")
        add(go_menu, "Appserviced Gateway", partial(self.run_alias, "AppservicedGateway"))
        add(go_menu, "Screen Gateway", partial(self.run_alias, "ScreenGateway"))
        add(go_menu, "Web Inspector", partial(self.run_alias, "WebInspector"))
        go_menu.addSeparator()
        add(go_menu, "Pathway", partial(self.run_alias, "Pathway"))
        add(go_menu, "RDK Portal (images)", partial(self.run_alias, "LaunchRdkPortal"))
        add(go_menu, "RDK Analytics Portal (logs)", partial(self.run_alias, "RDKAnalyticsPortal"))
        add(go_menu, "RDK Crash Stack Trace Portal", partial(self.run_alias, "RdkCrashReport"))
        add(go_menu, "RDK API Documentation", partial(self.run_alias, "RDKAPIDocumentation"))
        add(go_menu, "Omnia", partial(self.run_alias, "LaunchOmnia"))
        go_menu.addSeparator()
        add(go_menu, "QMS3", partial(self.run_alias, "QMS3"))
        add(go_menu, "ASDAQ", partial(self.run_alias, "ASDAQ"))
        add(go_menu, "Monitoring and Support Dashboard", partial(self.run_alias, "MonitoringDashboard"))
        add(go_menu, "Q Services Browser", partial(self.run_alias, "QServicesBrowser"))

        help_menu = bar.addMenu("Help")
        about = add(help_menu, "About...", self.dialog_about)
        about.setMenuRole(QAction.MenuRole.AboutRole)
        help_menu.addSeparator()
        add(help_menu, "Glass Workbench Home Wiki", partial(self.run_alias, "WorkbenchHome"))

    def __init__(self, settings, llama):
        super().__init__()
        self.device_presets_view = None
        self.settings = settings
        self.llama = llama
        self.remote = None

        self.ssh_timeout_signal.connect(self._show_ssh_timeout)
        llama.callback_ssh_timeout = self.ssh_timeout

        # UI =======================================================
        self.setWindowTitle("Glass Workbench")
        self._build_menus()

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # IP ========================================================================
        ip_row = QHBoxLayout()
        ip_row.addStretch(1)
        ip_row.addWidget(DeviceIpSelector(central, self, self.settings, self.llama))
        ip_row.addStretch(1)
        layout.addLayout(ip_row)

        # PAGES =======
        tab_control = QTabWidget()
        self.tab_control = tab_control
        layout.addWidget(tab_control, 1)

        self.frm_device = DeviceFrame(tab_control, llama, settings, UiUtils.copy_to_clipboard)
        frm_logs = LogsFrame(tab_control, llama, settings)
        frm_process_logs = ProcessLogsFrame(tab_control, llama, settings)
        frm_images = ImagesFrame(tab_control, llama, settings)
        frm_capture = CaptureFrame(tab_control, llama, settings)
        frm_websocket = WebsocketFrame(tab_control, llama, settings, UiUtils.copy_to_clipboard)

        tab_control.addTab(self.frm_device, 'Device')
        tab_control.addTab(frm_images, 'Firmware Images')
        tab_control.addTab(frm_logs, 'Manage Logs')
        tab_control.addTab(frm_process_logs, 'Process Logs')
        tab_control.addTab(frm_capture, "Capture")
        tab_control.addTab(frm_websocket, "Monitor Websocket")

        glass_commands = get_default_commands()
        print("Command types " + str(", ".join(glass_commands.get_cmd_attribute_set("target"))))

        # Bind our alias to the device output frame
        self.output_frame_delegate = self.frm_device.output_frame

        self.resize(1400, 900)


class Program:
    """
    Top level container for app life-cycle.
    """

    def __init__(self):
        self.app = QApplication.instance() or QApplication(sys.argv)
        self.app.setApplicationName("Glass Workbench")
        UiUtils(self.app)  # Ensures service locator is populated

        self.settings = GlassUiSettings()
        self.llama = ll.LlamaDevice(self.settings.ip, vpn_check=False)

        self.glass_ui = GlassUI(self.settings, self.llama)

        print(f"Python version: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}", flush=True)
        import PySide6
        print(f"PySide6 version: {PySide6.__version__}", flush=True)

        # Exit handler - doesn't get around the Pycharm stop/restart instantly stopping program.
        atexit.register(self.exit_handler)

    def reserialise_commands(self):
        """
        Utility to convert the commands back to Python source (where you may need to add a parameter)
        """
        import glass_commands
        text = glass_commands.cmds_reserialise()
        UiUtils.copy_to_clipboard(text)
        print(text)

    def run(self):
        """
        Show the main window and run the Qt event loop.
        """
        self.glass_ui.show()
        return self.app.exec()

    def exit_handler(self):
        print("Exit - save settings")
        self.settings.save()


if __name__ == '__main__':
    sys.exit(Program().run())
