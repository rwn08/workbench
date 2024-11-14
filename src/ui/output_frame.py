import json
import pprint
import tkinter.messagebox
import tkinter as tk
from tkinter import ttk, scrolledtext

import json_utils
from glassuisettings import GlassUiSettings
from .tk_utils import TkUtils
from .wbscrolledtext import WbScrolledText


class OutputEntry:
    """
    A single 'entry' of output (device response typically). It can be 'raw' or json.
    In the case of WS output window we get multiple lumps of JSON which when joined are not
    valid json.
    We need to format each lump separately. We'll also cache the json to streamline performance.
    """

    def __init__(self, raw_text, is_json=False):
        if raw_text is None:
            raw_text = ""
        self.raw_text = raw_text  # Never None
        self.json_pretty1 = None
        self.json_pretty2 = None
        self.is_json = is_json  # Whether the initial raw 'source' is intended to be json.
        self.force_raw = not is_json  # Only true if known not to be json *OR* json formatting has already failed

    def get_formatted(self, format_type: str, json_failed_text: str = ""):
        """
        Provide the entry text in the requested format - updating cached values.
        @param format_type: str: raw, pretty, pretty2
        @param json_failed_text: Text to prefix json where json parsing has failed.
        @return:
        """
        if format_type == "raw":
            return self.raw_text

        if self.force_raw and self.is_json:
            return json_failed_text + self.raw_text

        result = None
        if format_type == "pretty":
            result = self.json_pretty1
            if result is None:
                result = json_pretty_format(self.raw_text, format_type)
                self.json_pretty1 = result
        elif format_type == "pretty2":
            result = self.json_pretty2
            if result is None:
                result = json_pretty_format(self.raw_text, format_type)
                self.json_pretty2 = result

        # Json formatting has failed
        if result is None:
            self.force_raw = True
            result = json_failed_text + self.raw_text

        return result


def json_pretty_format(raw_text, output_format: str):
    result = None
    if output_format == 'pretty' or output_format == "pretty2":
        try:
            json_obj = json.loads(raw_text)
            if output_format == 'pretty':
                result = pprint.pformat(json_obj, indent=2, width=1)
            else:
                result = json_utils.pretty_print(json_obj)
            # Another attempt at forcing line-per-NV-pair formatting, try DeviceAppManager for problem case.
            # result = json.dumps(json.loads(json_str), indent=4, ensure_ascii=False)
        except:
            ...
            # result = "<<< JSON PARSE FAILED - showing RAW >>>\n" + self.raw_text
    return result


class OutputFrame(ttk.LabelFrame):

    def set_text(self, text, is_json=True):
        self.add_text(text, is_json=is_json, overwrite=True)

    def append_text(self, text, is_json=True):
        self.add_text(text, is_json=is_json, overwrite=False)

    def add_text(self, text, is_json=True, overwrite=True):
        if overwrite:
            self.text_entries = [OutputEntry(text, is_json)]
        else:
            self.text_entries.append(OutputEntry(text, is_json))
        output_format = self.output_format_var.get()

        text = self.format_output(output_format)
        self.update_output_panel(text)

    def format_output(self, format_type: str):
        result = []
        for item in self.text_entries:  # type: OutputEntry
            result.append(item.get_formatted(format_type))

        return "\n".join(result)

    def update_output_panel(self, raw_str):
        """
        Update the output panel with the JSON (internal)
        Client code should usually use set_text.
        """
        if raw_str is None:
            raw_str = ""
        self.text_output.delete(1.0, tk.END)
        self.text_output.insert(1.0, raw_str)
        self.text_output.update()

    def changed_output_format(self, var):
        val = var.get()
        self.settings.set(self.settings.OUTPUT_FORMAT, val)
        self.update_output_panel(self.format_output(val))
        return

    def changed_output_font(self, var):
        val = var.get()
        # TODO: Consider using settings
        # self.settings.set(self.settings.OUTPUT_FORMAT, val)

        size = int(val)

        mono_font = tk.font.nametofont("TkFixedFont").copy()
        mono_font.configure(size=size)

        # Font param can be a tuple: font=('Arial', 16, 'bold')
        self.text_output.configure(font=mono_font)
        return

    def click_copy(self):
        if self.copy_to_clipboard:
            self.copy_to_clipboard(self.text_output.get(1.0, tk.END))
        else:
            # tk.messagebox.showwarning("Warning", "copy_to_clipboard delegate not populated.")
            TkUtils.copy_to_clipboard(self.text_output.get(1.0, tk.END))

    def __init__(self, parent, settings: GlassUiSettings, **kwargs):
        super().__init__(parent, padding=10, **kwargs)
        self.settings = settings

        self.text_entries = []
        # Delegate (if not populated will use the settings copy method)
        self.copy_to_clipboard = None

        self.text_output = WbScrolledText(self, wrap="word", height=5)
        self.text_output.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 5))

        self.label_title = ttk.Label(self, text="JSON format")
        self.label_title.pack(side=tk.LEFT, padx=(0, 5))

        self.output_format_var = tkinter.StringVar()
        self.output_format_var.set(settings.get(settings.OUTPUT_FORMAT))
        combo_output_format = ttk.Combobox(self, textvariable=self.output_format_var,
                                           values=('raw', 'pretty', 'pretty2'), state='readonly', width=10)
        combo_output_format.pack(side=tk.LEFT, anchor=tk.W)
        self.output_format_var.trace("w",
                                     lambda name, index, mode, var=self.output_format_var: self.changed_output_format(
                                         var))

        self.label_title = ttk.Label(self, text="Font size")
        self.label_title.pack(side=tk.LEFT, padx=(16, 5))

        self.output_font_var = tkinter.StringVar()
        self.output_font_var.set('11')
        # self.output_font_var.set(settings.get(settings.OUTPUT_FORMAT))
        combo_output_font = ttk.Combobox(self, textvariable=self.output_font_var,
                                         values=('9', '10', '11', '12', '14', '16'), state='readonly', width=4)
        combo_output_font.pack(side=tk.LEFT, anchor=tk.W, padx=(0, 0))
        self.output_font_var.trace("w",
                                   lambda name, index, mode, var=self.output_font_var: self.changed_output_font(var))

        button_copy = ttk.Button(self, text="Copy", command=self.click_copy)
        button_copy.pack(side=tk.RIGHT)
