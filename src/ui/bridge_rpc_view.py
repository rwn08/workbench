from functools import partial

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QGroupBox, QWidget, QPlainTextEdit,
                               QFileDialog)

from log_file import LogFile
from log_entry import LogEntry
from process_bridge import LogRpc, RpcType, RpcTypeFilter, serialise_log_items, serialise_log_items_as_json
from file_utils import get_project_root
from time_range import duration_longer_than_ms, TimeRange
from ui.choice_button import ChoiceButton
from ui.object_listbox import ObjectListBox
from ui.output_frame import OutputFrame
from ui.ui_components import WbWindow, WbSplitter
from ui.tk_ui_utils import tk_set_text


class BridgeRpcView(WbWindow):
    TAG_NAME = "BridgeRpcView"

    def time_range_to_icon(self, time_range: TimeRange):
        prefix = ""
        if time_range:
            duration = time_range.duration()
            if duration:
                if duration_longer_than_ms(duration, 5000):
                    prefix = "😱 "
                elif duration_longer_than_ms(duration, 500):
                    prefix = "🐌 "
                elif duration_longer_than_ms(duration, 50):
                    prefix = "🐢 "
        return prefix

    def selection_changed(self):
        selection = self.list_rules.get_selected()

        if len(selection) == 1:
            item: LogEntry = selection[0]

            tk_set_text(self.text_req_rpc, LogRpc.get_request(item))
            resp = LogRpc.get_linked_response(item)
            resp_text = None
            if resp:
                resp_text = LogRpc.get_response(resp)
            tk_set_text(self.text_resp_rpc, resp_text)

            time_range = LogRpc.get_response_timerange(item)
            duration_text = None

            if time_range:
                duration = time_range.duration()
                prefix = self.time_range_to_icon(time_range)
                duration_text = prefix + str(duration)
            tk_set_text(self.label_time, duration_text)

            tk_set_text(self.text_req_line, item.raw)
            resp_line = ""
            if resp:
                resp_line = resp.raw
            tk_set_text(self.text_resp_line, resp_line)

            code = LogRpc.get_result_code(item)
            code_text = str(code)
            tk_set_text(self.label_success, code_text)

    def set_log(self, log: LogFile):
        self.log = log
        tk_set_text(self.label_title, log.file_path)
        self.refresh_log_items()

    def refresh_log_items(self, type_filter: RpcType = RpcType.UNKNOWN):
        self.list_rules.empty()

        rpc_filter = RpcTypeFilter(type_filter)

        log = self.log
        for item in log.items:  # type: LogEntry
            if not rpc_filter.log_item_passes(item):
                continue

            prefix = "  "

            req = LogRpc.get_request(item)

            if req is not None:
                resp = LogRpc.get_linked_response(item)

                if resp is None:
                    prefix = "⚠️ "
                else:
                    result_code = LogRpc.get_result_code(resp)
                    prefix = result_code.icon(succeed_quietly=True)

                    time_range = LogRpc.get_response_timerange(item)
                    slow_icon = self.time_range_to_icon(time_range)
                    prefix += slow_icon
                time = item.short_time()

                self.list_rules.add_object(item, prefix + " " + time + " " + req)

    def save_as(self, type_filter, name=None, as_json=False):

        if as_json:
            text = serialise_log_items_as_json(self.log, type_filter)
        else:
            text = serialise_log_items(self.log, type_filter)
        if not name:
            name = "exported_events.txt"

        dir_path = get_project_root()
        import os
        file_path, _ = QFileDialog.getSaveFileName(self, "Save", os.path.join(dir_path, name))
        # Cancel produced '' path - which is False, but not None
        if not file_path:
            return None

        with open(file_path, mode="w") as file:
            file.write(text)

    def pick_filter(self, view_filter):
        if view_filter == "None":
            self.refresh_log_items(type_filter=RpcType.UNKNOWN)
        elif view_filter == "AS":
            self.refresh_log_items(type_filter=RpcType.AS_REQ)
        else:
            self.refresh_log_items(type_filter=RpcType.BRIDGE_REQ)

    def __init__(self, root, settings, llama, win_id, **kwargs):
        super().__init__(root, settings=settings, llama=llama, win_id=win_id, **kwargs)

        self.log: LogFile | None = None

        self.title("Bridge RPC Analysis")
        self.set_size(1000, 800)

        outer = QVBoxLayout(self)
        self.label_title = QLabel("")
        outer.addWidget(self.label_title)

        pane = WbSplitter(Qt.Orientation.Vertical)
        outer.addWidget(pane, 1)

        frm_1 = QWidget()
        top = QVBoxLayout(frm_1)
        self.list_rules = ObjectListBox(multi_select=True)
        self.list_rules.itemSelectionChanged.connect(self.selection_changed)
        top.addWidget(self.list_rules, 1)

        row = QHBoxLayout()
        row.addWidget(QLabel("Filter:"))
        self.combo_filter = QComboBox()
        self.combo_filter.addItems(["None", "Bridge", "AS"])
        self.combo_filter.setCurrentIndex(-1)
        self.combo_filter.textActivated.connect(self.pick_filter)
        row.addWidget(self.combo_filter)
        row.addStretch(1)
        export_choices = {
            "AS requests": partial(self.save_as, RpcType.AS_REQ, "exported_as_requests.txt"),
            "Bridge requests": partial(self.save_as, RpcType.BRIDGE_REQ, "exported_bridge_requests.txt"),
            "All requests": partial(self.save_as, RpcType.UNKNOWN, "exported_all_requests.txt"),
            "JSON - ALL requests and responses": partial(self.save_as, RpcType.UNKNOWN,
                                                         "json_exported_all_requests.txt", as_json=True)
        }
        self.button_export_choices = ChoiceButton(prompt="Export as...", entries=export_choices,
                                                  button_prompt="Export")
        row.addWidget(self.button_export_choices)
        top.addLayout(row)
        pane.add(frm_1, 2)

        # Bottom split view
        frm_2 = QWidget()
        bottom = QVBoxLayout(frm_2)

        frm_details = QGroupBox("Details")
        det = QVBoxLayout(frm_details)
        self.label_success = QLabel("")
        det.addWidget(self.label_success)
        row = QHBoxLayout()
        row.addWidget(QLabel("Response time: "))
        self.label_time = QLabel("--:--")
        row.addWidget(self.label_time, 1)
        det.addLayout(row)
        det.addWidget(QLabel("Request log line"))
        self.text_req_line = QPlainTextEdit()
        self.text_req_line.setMaximumHeight(64)
        det.addWidget(self.text_req_line)
        det.addWidget(QLabel("Response log line"))
        self.text_resp_line = QPlainTextEdit()
        self.text_resp_line.setMaximumHeight(64)
        det.addWidget(self.text_resp_line)
        bottom.addWidget(frm_details)

        pane_detail = WbSplitter(Qt.Orientation.Horizontal)
        self.text_req_rpc = OutputFrame(pane_detail, self.settings, text="Request JSON")
        self.text_resp_rpc = OutputFrame(pane_detail, self.settings, text="Response JSON")
        pane_detail.add(self.text_req_rpc)
        pane_detail.add(self.text_resp_rpc)
        bottom.addWidget(pane_detail, 1)
        pane.add(frm_2, 1)
