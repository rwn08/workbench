import datetime
import tkinter as tk
import tkinter.messagebox
from tkinter.ttk import Button

from glass_vnc import GlassVnc
from glassuisettings import GlassUiSettings
from llama_device import LlamaDevice
from ui.drop_menu_button import DropMenuButton
from ui.tooltip import Tooltip
from ui.ui_components import WbWindow, get_resource_path
from ui.tk_utils import TkUtils

"""
NOTE: For ANDROID/Adb shell events (not yet needed) this is a good reference:
    https://stackoverflow.com/questions/7789826/adb-shell-input-events
"""


class KeyEntry:
    def __init__(self, key, time):
        self.key = key
        self.time = time

    def as_code(self, current_base: datetime.datetime):
        interval = self.time - current_base
        msec = int(interval.total_seconds() * 1000)
        return 'script.add_step(ScriptKey("' + self.key + '", delay_ms=' + str(msec) + '))'


class RemoteControl(WbWindow):
    """
    A window showing the Glass remote control.
    """
    TAG_NAME = "Remote"

    def on_devices_pre_open(self, drop_button):
        m = drop_button.get_menu()

        m.delete(0, tk.END)

        if not self.recording:
            m.add_command(label="Record", command=self.click_record)
        else:
            m.add_command(label="Reset recording", command=self.click_record)
            m.add_command(label="Stop recording", command=self.click_recording_stop)
        if self.base_time and len(self.keys) > 0:
            m.add_separator()
            m.add_command(label="Copy recording to clipboard", command=self.click_recording_save_to_clipboard)

    def click_record(self):
        self.keys.clear()
        self.base_time = datetime.datetime.now()
        self.recording = True

    def click_recording_stop(self):
        self.recording = False

    def click_recording_save_to_clipboard(self):
        current_base = self.base_time
        text = []
        for key in self.keys:  # type: KeyEntry
            text.append(key.as_code(current_base))
            current_base = key.time

        TkUtils.copy_to_clipboard("\n".join(text))

    def __init__(self, root, llama: LlamaDevice, win_id, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("Remote")

        image_width, image_height = 177, 640
        self.set_size(image_width, image_height)
        self.resizable(False, False)

        # Key recording
        self.base_time = None  # Must be instantiated for recording in progress
        self.recording = False
        self.keys = []

        from PIL import ImageTk, Image

        image_path = get_resource_path("glass_remote_640.png")
        print("IMAGE: " + image_path)

        # https://stackoverflow.com/questions/67846382/tkinter-ttk-multiple-elements-in-a-clickable-area

        # Display image on a Label widget.
        img = ImageTk.PhotoImage(Image.open(image_path).resize((image_width, image_height)))
        lbl = tk.Label(self, image=img)
        lbl.img = img  # Keep a reference in case this code put is in a function.
        lbl.place(relx=0.5, rely=0.5, anchor='center')  # Place label in center of parent.

        extras_button = DropMenuButton(self, pre_open_command=self.on_devices_pre_open, direction="U")
        extras_button.place(relx=0.99, rely=0.99, anchor=tk.SE)

        Tooltip(extras_button, wait_time=1000,
                text="Experimental new feature to record key presses and create automation script events. See /src/scripts for examples")

        self.bind("<KeyRelease>", self.key_up)
        lbl.bind("<Button-1>", self.remote_clicked)

    def send_key(self, key_name):
        """
        Send a key to Glass via VNC.
        Review: Is it slow to instantiate new VNC for each key? (Mac seems fine). Would VNC timeout if we retained it?

        GlassVnc can timeout (throw) - TimeoutError: [Errno 60] Operation timed out

        @param key_name: see glass_vnc.py
        @return:
        """
        if self.recording:
            self.keys.append(KeyEntry(key_name, datetime.datetime.now()))
        try:
            glass_vnc = GlassVnc(self.llama.ip, timeout=3.0)
            glass_vnc.send_key(key_name)
        except TimeoutError:
            tkinter.messagebox.showerror("Error", "Sending key timed-out.\nCheck Glass IP or network.")
        except OSError:
            tkinter.messagebox.showerror("Error", "Sending key reported host is down.\nCheck Glass IP or network.")

    def key_up(self, e):
        """
        Respond to any keypress (PC keyboard key) on the window and send the appropriate remote keypress to Glass.
        @param e:
        @return:
        """
        # print('Key:', e.keysym)
        keysym = e.keysym.upper()

        key = GlassVnc.keyboard_to_remote_key(keysym)
        self.send_key(key)

    key_hotspots = [
        {
            "x": 24,
            "y": 75,
            "key": "POWER"
        },
        {
            "x": 122,
            "y": 77,
            "key": "RGBY"
        },
        {
            "x": 21,
            "y": 127,
            "key": "QAM"
        },
        {
            "x": 72,
            "y": 125,
            "key": "PLAY"
        },
        {
            "x": 123,
            "y": 125,
            "key": "MUTE"
        },
        {
            "x": 66,
            "y": 177,
            "key": "UP"
        },
        {
            "x": 18,
            "y": 226,
            "key": "LEFT"
        },
        {
            "x": 70,
            "y": 225,
            "key": "SELECT"
        },
        {
            "x": 119,
            "y": 226,
            "key": "RIGHT"
        },
        {
            "x": 72,
            "y": 274,
            "key": "DOWN"
        },
        {
            "x": 16,
            "y": 323,
            "key": "BACK"
        },
        {
            "x": 68,
            "y": 323,
            "key": "HOME"
        },
        {
            "x": 117,
            "y": 323,
            "key": "VOLPLUS"
        },
        {
            "x": 19,
            "y": 375,
            "key": "RECORD"
        },
        {
            "x": 70,
            "y": 374,
            "key": ""
        },
        {
            "x": 117,
            "y": 375,
            "key": "VOLMINUS"
        },
        {
            "x": 26,
            "y": 422,
            "key": "1"
        },
        {
            "x": 75,
            "y": 422,
            "key": "2"
        },
        {
            "x": 124,
            "y": 422,
            "key": "3"
        },
        {
            "x": 23,
            "y": 469,
            "key": "4"
        },
        {
            "x": 75,
            "y": 470,
            "key": "5"
        },
        {
            "x": 120,
            "y": 470,
            "key": "6"
        },
        {
            "x": 25,
            "y": 520,
            "key": "7"
        },
        {
            "x": 74,
            "y": 520,
            "key": "8"
        },
        {
            "x": 119,
            "y": 521,
            "key": "9"
        },
        {
            "x": 73,
            "y": 568,
            "key": "0"
        },

    ]

    def remote_clicked(self, event):
        """
        Given a click somewhere on the remote (image), traverse the list of hotspots and send an appropriate keypress.
        @param event:
        @return:
        """
        # If you want to update the graphic to a new remote or rescale it, uncomment these lines and click on the remote
        # image to grab (via console) the coordinates (as JSON object) => code generation.
        # print('{')
        # print('  "x": ' + str(event.x) + ", ")
        # print('  "y": ' + str(event.y) + ", ")
        # print('  "key": ""')
        # print('},')

        x = event.x
        y = event.y
        key_size = 42

        for key in self.key_hotspots:
            key_x = key.get("x")
            key_y = key.get("y")
            if key_x <= x <= key_x + key_size:
                if key_y <= y <= key_y + key_size:
                    self.send_key(key.get("key"))
                    break
