import json
import pprint
import tkinter
import tkinter as tk
from tkinter import LabelFrame, ttk, scrolledtext
import logtools.glass_commands as glass


class OutputFrame(LabelFrame):

    def update_output_panel(self, json_str):
        # result = json.dumps(json_blob[0], indent=4)
        result = json_str
        if self.output_format_var.get() == 'pretty':
            try:
                result = pprint.pformat(json.loads(json_str))
            except:
                result = "<<< JSON PARSE FAILED - showing RAW >>>\n" + json_str
        self.text_output.delete(1.0, tk.END)
        self.text_output.insert(1.0, result)

    def changed_output_format(self, var):
        val = var.get()
        self.settings.set_output_format(val)
        self.update_output_panel(self.raw_text_output)
        return

    def click_copy(self):
        self.copy_to_clipboard(self.text_output.get(1.0, tk.END))

    def __init__(self, parent, settings):
        super().__init__(parent, text="Response", borderwidth=1, relief="solid", padx=10, pady=10)
        self.settings = settings

        self.raw_text_output = ""
        # Delegate (must be populated)
        self.copy_to_clipboard = None

        self.text_output = tkinter.scrolledtext.ScrolledText(self, wrap="word")
        # self.text_output.grid(column=0, row=0, rowspan=4, columnspan=2, sticky=tk.NSEW)
        self.text_output.pack(side=tk.TOP, fill="both", expand=True)

        self.output_format_var = tkinter.StringVar()
        self.output_format_var.set(settings.get_output_format())
        combo_output_format = ttk.Combobox(self, textvariable=self.output_format_var, values=('raw', 'pretty'), state='readonly')
        # combo_output_format.grid(column=0, row=4, sticky=tk.W)
        combo_output_format.pack(side=tk.LEFT, anchor=tk.W)
        self.output_format_var.trace("w", lambda name, index, mode, var=self.output_format_var: self.changed_output_format(var))

        button_copy = ttk.Button(self, text="Copy", command=self.click_copy)
        # button_copy.grid(column=1, row=4)
        button_copy.pack(side=tk.RIGHT)



