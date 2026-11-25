import json
import pprint

from PySide6.QtCore import Qt
from PySide6.QtGui import QShortcut, QKeySequence
from PySide6.QtWidgets import (QGroupBox, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton, QLineEdit)

import json_utils
from glassuisettings import GlassUiSettings
from ui.image_widgets import ImageLabel, ImageButton
from ui.style_utils import UiPalette
from ui.ui_utils import UiUtils
from ui.wbscrolledtext import WbScrolledText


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
        except Exception:
            ...
    return result


class OutputFrame(QGroupBox):
    """
    Response output panel: text + JSON format option, font size, copy and a search bar.
    """
    NO_MATCH_TEXT = "- / -"

    def set_text(self, text, is_json=True):
        self.add_text(text, is_json=is_json, overwrite=True)

    def append_text(self, text, is_json=True):
        self.add_text(text, is_json=is_json, overwrite=False)

    def add_text(self, text, is_json=True, overwrite=True):
        if overwrite:
            self.text_entries = [OutputEntry(text, is_json)]
        else:
            self.text_entries.append(OutputEntry(text, is_json))
        output_format = self.combo_output_format.currentText()
        self.update_output_panel(self.format_output(output_format))
        self.reset_search_results()

    def format_output(self, format_type: str):
        return "\n".join(item.get_formatted(format_type) for item in self.text_entries)

    def update_output_panel(self, raw_str):
        """
        Update the output panel (internal). Client code should usually use set_text.
        """
        self.text_output.set_text(raw_str or "")

    def changed_output_format(self, val):
        if self.settings:
            self.settings.set(self.settings.OUTPUT_FORMAT, val)
        self.update_output_panel(self.format_output(val))
        self.reset_search_results()

    def changed_output_font(self, val):
        self.text_output.set_font_size(int(val))

    def click_copy(self):
        text = self.text_output.get_text()
        if self.copy_to_clipboard:
            self.copy_to_clipboard(text)
        else:
            UiUtils.copy_to_clipboard(text)

    def __init__(self, parent=None, settings: GlassUiSettings = None, text="Response"):
        super().__init__(text, parent)
        self.settings = settings
        self.text_entries = []
        # Delegate (if not populated will use the default copy method)
        self.copy_to_clipboard = None

        self.search_results = []
        self.search_index = 0

        layout = QVBoxLayout(self)

        self.text_output = WbScrolledText(self, wrap=True, height_lines=5)
        layout.addWidget(self.text_output, 1)

        # Options row
        opts = QHBoxLayout()
        opts.addWidget(QLabel("JSON format"))
        self.combo_output_format = QComboBox()
        self.combo_output_format.addItems(['raw', 'pretty', 'pretty2'])
        fmt = settings.get(settings.OUTPUT_FORMAT) if settings else "raw"
        if fmt:
            self.combo_output_format.setCurrentText(fmt)
        self.combo_output_format.currentTextChanged.connect(self.changed_output_format)
        opts.addWidget(self.combo_output_format)

        opts.addSpacing(10)
        opts.addWidget(QLabel("Font size"))
        self.combo_output_font = QComboBox()
        self.combo_output_font.addItems(['9', '10', '11', '12', '14', '16'])
        self.combo_output_font.setCurrentText('11')
        self.combo_output_font.currentTextChanged.connect(self.changed_output_font)
        opts.addWidget(self.combo_output_font)
        self.text_output.set_font_size(11)

        opts.addStretch(1)
        button_copy = QPushButton("Copy")
        button_copy.clicked.connect(self.click_copy)
        opts.addWidget(button_copy)
        layout.addLayout(opts)

        # Search row
        search = QHBoxLayout()
        self.search_entry = QLineEdit()
        self.search_entry.setPlaceholderText("Search")
        self.search_entry.setClearButtonEnabled(False)
        self.search_entry.returnPressed.connect(self.search_text)
        self.search_entry.textChanged.connect(self.on_search_text_changed)
        search.addWidget(self.search_entry, 1)

        image_search = UiUtils.pixmap_from_cache("search14.png")
        image_search_disabled = UiUtils.pixmap_from_cache("search14_disabled.png")
        image_next = UiUtils.pixmap_from_cache("arrow_right14.png")
        image_prev = UiUtils.pixmap_from_cache("arrow_left14.png")
        image_next_disabled = UiUtils.pixmap_from_cache("arrow_right14_disabled.png")
        image_prev_disabled = UiUtils.pixmap_from_cache("arrow_left14_disabled.png")
        image_cross = UiUtils.pixmap_from_cache("xmark14.png")

        self.label_clear = ImageLabel(image=image_cross, command=self.clear_search_text)
        search.addWidget(self.label_clear)

        self.search_button = ImageButton(text="Search", image_active=image_search,
                                         image_disabled=image_search_disabled, command=self.search_text)
        self.search_button.setEnabled(False)
        search.addWidget(self.search_button)

        self.label_prev = ImageLabel(image_active=image_prev, image_disabled=image_prev_disabled,
                                     command=self.highlight_previous_search_result)
        search.addWidget(self.label_prev)
        self.label_search_hits = QLabel(self.NO_MATCH_TEXT)
        self.label_search_hits.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_search_hits.setMinimumWidth(60)
        search.addWidget(self.label_search_hits)
        self.label_next = ImageLabel(image_active=image_next, image_disabled=image_next_disabled,
                                     command=self.highlight_next_search_result)
        search.addWidget(self.label_next)
        layout.addLayout(search)

        # Highlight formats
        C = UiPalette.ColorNames
        self.tag_current = "search_highlight"
        self.tag_other = "search_highlight2"
        self.text_output.tag_configure(self.tag_current,
                                       background=UiUtils.default_palette_text_to_color(C.TEXT_HIGHLIGHT_INVERTED_BG),
                                       foreground=UiUtils.default_palette_text_to_color(C.TEXT_HIGHLIGHT_INVERTED))
        self.text_output.tag_configure(self.tag_other,
                                       background=UiUtils.default_palette_text_to_color(C.TEXT_HIGHLIGHT_INVERTED2_BG),
                                       foreground=UiUtils.default_palette_text_to_color(C.TEXT_HIGHLIGHT_INVERTED2))

        # Shortcuts (active when the text output has focus)
        ctx = Qt.ShortcutContext.WidgetShortcut
        for keys, fn in (("Ctrl+F", self.focus_search_entry),
                         ("Ctrl+G", self.highlight_next_search_result),
                         ("Ctrl+N", self.highlight_next_search_result),
                         ("Ctrl+H", self.highlight_previous_search_result),
                         ("Ctrl+P", self.highlight_previous_search_result)):
            sc = QShortcut(QKeySequence(keys), self.text_output)
            sc.setContext(ctx)
            sc.activated.connect(fn)

    def focus_search_entry(self):
        self.search_entry.setFocus()
        self.search_entry.selectAll()

    def search_text(self):
        term = self.search_entry.text()
        if not term:
            return
        self.search_results = self.text_output.find_all(term)
        self.search_button.setEnabled(False)
        if self.search_results:
            self.search_index = -1
            self.highlight_next_search_result()
        else:
            self.text_output.clear_highlights()
            self.label_search_hits.setText(self.NO_MATCH_TEXT)

    def on_search_text_changed(self, _text=None):
        self.reset_search_results()

    def _show_current(self):
        cur = self.search_results[self.search_index]
        others = [r for i, r in enumerate(self.search_results) if i != self.search_index]
        self.text_output.set_highlights(self.tag_other, others)
        self.text_output.set_highlights(self.tag_current, [cur])
        self.text_output.scroll_to_position(cur[0])
        self.label_search_hits.setText(f"{self.search_index + 1} / {len(self.search_results)}")

    def highlight_next_search_result(self):
        if not self.search_results:
            return
        self.search_index = (self.search_index + 1) % len(self.search_results)
        self._show_current()

    def highlight_previous_search_result(self):
        if not self.search_results:
            return
        self.search_index = (self.search_index - 1) % len(self.search_results)
        self._show_current()

    def clear_search_text(self):
        self.search_entry.setText("")  # -> reset_search_results

    def reset_search_results(self):
        """
        Reset the search results and highlights.
        """
        self.text_output.clear_highlights()
        self.search_results = []
        self.search_index = 0
        self.label_search_hits.setText(self.NO_MATCH_TEXT)
        self.search_button.setEnabled(bool(self.search_entry.text()))
