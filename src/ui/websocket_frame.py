from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QGroupBox, QPushButton, QComboBox, QLabel)

from ui.output_frame import OutputFrame
from ui.style_utils import STYLE_WARNING_BUTTON, apply_style
from ws_commands import as_ws_commands


class WebsocketFrame(QWidget):
    """
    Select and monitor a ws
    This is the Monitor Websocket frame/tab in the main UI.
    """
    line_received = Signal(str)

    def reset_output(self):
        self.output_frame.set_text("")

    def update_output(self, text):
        self.output_frame.append_text(text)

    def async_line_update(self, line):
        """
        Callback fn for the websocket monitor (called on the monitor's thread - hence a queued signal).
        """
        self.line_received.emit(line)

    def _append_line(self, line):
        print(line.replace('\n', ''))
        self.output_frame.append_text(line)

    def ws_start(self, api):
        import monitor_websocket
        if self.ws:
            self.ws.kill()
            self.reset_output()
            self.ws_stop.setEnabled(False)
            self.lb_status.setText("Stopped")

        # Hit start when nothing chosen on combo (api=="")
        if len(api) == 0:
            return

        port = 9005  # Default for AS
        # Fudge ascom interface
        if api.find("ascom") != -1:
            port = 9015

        self.ws = monitor_websocket.MonitorWebsocket(self.llama.ip, port=port, api=api, callback=self.async_line_update)
        self.ws.start()
        self.lb_status.setText("Monitoring: " + api)
        self.ws_stop.setEnabled(True)

    def click_ws_start_cmd(self):
        self.ws_start(self.ws_combo.currentText())

    def click_ws_stop(self):
        if self.ws:
            self.ws.kill()
        self.lb_status.setText("Stopped")
        self.ws_stop.setEnabled(False)

    def click_ws_sniff(self):
        port = 9005  # Default for AS
        api = "as/system/updates"

        import monitor_websocket
        monitor_websocket.SniffWebsocket(self.llama.ip, port=port, api=api, callback=self.async_line_update)

    def __init__(self, parent, llama, settings, copy_to_clipboard):
        super().__init__(parent)
        self.llama = llama
        self.settings = settings
        self.ws = None

        main = QHBoxLayout(self)

        left = QVBoxLayout()
        frm = QGroupBox("Websockets")
        frm_layout = QVBoxLayout(frm)

        frm_quick = QGroupBox("Common")
        quick_layout = QVBoxLayout(frm_quick)
        for text, api in (("apps/status", "as/apps/status"),
                          ("players/1/status", "as/players/1/status"),
                          ("players/2/status", "as/players/2/status"),
                          ("peripherals/cherry/status", "as/peripherals/cherry/status"),
                          ("system/updates", "as/system/updates")):
            bt = QPushButton(text)
            bt.clicked.connect(lambda _=False, a=api: self.ws_start(a))
            quick_layout.addWidget(bt)
        frm_layout.addWidget(frm_quick)

        self.ws_combo = QComboBox()
        self.ws_combo.addItems([cmd["cmd"] for cmd in as_ws_commands])
        frm_layout.addWidget(self.ws_combo)
        bt_ws_start_cmd = QPushButton("Start")
        bt_ws_start_cmd.setDefault(True)
        bt_ws_start_cmd.clicked.connect(self.click_ws_start_cmd)
        frm_layout.addWidget(bt_ws_start_cmd)

        self.ws_stop = QPushButton("Stop")
        apply_style(self.ws_stop, STYLE_WARNING_BUTTON)
        self.ws_stop.clicked.connect(self.click_ws_stop)
        self.ws_stop.setEnabled(False)
        frm_layout.addWidget(self.ws_stop)

        left.addWidget(frm)
        left.addStretch(1)
        main.addLayout(left)

        right = QVBoxLayout()
        self.lb_status = QLabel("Stopped")
        right.addWidget(self.lb_status)
        self.output_frame = OutputFrame(self, text="Output", settings=settings)
        self.output_frame.copy_to_clipboard = copy_to_clipboard
        right.addWidget(self.output_frame, 1)
        main.addLayout(right, 1)

        self.line_received.connect(self._append_line)

