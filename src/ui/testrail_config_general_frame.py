import tkinter as tk
from tkinter import ttk, messagebox

from glassuisettings import GlassUiSettings
from testrail_utils import TestRailApis
from ui.property_sheet import PropertyItem, PropertySheet, PropertyDescriptor
from ui.style_utils import UiPalette
from ui.testrail_config_view import get_testrail_config_from_settings
from ui.tk_utils import TkUtils


class TestRailGeneralSettingsFrame(ttk.Frame):
    """
    A frame to allow TestRail general settings to be configured.
    """

    def click_test(self):
        print("Test connection")
        url, user, key = self.get_testrail_config_from_edits()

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

    def on_changed_property(self, prop: PropertyItem):
        if prop.tag == "url":
            prop_url = prop.get_value()
        if prop.tag == "user":
            prop_user = prop.get_value()
        if prop.tag == "key":
            prop_key = prop.get_value()

        if self._on_changed:
            self._on_changed(prop)

    def get_testrail_config_from_edits(self):
        """
        Utility to get the TestRail configuration from the edit controls (does NOT require that the settings are saved).
        @return: tuple of url, user, key
        """
        url = self.prop_url.get_value()
        user = self.prop_user.get_value()
        key = self.prop_key.get_value()
        return url, user, key

    def __init__(self, parent, settings: GlassUiSettings, on_changed=None, **kwargs):
        super().__init__(parent, **kwargs)

        self.settings = settings
        self._on_changed = on_changed

        pal: UiPalette = TkUtils.get_default_palette()
        warning_color = pal.label_highlight

        fm = self
        self.properties = PropertySheet(fm, padding=10, on_changed=self.on_changed_property)
        self.prop_url = self.properties.add_entry("Url", value="", tag="url")
        self.prop_user = self.properties.add_entry("User name", value="", tag="user", v_space=15)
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
