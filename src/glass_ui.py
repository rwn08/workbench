import atexit
import json
import tkinter as tk
import tkinter.messagebox
from functools import partial
from json import JSONDecodeError
from tkinter import *
from tkinter import ttk

import llama_device as ll
from glass_commands import get_default_commands
from glassuisettings import GlassUiSettings
from ui.drop_menu_button import DropMenuButton
from search_rules import load_search_rules
from ui.capture_frame import CaptureFrame
from ui.device_frame import DeviceFrame
from ui.device_presets_view import DevicePresetsView
from ui.images_frame import ImagesFrame
from ui.logs_frame import LogsFrame
from ui.process_logs_frame import ProcessLogsFrame
from ui.remote_control import RemoteControl
from ui.script_view import ScriptView
from ui.ui_components import WbWindow
from ui.websocket_frame import WebsocketFrame
from ui.tk_ui_utils import tk_set_text
from ui.tk_utils import TkUtils


class GlassUI:
    """
    FEATURE: Realtime monitor of logs (tail -f feeding a non-terminating process)
    FEATURE: tail -f -n +1 {filename} - reads the while file then follows
    Like WS above - maybe in its own tab allowing you real-time monitoring os certain/selected?
    log files. Has the same requirement for a long running process method.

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

    # TODO: Tab groups of popular commands
    # TODO: Search in response pane
    # TODO: Summary panel along-side Glass IP (refresh button)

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
        self.update_ip(ip)

    def update_ip(self, ip):
        self.llama.ip = ip
        self.settings.set(self.settings.IP, ip)
        self.apply_known_ip_name(ip)

    def apply_known_ip_name(self, ip):
        """
        Sets the name of the preset device - if the IP is a known preset
        @param ip:
        @return:
        """
        name = ""
        presets = self.get_device_presets()
        for preset in presets:
            if preset.get("ip") == ip:
                name = preset.get("name")
                # name can be None
                break
        tk_set_text(self.ip_name_label, name)

    @staticmethod
    def ssh_timeout():
        """
        Callback function for ssh failures
        """
        tk.messagebox.showwarning("Warning",
                                  "Unable to communicate with Glass device. Please check the Glass IP.\n\nVPN "
                                  "use can also cause this.")

    def on_closing(self):
        """
        On app exit - check and save settings
        """
        if tk.messagebox.askokcancel("Quit", "Do you want to quit?"):
            # There is now an exit handler on Program (covers saving settings)
            self.root.destroy()

    def show_remote(self):
        # Ensure single instance
        win = RemoteControl.find_window(self.root, RemoteControl.TAG_NAME)
        if win:
            # Bring to front
            win.lift()
        else:
            self.remote = RemoteControl(self.root, self.llama, win_id=RemoteControl.TAG_NAME)

    def show_new_script_editor(self):
        ScriptView.new_script_window(self.root, self.settings, self.llama)

    def show_open_script_editor(self):
        ScriptView.open_script_window(self.root, self.settings, self.llama)

    def on_device_presets_close_handler(self):
        print("on_device_presets_close_handler - saving")
        self.settings.save()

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

    @staticmethod
    def dialog_about():
        tk.messagebox.showinfo("About",
                               "Glass Workbench\n2024\n\nhttps://wiki.at.sky/display/~RWN08/Glass+Workbench")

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
        overwrite = not append
        # TODO: rename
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
                    "AS HTTP methods (as reported by /as/methods) which have no build-in Workbench support:")
                count = 0
                for request in requests_node:
                    url = request.get("url")
                    method = request.get("method")
                    if url and method != "WS":
                        found = get_default_commands().get_cmd_name_list(attribute="command", value=url,
                                                                         exact_match=False)
                        if not found:
                            count += 1
                            self.set_output_text(url, append=True)

                self.set_output_text("Total: " + str(count), append=True)

            except JSONDecodeError as error:
                self.set_output_text(error)
        else:
            self.set_output_text(response.get_text(), response.is_json())

    def check_debug_ssh(self):
        """
        Switch to Device tab and run command - outputting to window
        @return:
        """
        self.tab_control.select(self.frm_device)
        self.frm_device.run_glass_cmd_alias("TestSsh")

    def ws_print(self, text):
        print(text)

    def run_alias(self, alias: str):
        self.llama.run_glass_command_by_alias(alias)

    def set_device_preset(self, index):
        print("Preset " + str(index))
        preset = self.get_device_presets()[index]

        ip = preset.get("ip")
        name = preset.get("name")

        tk_set_text(self.ip_entry, ip)
        tk_set_text(self.ip_name_label, name)
        self.update_ip(ip)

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

    def get_device_presets(self):
        presets = self.settings.get(GlassUiSettings.PRESET_DEVICES, default=[])
        return presets

    def __init__(self, settings, root, llama):
        self.device_presets_view = None
        self.settings = settings
        self.root = root
        self.llama = llama
        self.remote = None

        llama.callback_ssh_timeout = self.ssh_timeout

        # UI =======================================================
        root.title("Glass Workbench")
        root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Menu =====
        menubar = Menu(root)

        file_menu = Menu(menubar, tearoff=0)
        menu = file_menu
        # destroy DOESN'T trigger the on_closing fn
        menu.add_separator()
        menu.add_command(label="Exit", command=self.on_closing)
        menubar.add_cascade(label="File", menu=file_menu)

        device_menu = Menu(menubar, tearoff=0)
        menu = device_menu
        menu.add_command(label="Restart Glass", command=self.restart_glass)
        menu.add_command(label="Restart Live", command=self.restart_cherry)
        menu.add_separator()

        llama_menu = Menu(menubar)
        menu = llama_menu
        menu.add_command(label="Standby", command=self.glass_standby)
        menu.add_command(label="Deep sleep", command=self.glass_deep_sleep)
        menu.add_command(label="Light sleep", command=self.glass_light_sleep)
        menu.add_command(label="On", command=self.glass_on)
        # FIXME: llama_menu.add_command(label="Wake on LAN (experimental)", command=self.glass_wake_on_lan)
        device_menu.add_cascade(label="Llama", menu=llama_menu)

        cherry_menu = Menu(menubar)
        menu = cherry_menu
        menu.add_command(label="Wipe for pairing", command=self.wipe_cherry)

        device_menu.add_cascade(label="Cherry", menu=cherry_menu)
        menubar.add_cascade(label="Device", menu=device_menu)

        view_menu = Menu(menubar, tearoff=0)
        menu = view_menu
        menu.add_command(label="Remote control", command=self.show_remote)
        menu.add_separator()
        menubar.add_cascade(label="View", menu=view_menu)

        scripting_menu = Menu(menubar, tearoff=0)
        menu = scripting_menu
        menu.add_command(label="New script...", command=self.show_new_script_editor)
        menu.add_command(label="Open script...", command=self.show_open_script_editor)
        menu.add_separator()
        menubar.add_cascade(label="Scripting", menu=scripting_menu)

        trouble_menu = Menu(menubar, tearoff=0)
        menu = trouble_menu
        menu.add_command(label="SSH remove device", command=self.remove_ssh_key)
        menu.add_command(label="Test/debug SSH connection to Llama", command=self.check_debug_ssh)
        menu.add_command(label="Cherry restart ADB", command=self.restart_adb)
        # OPTION: AS get methods
        menu.add_separator()
        menu.add_command(label="Report on unsupported AS commands", command=self.report_as_commands)
        menubar.add_cascade(label="Troubleshoot", menu=trouble_menu)

        go_menu = Menu(menubar, tearoff=0)
        menu = go_menu
        menu.add_command(label="Appserviced Gateway", command=partial(self.run_alias, "AppservicedGateway"))
        menu.add_command(label="Screen Gateway", command=partial(self.run_alias, "ScreenGateway"))
        menu.add_command(label="Web Inspector", command=partial(self.run_alias, "WebInspector"))
        menu.add_separator()
        menu.add_command(label="Pathway", command=partial(self.run_alias, "Pathway"))
        menu.add_command(label="RDK Portal (images)", command=partial(self.run_alias, "LaunchRdkPortal"))
        menu.add_command(label="RDK Analytics Portal (logs)",
                         command=partial(self.run_alias, "RDKAnalyticsPortal"))
        menu.add_command(label="Omnia", command=partial(self.run_alias, "LaunchOmnia"))
        menu.add_separator()
        menu.add_command(label="QMS3", command=partial(self.run_alias, "QMS3"))
        menu.add_command(label="ASDAQ", command=partial(self.run_alias, "ASDAQ"))
        menu.add_command(label="Monitoring and Support Dashboard",
                         command=partial(self.run_alias, "MonitoringDashboard"))
        menu.add_command(label="Q Services Browser", command=partial(self.run_alias, "QServicesBrowser"))
        menubar.add_cascade(label="Go", menu=go_menu)

        help_menu = Menu(menubar, tearoff=0)
        menu = help_menu
        menu.add_command(label="About...", command=self.dialog_about)
        menu.add_separator()
        menu.add_command(label="Glass Workbench Home Wiki", command=partial(self.run_alias, "WorkbenchHome"))
        menubar.add_cascade(label="Help", menu=help_menu)

        # Don't think you can get rid of the Python menu item
        # menubar.delete(0)

        root.config(menu=menubar)
        frm_main = ttk.Frame(root, padding=10)
        frm_main.pack(side=tk.TOP, expand=True, fill=tk.BOTH)

        # bg = "red"  # debug
        bg = ""  # Needs to be string

        # IP ========================================================================
        ip_frame = ttk.Frame(frm_main)
        ttk.Label(ip_frame, text="Glass IP", font=("Arial", 16), padding=5).grid(column=0, row=0, sticky=tk.W)
        from tkinter import font
        # Can't use the builtin font aliases in tuples (e.g. inc size): TkDefaultFont, TkFixedFont
        mono_font = tk.font.nametofont("TkFixedFont").copy()
        mono_font.configure(size=14)
        self.ip_entry = ttk.Entry(ip_frame, font=mono_font)
        self.ip_entry.grid(column=1, row=0, columnspan=2)
        ip = settings.get(settings.IP)
        self.ip_entry.insert(0, ip)
        # This fires AFTER the entry is updated! - just what we need.
        # All event bindings here: https://python-course.eu/tkinter/events-and-binds-in-tkinter.php
        self.ip_entry.bind("<KeyRelease>", self.key_ip)

        self.ip_name_label = ttk.Label(ip_frame, text="<known>", font="TkSmallCaptionFont")
        self.ip_name_label.grid(column=1, row=1, sticky=tk.W)

        self.apply_known_ip_name(ip)

        ip_frame.pack(side=tk.TOP, padx=10, pady=10)

        # Preset devices menu
        self.bt_pop = DropMenuButton(ip_frame, pre_open_command=self.on_devices_pre_open)
        self.bt_pop.grid(column=3, row=0, ipadx=0)

        # PAGES =======

        # style = ttk.Style()
        # # style.configure("BW.TNotebook", foreground="black", background="blue")
        # style.configure("BW.TNotebook", foreground="black")
        tab_control = ttk.Notebook(frm_main, style="BW.TNotebook", padding=10)
        self.tab_control = tab_control
        # style2 = ttk.Style()
        # style2.configure("BW.TFrame", foreground="black", background="green")

        frm_device = DeviceFrame(tab_control, llama, settings, TkUtils.copy_to_clipboard)
        self.frm_device = frm_device  # persist a ref, so we can switch tabs
        frm_logs = LogsFrame(tab_control, llama, settings)
        frm_process_logs = ProcessLogsFrame(tab_control, llama, settings)
        frm_images = ImagesFrame(tab_control, llama, settings)
        frm_capture = CaptureFrame(tab_control, llama, settings)
        frm_websocket = WebsocketFrame(tab_control, llama, settings, TkUtils.copy_to_clipboard)

        frm_device.pack(fill='both', expand=True)
        frm_logs.pack(fill='both', expand=True)
        frm_process_logs.pack(fill='both', expand=True)
        frm_images.pack(fill='both', expand=True)
        frm_capture.pack(fill='both', expand=True)
        frm_websocket.pack(fill='both', expand=True)

        tab_control.add(frm_device, text='Device')
        tab_control.add(frm_images, text='Firmware Images')
        tab_control.add(frm_logs, text='Manage Logs')
        tab_control.add(frm_process_logs, text='Process Logs')
        tab_control.add(frm_capture, text="Capture")
        tab_control.add(frm_websocket, text="Monitor Websocket")

        tab_control.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        w, h = frm_device.grid_size()

        print(f"Device frame w={w} + h={h}")

        glass_commands = get_default_commands()
        print("Command types " + str(", ".join(glass_commands.get_cmd_attribute_set("target"))))

        # Bind our alias to the device output frame
        self.output_frame_delegate = frm_device.output_frame


class Program:
    """
    Top level container for app life-cycle/tkInter.
    """

    def __init__(self):
        self.root = Tk()
        TkUtils(self.root)  # Ensures service locator is populated

        self.settings = GlassUiSettings()
        self.llama = ll.LlamaDevice(self.settings.ip, vpn_check=False)

        self.glass_ui = GlassUI(self.settings, self.root, self.llama)

        # Exit handler - doesn't get around the Pycharm stop/restart instantly stopping program.
        atexit.register(self.exit_handler)

        # Regenerate the cmds source if needed (e.g. inserting a new param)
        # self.reserialise_commands(self)

    def reserialise_commands(self):
        """
        Utility to convert the commands back to Python source (where you may need to add a parameter)
        """
        text = glass.cmds_reserialise()
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        print(text)

    def run(self):
        """
        Trigger the tk event loop.
        """
        self.root.mainloop()

    def exit_handler(self):
        print("Exit - save settings")
        self.settings.save()


if __name__ == '__main__':
    Program().run()
