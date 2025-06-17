import tkinter as tk
from enum import Enum
from tkinter import StringVar, IntVar, ttk, Label, Entry

from ui.style_utils import set_buttons_enable


class ChoiceButton(ttk.Frame):
    """
    Functionally like a split button, but not so pretty.
    Typically you would provide a dict of text/choices mapping to their callback functions.
    You CAN opt for (global) on_changed/clicked handlers, you will then have to get the value.
    """

    def __init__(self, parent, *, prompt: str, entries: dict, default_value: str = "--select--", button_prompt: str,
                 button_style: str = "Toggle.TButton",
                 on_changed=None, on_clicked=None, **kwargs):
        super().__init__(parent, **kwargs)

        self.on_changed = on_changed
        self.on_clicked = on_clicked
        self.default_text = default_value

        self.value = StringVar(value=self.default_text)
        self.entries = entries

        # This forces the right column to expand
        self.grid_columnconfigure(1, weight=1)

        text_choices = list(entries.keys())

        label = ttk.Label(self, text=prompt)

        state = "readonly"
        edit = ttk.Combobox(self, values=text_choices, textvariable=self.value, state=state)
        self.button = ttk.Button(self, text=button_prompt, command=self.on_clicked_handler, style=button_style)

        label.grid(column=0, row=0, sticky=tk.W, padx=(2, 0))
        edit.grid(column=1, row=0, sticky=tk.EW, padx=(2, 2))
        self.button.grid(column=2, row=0, sticky=tk.E, padx=(0, 2))

        self.value.trace_add('write', self.on_changed_handler)
        set_buttons_enable([self.button], False)

    def on_changed_handler(self, idx, val, op):
        """

        @param idx:
        @param val:
        @param op:
        """
        val = self.value.get()
        print("Default on_changed handler: " + val)

        if val:
            state = val is not self.default_text
            set_buttons_enable([self.button], state)

        if self.on_changed:
            self.on_changed()

    def on_clicked_handler(self):
        """
        Calls the function associated with the text/dict entry.
        If the function returns True the message is consumed.
        If NOT then the (global) on_clicked handler will be called.
        """
        val = self.value.get()
        print("Default on clicked handler: " + val)

        consumed = False

        if val:
            entry_funct = self.entries.get(val)
            if entry_funct:
                consumed = entry_funct()

        if not consumed:
            if self.on_clicked:
                self.on_clicked()
