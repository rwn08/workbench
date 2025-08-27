"""
Utility functions for tkinter Widgets
"""
import tkinter as tk
from functools import singledispatch
from tkinter import Text, ttk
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


def create_modified_tags(orig_tags, update_tags):
    """
    Take the existing (tkinter) tags and remove tags prefixed '-' and add tags NOT '-' prefixed.

    To get orig_tags from a treeview item:
        orig_tags = self.item(iid, "tags")

    @param iid:
    @param orig_tags: existing tags
    @param update_tags: list of tags to add or remove (prefix with '-')
    @return: [tags]
    """
    if not update_tags:
        if orig_tags is None:
            return None
        return tuple(orig_tags)
    if type(update_tags) is str:
        update_tags = [update_tags]

    result = []

    # Keep existing tags unless they are on the remove list
    for tag in orig_tags:
        if '-' + tag not in update_tags:
            result.append(tag)

    # Add new tags (not prefixed with '-')
    for tag in update_tags:
        if tag[0:1] != '-':
            if tag not in result:
                result.append(tag)

    return tuple(result)


def update_treeview_item_tags(treeview, iid, update_tags: str | list):
    """
    Update the tags for a treeview item.
    @param treeview: The treeview
    @param iid: The item id
    @param update_tags: list of tags to add or remove (prefix with '-')
    """
    if not iid:
        return

    try:
        orig_tags = treeview.item(iid, "tags")
        new_tags = create_modified_tags(orig_tags, update_tags)
        treeview.item(iid, tags=new_tags)
    except tk.TclError:
        # Results when iid is NOT found - the item *could* have been deleted as the update kicked-in.
        print(f"Exception TclError in update_treeview_item_tags - iid not found {iid}")
        ...


def tk_fixed_treeview_map(style, option):
    """
    https://stackoverflow.com/questions/56329342/tkinter-treeview-background-tag-not-working
    Fix for setting text colour for Tkinter 8.6.9
    From: https://core.tcl.tk/tk/info/509cafafae

    Returns the style map for 'option' with any styles starting with
    ('!disabled', '!selected', ...) filtered out.
    """
    # style.map() returns an empty list for missing options, so this should be future-safe.
    return [elm for elm in style.map('Treeview', query_opt=option) if
            elm[:2] != ('!disabled', '!selected')]


def tk_fixed_treeview_setup():
    """
    Setup the fixed treeview style - call once during app initialisation.
    """
    style = ttk.Style()
    style.map('Treeview', foreground=tk_fixed_treeview_map(style, 'foreground'),
              background=tk_fixed_treeview_map(style, 'background'))
