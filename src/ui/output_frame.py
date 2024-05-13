import json
import pprint
import tkinter.messagebox
import tkinter as tk
from tkinter import ttk, scrolledtext

import json_utils
from glassuisettings import GlassUiSettings


class OutputFrame(ttk.LabelFrame):

    def set_text(self, text, is_json=True):
        self.add_text(text, is_json=is_json, overwrite=True)

    def append_text(self, text, is_json=True):
        self.add_text(text, is_json=is_json, overwrite=False)

    def add_text(self, text, is_json=True, overwrite=True):
        if overwrite:
            self.raw_text_output = text
        else:
            self.raw_text_output += text
        self.update_output_panel(self.raw_text_output, is_json)

    def update_output_panel(self, raw_str, is_json=True):
        """
        Update the output panel with the JSON (internal)
        FIXME: Consider making PRIVATE and forcing use of set_text instead
        """
        if raw_str is None:
            raw_str = ""
        result = raw_str
        output_format = self.output_format_var.get()
        if is_json and (output_format == 'pretty' or output_format == "pretty2"):
            try:
                json_obj = json.loads(raw_str)
                if output_format == 'pretty':
                    result = pprint.pformat(json_obj, indent=2, width=1)
                else:
                    result = json_utils.pretty_print(json_obj)
                # Another attempt at forcing line-per-NV-pair formatting, try DeviceAppManager for problem case.
                # result = json.dumps(json.loads(json_str), indent=4, ensure_ascii=False)
            except:
                result = "<<< JSON PARSE FAILED - showing RAW >>>\n" + raw_str
        self.text_output.delete(1.0, tk.END)
        self.text_output.insert(1.0, result)
        self.text_output.update()

    def changed_output_format(self, var):
        val = var.get()
        self.settings.set(self.settings.OUTPUT_FORMAT, val)
        self.update_output_panel(self.raw_text_output)
        return

    def click_copy(self):
        if self.copy_to_clipboard:
            self.copy_to_clipboard(self.text_output.get(1.0, tk.END))
        else:
            # tk.messagebox.showwarning("Warning", "copy_to_clipboard delegate not populated.")
            GlassUiSettings.copy_to_clipboard(self.text_output.get(1.0, tk.END))

    def __init__(self, parent, settings: GlassUiSettings, **kwargs):
        super().__init__(parent, borderwidth=1, relief="solid", padding=10, **kwargs)
        self.settings = settings

        self.raw_text_output = ""
        # Delegate (if not populated will use the settings copy method)
        self.copy_to_clipboard = None

        self.text_output = tkinter.scrolledtext.ScrolledText(self, wrap="word", height=5)
        self.text_output.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.output_format_var = tkinter.StringVar()
        self.output_format_var.set(settings.get(settings.OUTPUT_FORMAT))
        combo_output_format = ttk.Combobox(self, textvariable=self.output_format_var, values=('raw', 'pretty', 'pretty2'), state='readonly')
        combo_output_format.pack(side=tk.LEFT, anchor=tk.W)
        self.output_format_var.trace("w", lambda name, index, mode, var=self.output_format_var: self.changed_output_format(var))

        button_copy = ttk.Button(self, text="Copy", command=self.click_copy)
        button_copy.pack(side=tk.RIGHT)



