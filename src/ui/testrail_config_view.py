"""
A form to allow preset devices (name + ip) to be managed.
"""
import base64
import os
import tkinter as tk
from tkinter import ttk, messagebox

from glassuisettings import GlassUiSettings
from testrail_utils import TestRailApis
from ui.property_sheet import PropertySheet, PropertyItem, PropertyDescriptor
from ui.style_utils import STYLE_TOGGLE_BUTTON, STYLE_WARNING_BUTTON, Palette
from ui.tk_utils import TkUtils
from ui.ui_components import WbWindow


def get_testrail_config_from_settings(settings: GlassUiSettings):
    """
    Utility to get the TestRail configuration from the settings.
    @param settings:
    @return: tuple of url, user, key
    """
    url = settings.get(GlassUiSettings.TESTRAIL_URL, "https://testrail.slb.sky/")
    user = settings.get(GlassUiSettings.TESTRAIL_USER, "")
    key = settings.get(GlassUiSettings.TESTRAIL_KEY, "")
    if key:
        key = base64.b64decode(key).decode("utf-8", errors="ignore")
    return url, user, key


class TestRailConfigView(WbWindow):
    TAG_NAME = "TestRailConfig"

    def on_changed_property(self, prop: PropertyItem):
        if prop.tag == "url":
            prop_url = prop.get_value()
        if prop.tag == "user":
            prop_user = prop.get_value()
        if prop.tag == "key":
            prop_key = prop.get_value()

    def click_test(self):
        print("Test connection")
        url = self.prop_url.get_value()
        user = self.prop_user.get_value()
        key = self.prop_key.get_value()

        print("Test connection to: " + url)
        print("User: " + user)
        print("Key: " + key)

        client = TestRailApis(url, user, key)
        result = client.is_accessible()
        if result:
            print("Connected")
            messagebox.showinfo("Test connection", "Test connection - Success")
        else:
            print("Failed")
            copy = "Please check the URL, user and key are correct.\n\nAlso check VPN connection - you may wish to check the url in a browser.\n\n"
            error = client.get_access_error()
            messagebox.showerror("Test connection", "Test connection - Failed\n\n" + copy + str(error))

    def click_ok(self):
        self.on_ok()

    def click_cancel(self):
        self.destroy()

    def on_ok(self):
        print("Closing")
        encoded_key = base64.b64encode(bytes(self.prop_key.get_value(), "utf-8")).decode("utf-8")

        self.settings.set(GlassUiSettings.TESTRAIL_URL, self.prop_url.get_value())
        self.settings.set(GlassUiSettings.TESTRAIL_USER, self.prop_user.get_value())
        self.settings.set(GlassUiSettings.TESTRAIL_KEY, encoded_key)

        if self.on_close_command:
            self.on_close_command()
        self.destroy()

    def __init__(self, root, *, llama, win_id, on_close_command=None, **kwargs):
        super().__init__(root, llama=llama, win_id=win_id, **kwargs)

        self.title("TestRails Configuration")
        self.set_size(680, 360)
        self.minsize(650, 330)

        self.on_close_command = on_close_command

        warning_style = STYLE_WARNING_BUTTON
        toggle_style = STYLE_TOGGLE_BUTTON
        pal: Palette = TkUtils.get_default_palette()
        warning_color = pal.label_highlight

        pane = ttk.Notebook(self)
        pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 0))

        frm_left = ttk.Frame(pane)
        frm_left.pack(side=tk.TOP, fill=tk.BOTH)
        pane.add(frm_left, text="General")

        fm = frm_left
        self.properties = PropertySheet(fm, padding=10, on_changed=self.on_changed_property)
        self.prop_url = self.properties.add_entry("Url", value="", tag="url")
        self.prop_user = self.properties.add_entry("User name", value="", tag="user")
        descriptor = PropertyDescriptor(attribute="",
                                        annotation="You are advised to use a TestRail API Key rather than your password.\nTo create a key, visit your TestRails website -> My Settings -> API Key.",
                                        annotation_color=warning_color)
        self.prop_key = self.properties.add_entry("Key", value="", tag="key", mask=True, descriptor=descriptor)

        self.properties.pack(side=tk.TOP, padx=10, expand=True, fill=tk.X)

        url, user, key = get_testrail_config_from_settings(self.settings)

        self.prop_url.set_value(url)
        self.prop_user.set_value(user)
        self.prop_key.set_value(key)

        test_button = ttk.Button(fm, text="Test connection", command=self.click_test)
        test_button.pack(side=tk.TOP, padx=10, pady=10, anchor=tk.E)

        frm_right = ttk.Frame(pane)
        frm_right.pack(side=tk.TOP, fill=tk.X, expand=True)
        pane.add(frm_right, text="Project/Run")

        # Footer
        self.button_ok = ttk.Button(self, text="OK", command=self.click_ok, default="active")
        self.button_ok.pack(side=tk.RIGHT, padx=10, pady=10)
        self.button_cancel = ttk.Button(self, text="Cancel", command=self.click_cancel)
        self.button_cancel.pack(side=tk.RIGHT, padx=10, pady=10)

        self.protocol("WM_DELETE_WINDOW", self.on_ok)
