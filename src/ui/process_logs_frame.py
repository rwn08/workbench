import os.path
from pathlib import Path
import tkinter
import tkinter as tk
import webbrowser
from datetime import timedelta
from tkinter import ttk, messagebox, filedialog

from glassuisettings import GlassUiSettings
from log_entry import LogEntry
from process_bridge import process_bridge, dump_bridge
from llama_device import LlamaDevice
from .datetime_widget import DateTimeWidget
from .object_listbox import ObjectListBox
from .path_widget import PathWidget
import log_file as log_file
import log_file_llama as log_llama
import log_file_cherry as log_cherry
from time_range import TimeRange
from .style_utils import set_buttons_enable, STYLE_TOGGLE_BUTTON
from ui.bridge_rpc_view import BridgeRpcView
from .tk_utils import TkUtils


class ProcessLogsFrame(ttk.Frame):
    """
    Page for processing logs.

    # Feature: Operations on list of imported logs; highlight, filter
    # FEATURE: Create marks (x key), fatal, signal 9...
    These features are quite close.
    There is already a mechanism to mark LogEntries as highlighted - the HTML export uses
    this to add some colours (probably needs review).
    We could use this (or a similar mechanism) to:
    1. Lay down a set of markers in the logs (App starts/ends, Home keys, 4444, Avahi restarts etc)
    2. User defined - your preferences for 'greps' - ideally imported from file, with the option to select from a list.

    # FEATURE: Log summary panel - when selected in the process logs tab, see some basic info
    about the selected log (WIP):
    DONE
        start
        end,
        entries,
        masked,
    ADD:
        events

    TODO: Move modules to list box
    TODO: Import a set of greps
    """

    def update_output(self, text):
        """
        Over-write the output window
        """
        self.text_output.delete(1.0, tk.END)
        self.text_output.insert(1.0, text)

    def async_line_update(self, line):
        """
        This is the callback fn for the log download (async) functions as debug lines appear from STDOUT we echo them.
        """
        non_cr_line = line.replace('\n', '')
        print(non_cr_line)
        self.text_output.insert(tk.END, line)
        self.text_output.see(tk.END)
        self.text_output.update()

    def add_log(self, log):
        """
        Add an imported log to the list of logs
        """
        self.frm_logs_list.add_log(log)

    def click_glass_import(self):
        """
        Glass import from the PATH
        """
        print("click_glass_import")

        llama_logs = log_file.LogFile.combine_logs(folder_path=self.text_path.get_folder(),
                                                   log_class=log_llama.LogFileLlama)
        self.add_log(llama_logs)
        self.select_last()

    def select_last(self):
        """
        Auto-select the last item from the list of logs - and show summary
        """
        lb: ObjectListBox = self.list_logs
        lb.selection_clear(0, tk.END)
        lb.selection_set(tk.END)  # NOTE: This doesn't fire SELECTION CHANGED
        self.frm_logs_list.selection_changed(None)

        log = self.get_single_selected_log()
        if log:
            self.show_summary(log)

    def click_cherry_import(self):
        """
        Live import from the PATH
        """
        print("click_cherry_import")

        cherry_logs = log_file.LogFile.combine_logs(folder_path=self.text_path.get_folder(),
                                                    log_class=log_cherry.LogFileCherry)
        self.add_log(cherry_logs)
        self.select_last()

    def click_glass_file_import(self):
        """
        Live import selected file
        """
        print("click_llama_file_import")
        file_path = tk.filedialog.askopenfilename()
        if file_path:
            log = log_llama.LogFileLlama(file_path)
            self.add_log(log)
            self.select_last()

    def click_cherry_file_import(self):
        """
        Live import selected file
        """
        print("click_cherry_file_import")
        file_path = tk.filedialog.askopenfilename()
        if file_path:
            log = log_cherry.LogFileCherry(file_path)
            self.add_log(log)
            self.select_last()

    def smart_import_folder(self, folder_path):
        """
        Smart import from a single folder (traverse children on failure)
        """
        print("Smart test: ===> " + folder_path)

        logs = log_file.LogFile.smart_combine(folder_path)
        if logs:
            self.add_log(logs)
        else:
            dirlist = [item for item in os.listdir(folder_path) if os.path.isdir(os.path.join(folder_path, item))]
            for directory in dirlist:
                child_path = os.path.join(folder_path, directory)
                self.smart_import_folder(child_path)

    def click_smart_import(self):
        """
        Traverse folders under the PATH and identify folder log types and import accordingly

        Consider the following folders:
        /my_investigation/
            abcdef123000_llama_9am/
                logs/               <- Import this as a Llama log
            abcdef123000_llama_11am/
                logs/               <- Import this as a Llama log
            abcdef123001_cherry_10am/
                logs/               <- Import this as a Cherry log
        """
        print("click_smart_import")

        folder_path = self.text_path.get_folder()
        self.smart_import_folder(folder_path)

        self.select_last()

    def click_filter_modules(self):
        """
        HACK: TEST CODE - dumps lines from the selected module
        """
        module_name = self.module_entry.get()

        log = self.get_single_selected_log()

        lines = []
        if log:
            for line in log.items:
                if line.items.get("module") == module_name:
                    lines.append(line.raw)

        text = "\n".join(lines)
        self.text_modules.delete(1.0, tk.END)
        self.text_modules.insert(1.0, text)

    def on_logs_path_changed(self, path):
        """
        Save to settings when the path changes
        """
        if not path:
            return
        self.settings.set(self.settings.PROCESS_LOGS_PATH, path)

    def click_time_mask(self):
        """
        2023-08-08 02:00:04.155977
        """
        dt_start = self.earliest_entry.get_datetime()
        dt_end = self.latest_entry.get_datetime()
        import datetime

        if dt_start is None:
            tk.messagebox.showerror("Error", "Earliest time not a valid ISO time e.g. 2024-01-20 12:30:20.12")
            return
        if dt_start is None:
            tk.messagebox.showerror("Error", "Latest time not a valid ISO time e.g. 2024-01-20 12:30:20.12")
            return

        time_range = TimeRange(dt_start, end_time=dt_end)

        log = self.get_single_selected_log()

        if log:
            log.mask_items_by_time(time_range)
            self.show_summary(log)
        else:
            tk.messagebox.showwarning("Nothing to do", "No log selected.")

    def click_unmask(self):
        """
        Remove mask from log entries
        """
        log = self.get_single_selected_log()

        if log:
            log.unmask_all_items()
            self.show_summary(log)
        else:
            tk.messagebox.showwarning("Nothing to do", "No log selected.")

    def click_copy_times(self):
        """
        Copy the time range from the selected log to the time range entry fields
        """
        log = self.get_single_selected_log()

        if log:
            self.earliest_entry.set_datetime(log.earliest_time)
            self.latest_entry.set_datetime(log.latest_time)
        else:
            tk.messagebox.showwarning("Nothing to do", "No log selected.")

    def get_single_selected_log(self):
        """Interface to the frm list of logs"""
        return self.frm_logs_list.get_single_selected_log()

    def click_annotate(self):
        log = self.get_single_selected_log()

        if log:
            # Amazingly the comment at the end of the 'for' is a real type hint - Pycharm understands it.
            # https://stackoverflow.com/questions/41641449/how-do-i-annotate-types-in-a-for-loop
            for item in log.items:  # type: LogEntry
                if item.raw.find("exception") != -1:
                    item.parent.flag_warning = True  # HACK: test
                    item.set_highlight()
                    item.set_annotation("Exception")
                if item.raw.find("signal 9") != -1:
                    item.set_highlight()
                    item.set_annotation("Signal 9")
                if item.raw.find("KERNEL_PANIC") != -1:
                    item.set_highlight()
                    item.set_annotation("Kernel Panic")

    def show_bridge_view(self, log):
        root = TkUtils.get_tk_root()
        # Allow multiple instances
        bridge_view = BridgeRpcView(root, self.settings, self.llama, win_id=BridgeRpcView.TAG_NAME)
        bridge_view.set_log(log)

    def click_extract_rpc(self):
        log = self.get_single_selected_log()

        if log:
            process_bridge(log)
            dump_bridge(log)
            self.show_bridge_view(log)
        else:
            tk.messagebox.showwarning("Error", "You need to select a single log to extract AS/bridge calls.")

    def click_a_b_uniques(self):
        logs = self.list_logs.get_selected()

        if len(logs) != 2:
            print("2 logs needed")
            tk.messagebox.showerror(title="", message="At least 2 logs need selecting to perform an A-B compare.")
            return

        log_a = logs[0]  # type: log_file.LogFile
        log_b = logs[1]  # type: log_file.LogFile

        log_a_patterns = log_a.to_pattern_set()
        log_b_patterns = log_b.to_pattern_set()

        a_minus_b = log_a_patterns - log_b_patterns
        b_minus_a = log_b_patterns - log_a_patterns

        dir_path = self.text_path.get_folder()

        log_a_name = Path(log_a.file_path).stem  # /abc/def/my_file.txt -> my_file
        log_b_name = Path(log_b.file_path).stem

        self.save_set(dir_path, 'unique_to_A_' + log_a_name + '.txt', a_minus_b)
        self.save_set(dir_path, 'unique_to_B_' + log_b_name + '.txt', b_minus_a)

    def click_a_intersection_b(self):
        logs = self.list_logs.get_selected()

        if len(logs) != 2:
            print("2 logs needed")
            tk.messagebox.showerror(title="", message="At least 2 logs need selecting to perform an A intersection B.")
            return

        log_a = logs[0]  # type: log_file.LogFile
        log_b = logs[1]  # type: log_file.LogFile

        log_a_patterns = log_a.to_pattern_set()
        log_b_patterns = log_b.to_pattern_set()

        a_intersection_b = log_a_patterns.intersection(log_b_patterns)

        dir_path = self.text_path.get_folder()

        log_a_name = Path(log_a.file_path).stem  # /abc/def/my_file.txt -> my_file
        log_b_name = Path(log_b.file_path).stem

        self.save_set(dir_path, 'intersection_of_' + log_a_name + '_' + log_b_name + '.txt', a_intersection_b)

    def click_a_intersection_b_single(self):
        logs = self.list_logs.get_selected()

        if len(logs) != 2:
            print("2 logs needed")
            tk.messagebox.showerror(title="",
                                    message="At least 2 logs need selecting to perform an A intersection B (single).")
            return

        log_a = logs[0]  # type: log_file.LogFile
        log_b = logs[1]  # type: log_file.LogFile

        log_a_patterns = log_a.to_unique_pattern_set()
        log_b_patterns = log_b.to_unique_pattern_set()

        a_intersection_b = log_a_patterns.intersection(log_b_patterns)

        dir_path = self.text_path.get_folder()

        log_a_name = Path(log_a.file_path).stem  # /abc/def/my_file.txt -> my_file
        log_b_name = Path(log_b.file_path).stem

        self.save_set(dir_path, 'intersection_of_singles_' + log_a_name + '_' + log_b_name + '.txt', a_intersection_b)

    def save_set(self, dir_path, log_name, the_set):
        """
        Save a set (of log lines)
        @param dir_path: Root dir
        @param log_name: the suggested name
        @param the_set:
        @return: the save path (can be None on cancel)
        """
        save_path = filedialog.asksaveasfilename(initialdir=dir_path, initialfile=log_name, defaultextension='.txt')
        # Cancel produced '' path - which is False, but not None
        if not save_path:
            return None

        text = '\n'.join(the_set)

        with open(save_path, mode="w") as file:
            file.write(text)
        return save_path

    def __init__(self, parent, llama: LlamaDevice, settings: GlassUiSettings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.list_logs = None
        self.llama = llama
        self.settings = settings
        button_style = STYLE_TOGGLE_BUTTON

        logs_path = settings.get(settings.PROCESS_LOGS_PATH, default="")

        # IMPORTS --------
        # self.frm_imports = ttk.LabelFrame(self, text="Import")
        self.frm_imports = ttk.Frame(self)

        # Single
        self.frm_file_import = ttk.LabelFrame(self.frm_imports, text="Import Single File", padding=10,
                                              style="TLabelframe")
        glass_file_import_logs = ttk.Button(self.frm_file_import, text="Import Glass File...",
                                            command=self.click_glass_file_import)
        glass_file_import_logs.pack(side=tk.LEFT, padx=(0, 5))
        cherry_file_import_logs = ttk.Button(self.frm_file_import, text="Import Live File...",
                                             command=self.click_cherry_file_import)
        cherry_file_import_logs.pack(side=tk.LEFT, padx=(5, 0))
        self.frm_file_import.grid(column=1, row=0, padx=10)

        # Path
        self.frm_import_folder = ttk.LabelFrame(self.frm_imports, text="Import Folder", padding=10)
        self.text_path = PathWidget(self.frm_import_folder, "Logs path", path=logs_path)
        self.text_path.on_changed = self.on_logs_path_changed
        self.text_path.pack(side=tk.TOP, pady=(0, 10), fill=tk.X, expand=True)

        glass_import_logs = ttk.Button(self.frm_import_folder, text="Import as Glass", command=self.click_glass_import)
        glass_import_logs.pack(side=tk.LEFT)
        cherry_import_logs = ttk.Button(self.frm_import_folder, text="Import as Live", command=self.click_cherry_import)
        cherry_import_logs.pack(side=tk.LEFT, padx=10)

        smart_import_logs = ttk.Button(self.frm_import_folder, text="Smart Import", command=self.click_smart_import)
        smart_import_logs.pack(side=tk.RIGHT)

        self.frm_file_import.pack(side=tk.TOP)
        self.frm_import_folder.pack(side=tk.TOP, fill=tk.X, pady=10)

        # ---------------
        self.frm_logs_list = self.LogsListFrame(self.frm_imports, settings=settings, text_path=self.text_path,
                                                summary_delegate=self)
        self.frm_logs_list.pack(side=tk.TOP, pady=10)

        # self.frm_imports.grid(column=0, row=0)
        self.frm_imports.pack(side=tk.LEFT, anchor=tk.NW)
        # ---------------

        self.frm_output = ttk.LabelFrame(self, text="Output")
        # self.frm_output.grid(column=2, row=0, padx=10, sticky=tk.NSEW)
        self.frm_output.pack(side=tk.LEFT, padx=10, fill=tk.BOTH, expand=True)
        self.text_output = tkinter.Text(self.frm_output, height=20)
        self.text_output.pack(fill=tk.BOTH)

        self.module_entry = ttk.Entry(self.frm_output)
        self.module_entry.pack()
        self.filter_module = ttk.Button(self.frm_output, text="Filter", command=self.click_filter_modules,
                                        style=button_style)
        self.filter_module.pack()
        self.text_modules = tkinter.Text(self.frm_output, height=20)
        self.text_modules.pack(fill=tk.BOTH, expand=True)

        # frm TIMES -------------
        self.frame_time = ttk.LabelFrame(self.frm_imports, text="Times", borderwidth=1, relief="solid", padding=10)
        self.frame_time.pack(side=tk.TOP, pady=(10, 0))
        frm_time = self.frame_time

        self.earliest_entry = DateTimeWidget(frm_time, "Earliest")
        self.earliest_entry.grid(column=0, row=0)

        self.latest_entry = DateTimeWidget(frm_time, "Latest")
        self.latest_entry.grid(column=0, row=1)

        button_unmask = ttk.Button(frm_time, text="Unmask all", command=self.click_unmask)
        button_unmask.grid(column=1, row=0)
        button_mask = ttk.Button(frm_time, text="Mask to range", command=self.click_time_mask)
        button_mask.grid(column=1, row=1)

        self.button_copy_times = ttk.Button(frm_time, text="Copy time range from selected log",
                                            command=self.click_copy_times, style=button_style)
        self.button_copy_times.grid(column=0, row=2)
        # -----------

        button_annotate = ttk.Button(self.frm_imports, text="Annotate WIP", command=self.click_annotate,
                                     style=button_style)
        button_annotate.pack(side=tk.TOP)

        button_a_b = ttk.Button(self.frm_imports, text="A-B Find unique line patterns", command=self.click_a_b_uniques,
                                style=button_style)
        button_a_b.pack(side=tk.TOP)

        button_a_union_b = ttk.Button(self.frm_imports, text="A∩B Find shared line patterns",
                                      command=self.click_a_intersection_b, style=button_style)
        button_a_union_b.pack(side=tk.TOP)

        button_a_union_b_single = ttk.Button(self.frm_imports,
                                             text="A∩B Find shared line patterns with only one instance",
                                             command=self.click_a_intersection_b_single,
                                             style=button_style)
        button_a_union_b_single.pack(side=tk.TOP)

        button_rpc = ttk.Button(self.frm_imports, text="Extract AS/Bridge calls", command=self.click_extract_rpc,
                                style=button_style)
        button_rpc.pack(side=tk.TOP)

        # Create an alias and add the button from this container into child.
        # A bit hacky making a reference of another object's member data.
        self.list_logs = self.frm_logs_list.list_logs
        self.frm_logs_list.list_selection_toggles.add(self.filter_module, "=1")
        self.frm_logs_list.list_selection_toggles.add(self.button_copy_times, "=1")
        self.frm_logs_list.list_selection_toggles.add(button_rpc, "=1")

        self.frm_logs_list.list_selection_toggles.add(button_annotate, "=1")
        self.frm_logs_list.list_selection_toggles.add(button_a_b, "=2")
        self.frm_logs_list.list_selection_toggles.add(button_a_union_b, "=2")
        self.frm_logs_list.list_selection_toggles.add(button_a_union_b_single, "=2")
        self.frm_logs_list.selection_changed(None)

        # summary_frame = ttk.LabelFrame(self, text="Summary")
        # summary_frame.grid(column=4, row=10)

    class LogsListFrame(ttk.LabelFrame):
        """
        List of logs with controls
        """

        def add_log(self, log):
            """
            Add an imported log to the list of logs
            """
            self.list_logs.add_object(log)

        def click_remove_selected(self):
            """
            Remove the selected log items from the imported list
            """
            self.list_logs.delete_selected()

        def selection_changed(self, event):
            """
            UI changes when the list items are (de)selected.
            @param event:
            """
            self.list_selection_toggles.auto_update_states()

            sel = self.get_single_selected_log()
            if sel is not None:
                # Tell the parent/container about the selection
                self.summary_delegate.show_summary(sel)

        def get_single_selected_log(self):
            """
            Get the selected log (as long as only one long is selected)
            """
            result = None
            selections: [log_file.LogFile] = self.list_logs.get_selected()
            if len(selections) == 1:
                result = selections[0]
            return result

        def update_exported_button(self):
            state = self.export_html_path is not None
            set_buttons_enable([self.view_exported_logs], state)

        def click_export_log_html(self):
            """
            Export log as HTML
            """
            path = self.text_path.get_folder()
            log = self.get_single_selected_log()

            if log:
                save_path = filedialog.asksaveasfilename(initialdir=path, initialfile='log_combined.html',
                                                         defaultextension='.html')
                # Cancel produced '' path - which is False, but not None
                if not save_path:
                    return

                interval = timedelta(seconds=1)
                log.export_as_html(save_path, interval)
                self.export_html_path = save_path
                self.update_exported_button()

        def click_export_log_txt(self):
            """
            Export log as plain text
            """
            path = self.text_path.get_folder()
            log = self.get_single_selected_log()

            if log:
                save_path = filedialog.asksaveasfilename(initialdir=path, initialfile='log_combined.txt',
                                                         defaultextension='.txt')
                if not save_path:
                    return

                log.export_as_mw(save_path)

        def click_export_log_pattern(self):
            """
            Export log as a "pattern" text file (i.e. all numbers blanked
            - useful for AB compare in external Diff tools like Meld)
            """
            path = self.text_path.get_folder()
            log = self.get_single_selected_log()

            if log:
                save_path = filedialog.asksaveasfilename(initialdir=path, initialfile='log_pattern.txt',
                                                         defaultextension='.txt')
                if not save_path:
                    return

                log.export_as_pattern(save_path)

        def click_view_in_browser(self):
            """
            Open a browser linking to the last saved HTML file
            """
            print("click_view_in_browser")
            path = self.export_html_path
            webbrowser.open_new_tab("file://" + path)

        def click_merge_selected(self):
            """
            Merge selected
            """
            selected_logs = self.list_logs.get_selected()
            if len(selected_logs) < 2:
                tk.messagebox.showerror(title="", message="At least 2 logs need selecting to perform a merge.")
                return

            log: log_file.LogFile = log_file.LogFile("Merged")

            for l in selected_logs:
                l.check_items_ordered()
                log = log.merge(l)
            log.remove_duplicate_entries()

            self.add_log(log)
            # Call the show_summary in the delegate.
            self.summary_delegate.show_summary(log)

        def __init__(self, parent, settings, text_path, summary_delegate):
            super().__init__(parent, text="Logs", borderwidth=1, relief="solid", padding=10)

            self.export_html_path = None

            self.list_logs = ObjectListBox(self, width=60, selectmode='multiple', exportselection=False)
            # Pad tuple=(left, right)
            self.list_logs.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

            remove_log = ttk.Button(self, text="Remove", command=self.click_remove_selected)
            remove_log.pack(side=tk.TOP, fill=tk.X)

            div = ttk.Separator(self, orient=tk.HORIZONTAL)
            div.pack(side=tk.TOP, fill=tk.X, pady=5)

            button_style = STYLE_TOGGLE_BUTTON

            bt_merge_logs = ttk.Button(self, text="Merge Selected", command=self.click_merge_selected,
                                       style=button_style)
            bt_merge_logs.pack(side=tk.TOP, fill=tk.X)

            export_as_txt_logs = ttk.Button(self, text="Export as TXT...", command=self.click_export_log_txt,
                                            style=button_style)
            export_as_txt_logs.pack(side=tk.TOP, fill=tk.X)

            export_as_pattern_logs = ttk.Button(self, text="Export as #pattern#...",
                                                command=self.click_export_log_pattern, style=button_style)
            export_as_pattern_logs.pack(side=tk.TOP, fill=tk.X)

            export_as_html_logs = ttk.Button(self, text="Export as HTML...", command=self.click_export_log_html,
                                             style=button_style)
            export_as_html_logs.pack(side=tk.TOP, fill=tk.X)

            div2 = ttk.Separator(self, orient=tk.HORIZONTAL)
            div2.pack(side=tk.TOP, fill=tk.X, pady=5)

            self.view_exported_logs = ttk.Button(self, text="View exported HTML",
                                                 command=self.click_view_in_browser, style=button_style)
            self.view_exported_logs.pack(fill=tk.X)

            self.list_logs.bind('<<ListboxSelect>>', self.selection_changed)

            self.text_path = text_path  # Review: This is a delegate for a PathWidget that gives us a path
            self.summary_delegate = summary_delegate

            self.single_select_buttons = [export_as_html_logs, export_as_txt_logs, export_as_pattern_logs]
            self.multi_select_buttons = [bt_merge_logs]

            # Buttons that grey-out unless list selections are made.
            from ui.selection_state_enable_list import SelectionStateEnableList
            self.list_selection_toggles = SelectionStateEnableList(self.list_logs)
            self.list_selection_toggles.add(export_as_html_logs, '=1')
            self.list_selection_toggles.add(export_as_txt_logs, '=1')
            self.list_selection_toggles.add(export_as_pattern_logs, '=1')
            self.list_selection_toggles.add(bt_merge_logs, '>1')

            self.selection_changed(None)
            self.update_exported_button()

    # noinspection PyListCreation
    def show_summary(self, log):
        if log is None:
            return
        print("Selected: " + str(log))

        log.update_time_span()
        log.summary(deep=False)

        summary = log.summary(deep=False) + "\n"

        # FIXME: Test code - dump the list of modules into the log summary window
        modules = log.evaluate_values("module")
        for key, value in modules.items():
            summary += "\n" + key + " : " + str(value)

        self.update_output(summary)
