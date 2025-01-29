"""
This module contains the IDs of the windows in the UI.
This is used to find windows by ID whilst avoiding circular imports.
"""
from enum import StrEnum


class WinIds(StrEnum):
    TestRailConfigView = "TestRailConfigView"
    TestRunView = "TestRunView"
    UploadRunResultsView = "UploadRunResultsView"
