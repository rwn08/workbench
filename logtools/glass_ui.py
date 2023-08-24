import pprint
import tkinter.messagebox
from tkinter import *
from tkinter import ttk

import llama_device as ll
import tkinter as tk
import json as json

from glassuisettings import GlassUiSettings
from ui.process_logs_frame import ProcessLogsFrame
from ui.device_frame import DeviceFrame
from ui.images_frame import ImagesFrame
from ui.logs_frame import LogsFrame

import glass_commands as glass


class GlassUI:
    """
    Tabs
        Screen capture
    """

    """
    Button colors - ttk styles don't play well with Mac, bk doesn't work although foreground does.
    """

    # FEATURE: Add Cherry details to SUMMARY button
    # FEATURE: Add colors to Video panel

    # TODO: Module parsing of Llama logs
    # TODO: WS monitor tab
    # TODO: Button to download both llama and cherry logs on "Manage" page

    # TODO: Pull in MARK, GOOD, BAD, OK, FIX.ME tokens as line annotations

    def focus_out_ip(self, val):
        """
        Focus out only fires when something else gets keyboard focus.
        So if you change IP value and exit this doesn't trigger (see key_ip)
        """
        print('focus out - disabled')
        return

    def key_ip(self, val):
        """
        Key handler for any change to the IP address field.
        """
        ip = val.get()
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
        tk.messagebox.showinfo("showinfo", "Glass UI\n2023")

    def copy_to_clipboard(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

    def restart_glass(self):
        self.llama.process_glass_alias_async("LlamaRestart")

    def restart_cherry(self):
        self.llama.process_glass_alias_async("RebootCherry")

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
        root.title("Glass UI")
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
        device_menu.add_command(label="Restart Live (FIXME)", command=self.restart_cherry)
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
        bg = None

        # IP ========================================================================
        ip_frame = Frame(frm_main, bg=bg, padx=10, pady=10)
        ttk.Label(ip_frame, text="Glass IP").grid(column=0, row=0, sticky=tk.W)
        # https://stackoverflow.com/questions/6548837/how-do-i-get-an-event-callback-when-a-tkinter-entry-widget-is-modified
        ip_var = StringVar()
        ip_var.trace("w", lambda name, index, mode, var=ip_var: self.key_ip(var))
        entry = ttk.Entry(ip_frame, textvariable=ip_var)
        entry.grid(column=1, row=0, columnspan=2)
        entry.insert(0, settings.get(settings.IP))
        entry.bind('<FocusOut>', self.focus_out_ip)
        # This fires BEFORE the entry is updated! - No good.
        # entry.bind('<Key>', key_ip)

        ip_frame.pack(side=tk.TOP)

        # PAGES =======

        style = ttk.Style()
        # style.configure("BW.TNotebook", foreground="black", background="blue")
        style.configure("BW.TNotebook", foreground="black")
        tabControl = ttk.Notebook(frm_main, style="BW.TNotebook", padding=10)
        style2 = ttk.Style()
        style2.configure("BW.TFrame", foreground="black", background="green")

        frm_device = DeviceFrame(tabControl, llama, settings, self.copy_to_clipboard)
        frm_logs = LogsFrame(tabControl, llama, settings)
        frm_process_logs = ProcessLogsFrame(tabControl, llama, settings)
        frm_images = ImagesFrame(tabControl, llama, settings)

        frm_device.pack(fill='both', expand=True)
        frm_logs.pack(fill='both', expand=True)
        frm_process_logs.pack(fill='both', expand=True)
        frm_images.pack(fill='both', expand=True)

        tabControl.add(frm_device, text='Device')
        tabControl.add(frm_logs, text='Manage Logs')
        tabControl.add(frm_process_logs, text='Process Logs (WIP)')
        tabControl.add(frm_images, text='Images')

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
        self.settings = GlassUiSettings()
        self.root = Tk()
        self.llama = ll.LlamaDevice(self.settings.ip, vpn_check=False)

        self.glass_ui = GlassUI(self.settings, self.root, self.llama)

        # Regenerate the cmds source if needed (e.g. inserting a new param)
        text = glass.cmds_reserialise()
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        print(text)

    def run(self):
        self.root.mainloop()


if __name__ == '__main__':
    Program().run()
