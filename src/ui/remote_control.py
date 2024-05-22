import tkinter as tk
import tkinter.messagebox

from glass_vnc import GlassVnc
from llama_device import LlamaDevice
from ui.ui_components import WbWindow, get_resource_path


class RemoteControl(WbWindow):
    """
    A window showing the Glass remote control.
    """
    TAG_NAME = "Remote"

    def __init__(self, root, llama: LlamaDevice, win_id, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("Remote")

        image_width, image_height = 177, 640
        self.set_size(image_width, image_height)

        from PIL import ImageTk, Image

        image_path = get_resource_path("glass_remote_640.png")
        print("IMAGE: " + image_path)

        # https://stackoverflow.com/questions/67846382/tkinter-ttk-multiple-elements-in-a-clickable-area

        # Display image on a Label widget.
        img = ImageTk.PhotoImage(Image.open(image_path).resize((image_width, image_height)))
        lbl = tk.Label(self, image=img)
        lbl.img = img  # Keep a reference in case this code put is in a function.
        lbl.place(relx=0.5, rely=0.5, anchor='center')  # Place label in center of parent.

        self.bind("<KeyRelease>", self.key_up)
        self.bind_all("<Button-1>", self.remote_clicked)

    def send_key(self, key_name):
        """
        Send a key to Glass via VNC.
        Review: Is it slow to instantiate new VNC for each key? (Mac seems fine). Would VNC timeout if we retained it?

        GlassVnc can timeout (throw) - TimeoutError: [Errno 60] Operation timed out

        @param key_name: see glass_vnc.py
        @return:
        """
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
