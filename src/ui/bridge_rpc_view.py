import tkinter as tk
from datetime import timedelta
from functools import partial
from tkinter import ttk, filedialog

from log_file import LogFile
from log_entry import LogEntry
from process_bridge import LogRpc, RpcType, RpcTypeFilter, serialise_log_items, serialise_log_items_as_json
from file_utils import get_project_root
from time_range import duration_longer_than_ms, TimeRange
from ui.object_listbox import ScrollingObjectListBox
from ui.output_frame import OutputFrame
from ui.ui_components import WbWindow
from ui.ui_tk_utils import tk_set_text


class BridgeRpcView(WbWindow):
    TAG_NAME = "BridgeRpcView"

    def time_range_to_icon(self, time_range: TimeRange):
        prefix = ""
        if time_range:
            duration = time_range.duration()
            if duration:
                if duration_longer_than_ms(duration, 500):
                    prefix = "🐌 "
                elif duration_longer_than_ms(duration, 50):
                    prefix = "🐢 "
        return prefix

    def selection_changed(self, event):
        # print("rpc selection changed: " + str(event))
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
        self.list_rules.listbox.empty()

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

                self.list_rules.listbox.add_object(item, prefix + " " + time + " " + req)

    def save_as(self, type_filter, name=None, as_json=False):

        if as_json:
            text = serialise_log_items_as_json(self.log, type_filter)
        else:
            text = serialise_log_items(self.log, type_filter)
        if not name:
            name = "exported_events.txt"

        dir_path = get_project_root()
        file_path = filedialog.asksaveasfilename(initialdir=dir_path, initialfile=name, defaultextension='.txt')
        # Cancel produced '' path - which is False, but not None
        if not file_path:
            return None

        with open(file_path, mode="w") as file:
            file.write(text)

    def pick_filter(self, dummy):
        view_filter = self.combo_filter.get()
        if view_filter == "None":
            self.refresh_log_items(type_filter=RpcType.UNKNOWN)
        elif view_filter == "AS":
            self.refresh_log_items(type_filter=RpcType.AS_REQ)
        else:
            self.refresh_log_items(type_filter=RpcType.BRIDGE_REQ)

    def __init__(self, root, settings, llama, win_id, **kwargs):
        super().__init__(root, settings, llama, win_id, **kwargs)

        self.log: LogFile | None = None

        self.title("Bridge RPC Analysis")
        self.set_size(1000, 800)

        self.label_title = ttk.Label(self, text="")
        self.label_title.pack(side=tk.TOP, fill=tk.X, padx=10, pady=(10, 0))

        pane = ttk.Panedwindow(self, orient=tk.VERTICAL)
        pane.pack(fill=tk.BOTH, expand=True)
        self.pane = pane

        frm_1 = tk.Frame(pane)
        frm_1.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        pane.add(frm_1, weight=2)

        fm = frm_1

        self.list_rules = ScrollingObjectListBox(fm, width=50, height=5, exportselection=False, selectmode=tk.EXTENDED)
        self.list_rules.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.list_rules.bind('<<ListboxSelect>>', self.selection_changed)

        frm_exports = tk.Frame(fm)
        frm_exports.pack(side=tk.TOP, fill=tk.X, padx=10)
        fm = frm_exports

        self.label_filter_prompt = ttk.Label(fm, text="Filter:")
        self.label_filter_prompt.pack(side=tk.LEFT)
        self.combo_filter_list = list(["None", "Bridge", "AS"])
        self.combo_filter = ttk.Combobox(fm, values=self.combo_filter_list, state="readonly", width=12)
        self.combo_filter.pack(side=tk.LEFT, padx=(5, 20))
        self.combo_filter.bind("<<ComboboxSelected>>", self.pick_filter)

        self.button_export_as_only = ttk.Button(fm, text="Export AS requests",
                                                command=partial(self.save_as, RpcType.AS_REQ,
                                                                "exported_as_requests.txt"))
        self.button_export_as_only.pack(side=tk.LEFT)
        self.button_export_bridge = ttk.Button(fm, text="Export Bridge requests",
                                               command=partial(self.save_as, RpcType.BRIDGE_REQ,
                                                               "exported_bridge_requests.txt"))
        self.button_export_bridge.pack(side=tk.LEFT)
        self.button_export_all = ttk.Button(fm, text="Export ALL requests",
                                            command=partial(self.save_as, RpcType.UNKNOWN, "exported_all_requests.txt"))
        self.button_export_all.pack(side=tk.LEFT)

        self.button_json_export_all = ttk.Button(fm, text="JSON export ALL requests and responses",
                                            command=partial(self.save_as, RpcType.UNKNOWN, "json_exported_all_requests.txt", as_json=True))
        self.button_json_export_all.pack(side=tk.LEFT)

        # Bottom split view
        frm_2 = ttk.Frame(pane)
        frm_2.pack(side=tk.TOP)
        pane.add(frm_2)

        fm = frm_2

        # TODO: Show info
        #   Too busy - add tabs to interface

        # FRAME: Details -----------------
        self.frm_details = ttk.LabelFrame(fm, text="Details", padding=10)
        self.frm_details.pack(side=tk.TOP, padx=(10, 10), pady=10, fill=tk.BOTH)

        fm = self.frm_details
        self.label_success = ttk.Label(fm, text="")
        self.frm_time = ttk.Frame(fm, padding=(0, 5, 0, 5))

        fm = self.frm_time
        self.label_time_prompt = ttk.Label(fm, text="Response time: ")
        self.label_time = ttk.Label(fm, width=40, text="--:--")
        self.label_time_prompt.pack(side=tk.LEFT)
        self.label_time.pack(side=tk.LEFT)

        fm = self.frm_details
        self.label_req_line_prompt = ttk.Label(fm, text="Request log line")
        self.text_req_line = tk.Text(fm, height=3)
        self.label_resp_line_prompt = ttk.Label(fm, text="Response log line")
        self.text_resp_line = tk.Text(fm, height=3)

        # Layout ---
        self.label_success.pack(side=tk.TOP, fill=tk.X)
        self.frm_time.pack(side=tk.TOP, fill=tk.X)
        self.label_req_line_prompt.pack(side=tk.TOP, fill=tk.X)
        self.text_req_line.pack(side=tk.TOP, fill=tk.X)
        self.label_resp_line_prompt.pack(side=tk.TOP, fill=tk.X)
        self.text_resp_line.pack(side=tk.TOP, fill=tk.X)

        pane_detail = ttk.Panedwindow(frm_2, orient=tk.HORIZONTAL)
        pane_detail.pack(side=tk.TOP, expand=True, fill=tk.BOTH, padx=10, pady=(0, 10))
        fm = pane_detail

        self.text_req_rpc = OutputFrame(fm, self.settings, height=10, text="Request JSON")
        self.text_resp_rpc = OutputFrame(fm, self.settings, height=10, text="Response JSON")
        fm.add(self.text_req_rpc)
        fm.add(self.text_resp_rpc)
