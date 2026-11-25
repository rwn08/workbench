import datetime

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QKeySequence
from PySide6.QtWidgets import QLabel, QMessageBox

from glass_vnc import GlassVnc
from llama_device import LlamaDevice
from ui.drop_menu_button import DropMenuButton
from ui.ui_components import WbWindow, get_resource_path
from ui.ui_utils import UiUtils

"""
NOTE: For ANDROID/Adb shell events (not yet needed) this is a good reference:
    https://stackoverflow.com/questions/7789826/adb-shell-input-events
"""

# Qt key -> the (Tk style) key symbol names that GlassVnc.keyboard_to_remote_key understands
_KEYSYM_NAMES = {
    Qt.Key.Key_Escape: "ESCAPE", Qt.Key.Key_Return: "RETURN", Qt.Key.Key_Enter: "RETURN",
    Qt.Key.Key_Backspace: "BACKSPACE", Qt.Key.Key_Slash: "SLASH", Qt.Key.Key_Equal: "EQUAL",
    Qt.Key.Key_Up: "UP", Qt.Key.Key_Down: "DOWN", Qt.Key.Key_Left: "LEFT", Qt.Key.Key_Right: "RIGHT",
    Qt.Key.Key_Space: "SPACE",
}


class KeyEntry:
    def __init__(self, key, time):
        self.key = key
        self.time = time

    def as_code(self, current_base: datetime.datetime):
        interval = self.time - current_base
        msec = int(interval.total_seconds() * 1000)
        return 'script.add_step(ScriptKey("' + self.key + '", delay_ms=' + str(msec) + '))'


class _RemoteImage(QLabel):
    """ The remote graphic - reports clicks in image coordinates """

    def __init__(self, owner, pixmap):
        super().__init__()
        self.owner = owner
        self.setPixmap(pixmap)
        self.setFixedSize(pixmap.size())

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            p = event.position().toPoint()
            self.owner.remote_clicked(p.x(), p.y())


class RemoteControl(WbWindow):
    """
    A window showing the Glass remote control.
    """
    TAG_NAME = "Remote"

    def on_devices_pre_open(self, drop_button):
        m = drop_button.get_menu()
        m.clear()

        if not self.recording:
            m.addAction("Record", self.click_record)
        else:
            m.addAction("Reset recording", self.click_record)
            m.addAction("Stop recording", self.click_recording_stop)
        if self.base_time and len(self.keys) > 0:
            m.addSeparator()
            m.addAction("Copy recording to clipboard", self.click_recording_save_to_clipboard)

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

        UiUtils.copy_to_clipboard("\n".join(text))

    def __init__(self, root, llama: LlamaDevice, win_id, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("Remote")

        image_width, image_height = 177, 640
        self.setFixedSize(image_width, image_height)

        # Key recording
        self.base_time = None  # Must be instantiated for recording in progress
        self.recording = False
        self.keys = []

        pixmap = QPixmap(get_resource_path("glass_remote_640.png")).scaled(
            image_width, image_height, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.remote_image = _RemoteImage(self, pixmap)
        self.remote_image.setParent(self)
        self.remote_image.move(0, 0)

        extras_button = DropMenuButton(self, pre_open_command=self.on_devices_pre_open, direction="U")
        extras_button.adjustSize()
        extras_button.move(image_width - extras_button.width() - 2, image_height - extras_button.height() - 2)
        extras_button.setToolTip("Experimental new feature to record key presses and create automation script "
                                 "events. See /src/scripts for examples")
        self.setFocus()

    def send_key(self, key_name):
        """
        Send a key to Glass via VNC.
        Review: Is it slow to instantiate new VNC for each key? (Mac seems fine). Would VNC timeout if we retained it?

        GlassVnc can timeout (throw) - TimeoutError: [Errno 60] Operation timed out

        @param key_name: see glass_vnc.py
        """
        if self.recording:
            self.keys.append(KeyEntry(key_name, datetime.datetime.now()))
        try:
            glass_vnc = GlassVnc(self.llama.ip, timeout=3.0)
            glass_vnc.send_key(key_name)
        except TimeoutError:
            QMessageBox.critical(self, "Error", "Sending key timed-out.\nCheck Glass IP or network.")
        except OSError:
            QMessageBox.critical(self, "Error", "Sending key reported host is down.\nCheck Glass IP or network.")

    def keyReleaseEvent(self, event):
        """
        Respond to any keypress (PC keyboard key) on the window and send the appropriate remote keypress to Glass.
        """
        if event.isAutoRepeat():
            return
        keysym = _KEYSYM_NAMES.get(event.key())
        if keysym is None:
            keysym = QKeySequence(event.key()).toString().upper()
        if not keysym:
            return
        self.send_key(GlassVnc.keyboard_to_remote_key(keysym))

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

    def remote_clicked(self, x, y):
        """
        Given a click somewhere on the remote (image), traverse the list of hotspots and send an appropriate keypress.
        """
        # If you want to update the graphic to a new remote or rescale it, add a print of x and y here and click on
        # the remote image to grab the coordinates (as JSON object) => code generation.
        key_size = 42

        for key in self.key_hotspots:
            key_x = key.get("x")
            key_y = key.get("y")
            if key_x <= x <= key_x + key_size:
                if key_y <= y <= key_y + key_size:
                    self.send_key(key.get("key"))
                    break
