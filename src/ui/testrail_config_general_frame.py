from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QMessageBox

from glassuisettings import GlassUiSettings, get_testrail_config_from_settings
from testrail_utils import TestRailApis
from ui.property_sheet import PropertyItem, PropertySheet, PropertyDescriptor
from ui.style_utils import UiPalette
from ui.ui_utils import UiUtils


class TestRailGeneralSettingsFrame(QWidget):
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
            QMessageBox.information(self, "Test connection", "Test connection - Success")
        else:
            print("Failed")
            copy = "Please check the URL, user and key are correct.\n\nAlso check VPN connection - you may wish to check the url in a browser.\n\n"
            error = client.get_access_error()
            QMessageBox.critical(self, "Test connection", "Test connection - Failed\n\n" + copy + str(error))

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
        super().__init__(parent)

        self.settings = settings
        self._on_changed = on_changed

        pal: UiPalette = UiUtils.get_default_palette()
        warning_color = pal.label_highlight

        layout = QVBoxLayout(self)
        self.properties = PropertySheet(self, on_changed=self.on_changed_property)
        self.prop_url = self.properties.add_entry("Url", value="", tag="url")
        self.prop_user = self.properties.add_entry("User name", value="", tag="user", v_space=15)
        descriptor = PropertyDescriptor(attribute="",
                                        annotation="You are advised to use a TestRail API Key rather than your password.\nTo create a key, visit your TestRails website -> My Settings -> API Key.",
                                        annotation_color=warning_color)
        self.prop_key = self.properties.add_entry("Key", value="", tag="key", mask=True, descriptor=descriptor)

        layout.addWidget(self.properties)

        url, user, key = get_testrail_config_from_settings(self.settings)

        self.prop_url.set_value(url)
        self.prop_user.set_value(user)
        self.prop_key.set_value(key)

        test_button = QPushButton("Test connection")
        test_button.clicked.connect(self.click_test)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(test_button)
        layout.addLayout(row)
        layout.addStretch(1)
