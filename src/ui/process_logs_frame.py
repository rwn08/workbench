import os.path
from pathlib import Path
import webbrowser
from datetime import timedelta

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QPushButton, QGroupBox, QFrame,
                               QLineEdit, QMessageBox, QFileDialog)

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
from .selection_state_enable_list import SelectionStateEnableList
from .style_utils import set_buttons_enable
from ui.bridge_rpc_view import BridgeRpcView
from .wbscrolledtext import WbScrolledText


def _ask_save(parent, dir_path, initial_name, default_ext):
    """ Save dialog - returns the path or '' on cancel. """
    import os
    start = os.path.join(dir_path or "", initial_name)
    path, _ = QFileDialog.getSaveFileName(parent, "Save", start)
    if path and default_ext and not os.path.splitext(path)[1]:
        path += default_ext
    return path


class ProcessLogsFrame(QWidget):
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
        self.text_output.set_text(text)

    def async_line_update(self, line):
        """
        Callback fn for log functions as debug lines appear from STDOUT we echo them.
        """
        print(line.replace('\n', ''))
        self.text_output.append_text(line)
        self.text_output.see_end()
        QCoreApplication.processEvents()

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
        lb.select_clear()
        lb.select_set(lb.count() - 1)
        self.frm_logs_list.selection_changed()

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
        file_path, _ = QFileDialog.getOpenFileName(self, "Import log file")
        if file_path:
            log = log_llama.LogFileLlama(file_path)
            self.add_log(log)
            self.select_last()

    def click_cherry_file_import(self):
        """
        Live import selected file
        """
        print("click_cherry_file_import")
        file_path, _ = QFileDialog.getOpenFileName(self, "Import log file")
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
        module_name = self.module_entry.text()

        log = self.get_single_selected_log()

        lines = []
        if log:
            for line in log.items:
                if line.items.get("module") == module_name:
                    lines.append(line.raw)

        text = "\n".join(lines)
        self.text_modules.set_text(text)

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
            QMessageBox.critical(self, "Error", "Earliest time not a valid ISO time e.g. 2024-01-20 12:30:20.12")
            return
        if dt_start is None:
            QMessageBox.critical(self, "Error", "Latest time not a valid ISO time e.g. 2024-01-20 12:30:20.12")
            return

        time_range = TimeRange(dt_start, end_time=dt_end)

        log = self.get_single_selected_log()

        if log:
            log.mask_items_by_time(time_range)
            self.show_summary(log)
        else:
            QMessageBox.warning(self, "Nothing to do", "No log selected.")

    def click_unmask(self):
        """
        Remove mask from log entries
        """
        log = self.get_single_selected_log()

        if log:
            log.unmask_all_items()
            self.show_summary(log)
        else:
            QMessageBox.warning(self, "Nothing to do", "No log selected.")

    def click_copy_times(self):
        """
        Copy the time range from the selected log to the time range entry fields
        """
        log = self.get_single_selected_log()

        if log:
            self.earliest_entry.set_datetime(log.earliest_time)
            self.latest_entry.set_datetime(log.latest_time)
        else:
            QMessageBox.warning(self, "Nothing to do", "No log selected.")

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
        # Allow multiple instances (keep a reference so it isn't garbage collected)
        bridge_view = BridgeRpcView(self.window(), self.settings, self.llama, win_id=BridgeRpcView.TAG_NAME)
        bridge_view.set_log(log)
        bridge_view.show()
        self.bridge_views.append(bridge_view)

    def click_extract_rpc(self):
        log = self.get_single_selected_log()

        if log:
            process_bridge(log)
            dump_bridge(log)
            self.show_bridge_view(log)
        else:
            QMessageBox.warning(self, "Error", "You need to select a single log to extract AS/bridge calls.")

    def click_a_b_uniques(self):
        logs = self.list_logs.get_selected()

        if len(logs) != 2:
            print("2 logs needed")
            QMessageBox.critical(self, "", "At least 2 logs need selecting to perform an A-B compare.")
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
            QMessageBox.critical(self, "", "At least 2 logs need selecting to perform an A intersection B.")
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
            QMessageBox.critical(self, "", "At least 2 logs need selecting to perform an A intersection B (single).")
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
        save_path = _ask_save(self, dir_path, log_name, ".txt")
        # Cancel produced '' path - which is False, but not None
        if not save_path:
            return None

        text = '\n'.join(the_set)

        with open(save_path, mode="w") as file:
            file.write(text)
        return save_path

    def __init__(self, parent, llama: LlamaDevice, settings: GlassUiSettings):
        super().__init__(parent)
        self.list_logs = None
        self.bridge_views = []
        self.llama = llama
        self.settings = settings

        logs_path = settings.get(settings.PROCESS_LOGS_PATH, default="")

        main = QHBoxLayout(self)

        # LEFT: imports, logs list, times, actions --------
        left = QVBoxLayout()
        main.addLayout(left, 0)

        frm_file_import = QGroupBox("Import Single File")
        row = QHBoxLayout(frm_file_import)
        glass_file_import_logs = QPushButton("Import Glass File...")
        glass_file_import_logs.clicked.connect(self.click_glass_file_import)
        row.addWidget(glass_file_import_logs)
        cherry_file_import_logs = QPushButton("Import Live File...")
        cherry_file_import_logs.clicked.connect(self.click_cherry_file_import)
        row.addWidget(cherry_file_import_logs)
        left.addWidget(frm_file_import)

        frm_import_folder = QGroupBox("Import Folder")
        col = QVBoxLayout(frm_import_folder)
        self.text_path = PathWidget(text="Logs path", path=logs_path)
        self.text_path.on_changed = self.on_logs_path_changed
        col.addWidget(self.text_path)
        row = QHBoxLayout()
        glass_import_logs = QPushButton("Import as Glass")
        glass_import_logs.clicked.connect(self.click_glass_import)
        row.addWidget(glass_import_logs)
        cherry_import_logs = QPushButton("Import as Live")
        cherry_import_logs.clicked.connect(self.click_cherry_import)
        row.addWidget(cherry_import_logs)
        row.addStretch(1)
        smart_import_logs = QPushButton("Smart Import")
        smart_import_logs.clicked.connect(self.click_smart_import)
        row.addWidget(smart_import_logs)
        col.addLayout(row)
        left.addWidget(frm_import_folder)

        self.frm_logs_list = self.LogsListFrame(settings=settings, text_path=self.text_path, summary_delegate=self)
        left.addWidget(self.frm_logs_list)

        # frm TIMES -------------
        frame_time = QGroupBox("Times")
        grid = QGridLayout(frame_time)
        self.earliest_entry = DateTimeWidget(prompt_text="Earliest")
        grid.addWidget(self.earliest_entry, 0, 0)
        self.latest_entry = DateTimeWidget(prompt_text="Latest")
        grid.addWidget(self.latest_entry, 1, 0)
        button_unmask = QPushButton("Unmask all")
        button_unmask.clicked.connect(self.click_unmask)
        grid.addWidget(button_unmask, 0, 1)
        button_mask = QPushButton("Mask to range")
        button_mask.clicked.connect(self.click_time_mask)
        grid.addWidget(button_mask, 1, 1)
        self.button_copy_times = QPushButton("Copy time range from selected log")
        self.button_copy_times.clicked.connect(self.click_copy_times)
        grid.addWidget(self.button_copy_times, 2, 0)
        left.addWidget(frame_time)

        def add_button(text, fn):
            bt = QPushButton(text)
            bt.clicked.connect(fn)
            left.addWidget(bt)
            return bt

        button_annotate = add_button("Annotate WIP", self.click_annotate)
        button_a_b = add_button("A-B Find unique line patterns", self.click_a_b_uniques)
        button_a_union_b = add_button("A∩B Find shared line patterns", self.click_a_intersection_b)
        button_a_union_b_single = add_button("A∩B Find shared line patterns with only one instance",
                                             self.click_a_intersection_b_single)
        button_rpc = add_button("Extract AS/Bridge calls", self.click_extract_rpc)
        left.addStretch(1)

        # RIGHT: output ---------------
        frm_output = QGroupBox("Output")
        out = QVBoxLayout(frm_output)
        self.text_output = WbScrolledText(frm_output, height_lines=20)
        out.addWidget(self.text_output, 1)
        self.module_entry = QLineEdit()
        out.addWidget(self.module_entry)
        self.filter_module = QPushButton("Filter")
        self.filter_module.clicked.connect(self.click_filter_modules)
        out.addWidget(self.filter_module)
        self.text_modules = WbScrolledText(frm_output, height_lines=20)
        out.addWidget(self.text_modules, 1)
        main.addWidget(frm_output, 1)

        # Create an alias and add the button from this container into child.
        self.list_logs = self.frm_logs_list.list_logs
        toggles = self.frm_logs_list.list_selection_toggles
        toggles.add(self.filter_module, "=1")
        toggles.add(self.button_copy_times, "=1")
        toggles.add(button_rpc, "=1")
        toggles.add(button_annotate, "=1")
        toggles.add(button_a_b, "=2")
        toggles.add(button_a_union_b, "=2")
        toggles.add(button_a_union_b_single, "=2")
        self.frm_logs_list.selection_changed()

    class LogsListFrame(QGroupBox):
        """
        List of logs with controls
        """

        def add_log(self, log):
            """
            Add an imported log to the list of logs
            """
            self.list_logs.add_object(log)

        def click_remove_selected(self):
            self.list_logs.delete_selected()
            self.selection_changed()

        def selection_changed(self):
            """
            UI changes when the list items are (de)selected.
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
            selections: [log_file.LogFile] = self.list_logs.get_selected()
            if len(selections) == 1:
                return selections[0]
            return None

        def update_exported_button(self):
            set_buttons_enable([self.view_exported_logs], self.export_html_path is not None)

        def _export(self, initial_name, ext, exporter):
            path = self.text_path.get_folder()
            log = self.get_single_selected_log()
            if log:
                save_path = _ask_save(self, path, initial_name, ext)
                if not save_path:
                    return None
                exporter(log, save_path)
                return save_path
            return None

        def click_export_log_html(self):
            """
            Export log as HTML
            """
            interval = timedelta(seconds=1)
            save_path = self._export('log_combined.html', '.html', lambda log, p: log.export_as_html(p, interval))
            if save_path:
                self.export_html_path = save_path
                self.update_exported_button()

        def click_export_log_txt(self):
            """
            Export log as plain text
            """
            self._export('log_combined.txt', '.txt', lambda log, p: log.export_as_mw(p))

        def click_export_log_pattern(self):
            """
            Export log as a "pattern" text file (i.e. all numbers blanked
            - useful for AB compare in external Diff tools like Meld)
            """
            self._export('log_pattern.txt', '.txt', lambda log, p: log.export_as_pattern(p))

        def click_view_in_browser(self):
            """
            Open a browser linking to the last saved HTML file
            """
            webbrowser.open_new_tab("file://" + self.export_html_path)

        def click_merge_selected(self):
            """
            Merge selected
            """
            selected_logs = self.list_logs.get_selected()
            if len(selected_logs) < 2:
                QMessageBox.critical(self, "", "At least 2 logs need selecting to perform a merge.")
                return

            log: log_file.LogFile = log_file.LogFile("Merged")

            for l in selected_logs:
                l.check_items_ordered()
                log = log.merge(l)
            log.remove_duplicate_entries()

            self.add_log(log)
            # Call the show_summary in the delegate.
            self.summary_delegate.show_summary(log)

        def __init__(self, parent=None, *, settings, text_path, summary_delegate):
            super().__init__("Logs", parent)

            self.export_html_path = None
            self.text_path = text_path  # Review: This is a delegate for a PathWidget that gives us a path
            self.summary_delegate = summary_delegate

            row = QHBoxLayout(self)
            self.list_logs = ObjectListBox(multi_select=True)
            self.list_logs.setMinimumWidth(320)
            row.addWidget(self.list_logs, 1)

            col = QVBoxLayout()
            row.addLayout(col)

            def add_button(text, fn):
                bt = QPushButton(text)
                bt.clicked.connect(fn)
                col.addWidget(bt)
                return bt

            def add_divider():
                line = QFrame()
                line.setFrameShape(QFrame.Shape.HLine)
                line.setFrameShadow(QFrame.Shadow.Sunken)
                col.addWidget(line)

            add_button("Remove", self.click_remove_selected)
            add_divider()
            bt_merge_logs = add_button("Merge Selected", self.click_merge_selected)
            export_as_txt_logs = add_button("Export as TXT...", self.click_export_log_txt)
            export_as_pattern_logs = add_button("Export as #pattern#...", self.click_export_log_pattern)
            export_as_html_logs = add_button("Export as HTML...", self.click_export_log_html)
            add_divider()
            self.view_exported_logs = add_button("View exported HTML", self.click_view_in_browser)
            col.addStretch(1)

            # Buttons that grey-out unless list selections are made.
            self.list_selection_toggles = SelectionStateEnableList(self.list_logs)
            self.list_selection_toggles.add(export_as_html_logs, '=1')
            self.list_selection_toggles.add(export_as_txt_logs, '=1')
            self.list_selection_toggles.add(export_as_pattern_logs, '=1')
            self.list_selection_toggles.add(bt_merge_logs, '>1')

            self.list_logs.itemSelectionChanged.connect(self.selection_changed)
            self.selection_changed()
            self.update_exported_button()

    # noinspection PyListCreation
    def show_summary(self, log):
        if log is None:
            return

        log.update_time_span()
        summary = log.summary(deep=False) + "\n"

        # FIXME: Test code - dump the list of modules into the log summary window
        modules = log.evaluate_values("module")
        for key, value in modules.items():
            summary += "\n" + key + " : " + str(value)

        self.update_output(summary)
