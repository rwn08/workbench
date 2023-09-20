import tkinter as tk
import tkinter.messagebox
from tkinter import *
from tkinter import ttk

import glass_commands as glass
import llama_device as ll
from glassuisettings import GlassUiSettings
from ui.capture_frame import CaptureFrame
from ui.device_frame import DeviceFrame
from ui.images_frame import ImagesFrame
from ui.logs_frame import LogsFrame
from ui.process_logs_frame import ProcessLogsFrame


class GlassUI:
    """
    FEATURE: Tab: Screen capture?
    You can capture screen by jumping to the "Screen Gateway" (under Go menu item), but
    it's a visual feature that would demo well (and prob not hard to implement). Could
    add this to it's own "tab" in the main ui.

    FEATURE: Tab: WebSocket monitor
    Import the existing (David's) WS code to monitor a WS in a similar way to the
    main commands on the "device" tab. This would require a variation of the "process_command_async"
    in the llama_device.py module to monitor (receive text line output) from a long running process.

    FEATURE: Realtime monitor of logs (tail -f feeding a non-terminating process)
    Like WS above - maybe in its own tab allowing you real-time monitoring os certain/selected?
    log files. Has the same requirement for a long running process method.

    FEATURE: ZIP logs (with mac address so format is similar to downloaded logs (for uploading pulled logs to Jira)
    Maybe in the Manage Logs tab (when you've just downloaded them) - ZIP-up your logs (naming the files with time and MAC)
    for upload to Jira.

    FEATURE: List of search items (greps) to highlight in imported logs.
    """

    """
    Future: 
    Button colors - ttk styles don't play well with Mac, bk doesn't work although foreground does.
    """

    # TODO: Button to download both llama and cherry logs on "Manage" page
    # TODO: Pull in MARK, GOOD, BAD, OK, FIX.ME tokens as line annotations (VS Code TodoTree plugin)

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
        self.llama.ip = ip
        self.settings.set(self.settings.IP, ip)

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
            self.settings.save()
            self.root.destroy()

    def donothing(self, alias=""):
        # TODO: Remove me
        win = Toplevel(self.root)
        button = Button(win, text="Do nothing button: " + alias)
        button.pack()

    @staticmethod
    def dialog_about():
        # TODO: Add detail for About box
        tk.messagebox.showinfo("showinfo", "Glass Workbench\n2023")

    def copy_to_clipboard(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

    def restart_glass(self):
        self.llama.process_glass_alias_async("LlamaRestart")

    def restart_cherry(self):
        self.llama.cherry_restart()

    # GO Menu
    def go_apps_gateway(self):
        self.llama.process_glass_alias_async("AppservicedGateway")

    def go_screen_gateway(self):
        self.llama.process_glass_alias_async("ScreenGateway")

    def go_web_inspector(self):
        self.llama.process_glass_alias_async("WebInspector")

    def go_rdk_portal(self):
        self.llama.process_glass_alias_async("LaunchRdkPortal")

    def go_rdk_logs_portal(self):
        self.llama.process_glass_alias_async("RDKAnalyticsPortal")

    def go_omnia(self):
        self.llama.process_glass_alias_async("LaunchOmnia")

    def __init__(self, settings, root, llama):
        self.settings = settings
        self.root = root
        self.llama = llama

        llama.callback_ssh_timeout = self.ssh_timeout

        # UI =======================================================
        root.title("Glass Workbench")
        root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Menu =====
        menubar = Menu(root)

        file_menu = Menu(menubar, tearoff=0)

        # destroy DOESN'T trigger the on_closing fn
        file_menu.add_command(label="Exit", command=self.on_closing)
        menubar.add_cascade(label="File", menu=file_menu)

        # edit_menu = Menu(menubar, tearoff=0)
        # edit_menu.add_command(label="Delete (TODO)", command=self.donothing)
        # edit_menu.add_command(label="Select All (TODO)", command=self.donothing)
        # menubar.add_cascade(label="Edit", menu=edit_menu)

        device_menu = Menu(menubar, tearoff=0)
        device_menu.add_command(label="Restart Glass", command=self.restart_glass)
        device_menu.add_command(label="Restart Live", command=self.restart_cherry)
        menubar.add_cascade(label="Device", menu=device_menu)

        device_menu = Menu(menubar, tearoff=0)
        device_menu.add_command(label="Appserviced Gateway", command=self.go_apps_gateway)
        device_menu.add_command(label="Screen Gateway", command=self.go_screen_gateway)
        device_menu.add_command(label="Web Inspector", command=self.go_web_inspector)
        device_menu.add_separator()
        device_menu.add_command(label="RDK Portal (images)", command=self.go_rdk_portal)
        device_menu.add_command(label="RDK Analytics Portal (logs)", command=self.go_rdk_logs_portal)
        device_menu.add_command(label="Omnia", command=self.go_omnia)
        menubar.add_cascade(label="Go", menu=device_menu)

        help_menu = Menu(menubar, tearoff=0)
        # help_menu.add_command(label="Help Index", command=self.donothing)
        help_menu.add_command(label="About...", command=self.dialog_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        # Don't think you can get rid of the Python menu item
        # menubar.delete(0)

        root.config(menu=menubar)
        frm_main = ttk.Frame(root, padding=10)
        frm_main.pack(side=tk.TOP, expand=True, fill=tk.BOTH)

        # bg = "red"  # debug
        bg = ""  # Needs to be string

        # IP ========================================================================
        ip_frame = Frame(frm_main, bg=bg, padx=10, pady=10)
        ttk.Label(ip_frame, text="Glass IP").grid(column=0, row=0, sticky=tk.W)

        entry = ttk.Entry(ip_frame)
        entry.grid(column=1, row=0, columnspan=2)
        entry.insert(0, settings.get(settings.IP))
        # This fires AFTER the entry is updated! - just what we need.
        # All event bindings here: https://python-course.eu/tkinter/events-and-binds-in-tkinter.php
        entry.bind("<KeyRelease>", self.key_ip)

        ip_frame.pack(side=tk.TOP)

        # PAGES =======

        # style = ttk.Style()
        # # style.configure("BW.TNotebook", foreground="black", background="blue")
        # style.configure("BW.TNotebook", foreground="black")
        tabControl = ttk.Notebook(frm_main, style="BW.TNotebook", padding=10)
        # style2 = ttk.Style()
        # style2.configure("BW.TFrame", foreground="black", background="green")

        frm_device = DeviceFrame(tabControl, llama, settings, self.copy_to_clipboard)
        frm_logs = LogsFrame(tabControl, llama, settings)
        frm_process_logs = ProcessLogsFrame(tabControl, llama, settings)
        frm_images = ImagesFrame(tabControl, llama, settings)
        frm_capture = CaptureFrame(tabControl, llama, settings)

        frm_device.pack(fill='both', expand=True)
        frm_logs.pack(fill='both', expand=True)
        frm_process_logs.pack(fill='both', expand=True)
        frm_images.pack(fill='both', expand=True)
        frm_capture.pack(fill='both', expand=True)

        tabControl.add(frm_device, text='Device')
        tabControl.add(frm_logs, text='Manage Logs')
        tabControl.add(frm_process_logs, text='Process Logs (WIP)')
        tabControl.add(frm_images, text='Images')
        tabControl.add(frm_capture, text="Capture")

        tabControl.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        w, h = frm_device.grid_size()

        print(f"{w} + {h}")

        glass_commands = glass.get_default_commands()
        print("Command types " + str(", ".join(glass_commands.get_cmd_attribute_set("target"))))


class Program:
    """
    Top level container for app life-cycle/tkInter.
    """

    def __init__(self):
        self.root = Tk()
        self.settings = GlassUiSettings()
        self.llama = ll.LlamaDevice(self.settings.ip, vpn_check=False)

        self.glass_ui = GlassUI(self.settings, self.root, self.llama)

        # Regenerate the cmds source if needed (e.g. inserting a new param)
        # text = glass.cmds_reserialise()
        # self.root.clipboard_clear()
        # self.root.clipboard_append(text)
        # print(text)

    def run(self):
        """
        Trigger the tk event loop.
        """
        self.root.mainloop()


if __name__ == '__main__':
    Program().run()
