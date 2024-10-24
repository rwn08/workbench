"""
Utility functions for tkinter Widgets
"""
import tkinter as tk
from functools import singledispatch
from tkinter import Text
from tkinter.ttk import Entry, Label, Button

from .output_frame import OutputFrame
from .wbscrolledtext import WbScrolledText


@singledispatch
def tk_set_text(wgt, text: str | None):
    """
    The singledispatch decorator gives us a kind of polymorphism (see other implementations for specific types below)
    @param wgt:
    @param text:
    @return:
    """
    print("Not implemented for " + str(wgt))


@tk_set_text.register(Text)
def text_set_text(wgt: Text, text: str | None):
    wgt.delete(1.0, tk.END)
    if text:
        wgt.insert(1.0, text)


@tk_set_text.register(Entry)
def entry_set_text(wgt: Entry, text: str | None):
    wgt.delete(0, tk.END)
    if text:
        wgt.insert(0, text)


@tk_set_text.register(Label)
def label_set_text(wgt: Label, text: str | None):
    if text is None:
        text = ""
    wgt.configure(text=text)


@tk_set_text.register(Button)
def button_set_text(wgt: Button, text: str | None):
    if text is None:
        text = ""
    wgt.configure(text=text)


@tk_set_text.register(OutputFrame)
def outputframe_set_text(wgt: OutputFrame, text: str | None):
    wgt.set_text(text)


@tk_set_text.register(WbScrolledText)
def wbscrolledtext_set_text(wgt: WbScrolledText, text: str | None):
    wgt.set_text(text)


def bool_to_state(enabled: bool):
    if enabled:
        return tk.ACTIVE
    return tk.DISABLED


def set_enabled_state(widgets, enable: bool = True):
    if widgets is None:
        return

    if not isinstance(widgets, list):
        widgets = [widgets]

    state = "disabled"
    if enable:
        state = "normal"

    for widget in widgets:
        widget['state'] = state
