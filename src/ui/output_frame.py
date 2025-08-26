import json
import pprint
import tkinter.messagebox
import tkinter as tk
from tkinter import ttk, scrolledtext

import json_utils
from glassuisettings import GlassUiSettings
from .image_widgets import ImageLabel, ImageButton
from .tk_utils import TkUtils
from .ui_components import get_image_resource_modal
from .wbscrolledtext import WbScrolledText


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
        @return:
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
            # Another attempt at forcing line-per-NV-pair formatting, try DeviceAppManager for problem case.
            # result = json.dumps(json.loads(json_str), indent=4, ensure_ascii=False)
        except:
            ...
            # result = "<<< JSON PARSE FAILED - showing RAW >>>\n" + self.raw_text
    return result


class OutputFrame(ttk.LabelFrame):

    def set_text(self, text, is_json=True):
        self.add_text(text, is_json=is_json, overwrite=True)

    def append_text(self, text, is_json=True):
        self.add_text(text, is_json=is_json, overwrite=False)

    def add_text(self, text, is_json=True, overwrite=True):
        if overwrite:
            self.text_entries = [OutputEntry(text, is_json)]
        else:
            self.text_entries.append(OutputEntry(text, is_json))
        output_format = self.output_format_var.get()

        text = self.format_output(output_format)
        self.update_output_panel(text)

        # Reset the search results
        self.reset_search_results()

    def format_output(self, format_type: str):
        result = []
        for item in self.text_entries:  # type: OutputEntry
            result.append(item.get_formatted(format_type))

        return "\n".join(result)

    def update_output_panel(self, raw_str):
        """
        Update the output panel with the JSON (internal)
        Client code should usually use set_text.
        """
        if raw_str is None:
            raw_str = ""
        self.text_output.delete(1.0, tk.END)
        self.text_output.insert(1.0, raw_str)
        self.text_output.update()

    def changed_output_format(self, var):
        val = var.get()
        self.settings.set(self.settings.OUTPUT_FORMAT, val)
        self.update_output_panel(self.format_output(val))
        return

    def changed_output_font(self, var):
        val = var.get()
        # TODO: Consider using settings
        # self.settings.set(self.settings.OUTPUT_FORMAT, val)

        size = int(val)

        mono_font = tk.font.nametofont("TkFixedFont").copy()
        mono_font.configure(size=size)

        # Font param can be a tuple: font=('Arial', 16, 'bold')
        self.text_output.configure(font=mono_font)
        return

    def click_copy(self):
        if self.copy_to_clipboard:
            self.copy_to_clipboard(self.text_output.get(1.0, tk.END))
        else:
            # tk.messagebox.showwarning("Warning", "copy_to_clipboard delegate not populated.")
            TkUtils.copy_to_clipboard(self.text_output.get(1.0, tk.END))

    def __init__(self, parent, settings: GlassUiSettings, **kwargs):
        super().__init__(parent, padding=10, **kwargs)
        self.settings = settings

        self.text_entries = []
        # Delegate (if not populated will use the settings copy method)
        self.copy_to_clipboard = None

        self.text_output = WbScrolledText(self, wrap="word", height=5)
        self.text_output.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 5))

        self.options_frame = ttk.Frame(self)
        self.options_frame.pack(side=tk.TOP, fill=tk.X, expand=False)

        fm = self.options_frame

        self.label_title = ttk.Label(fm, text="JSON format")
        self.label_title.pack(side=tk.LEFT, padx=(0, 5))

        self.output_format_var = tkinter.StringVar()
        self.output_format_var.set(settings.get(settings.OUTPUT_FORMAT))
        combo_output_format = ttk.Combobox(fm, textvariable=self.output_format_var,
                                           values=('raw', 'pretty', 'pretty2'), state='readonly', width=8)
        combo_output_format.pack(side=tk.LEFT, anchor=tk.W)
        self.output_format_var.trace_add("write",
                                         lambda name, index, mode,
                                                var=self.output_format_var: self.changed_output_format(
                                             var))

        self.label_title = ttk.Label(fm, text="Font size")
        self.label_title.pack(side=tk.LEFT, padx=(16, 5))

        self.output_font_var = tkinter.StringVar()
        self.output_font_var.set('11')
        # self.output_font_var.set(settings.get(settings.OUTPUT_FORMAT))
        combo_output_font = ttk.Combobox(fm, textvariable=self.output_font_var,
                                         values=('9', '10', '11', '12', '14', '16'), state='readonly', width=2)
        combo_output_font.pack(side=tk.LEFT, anchor=tk.W, padx=(0, 0))
        self.output_font_var.trace_add("write",
                                       lambda name, index, mode, var=self.output_font_var: self.changed_output_font(
                                           var))

        button_copy = ttk.Button(fm, text="Copy", command=self.click_copy)
        button_copy.pack(side=tk.RIGHT)

        self.search_frame = ttk.Frame(self)
        self.search_frame.pack(side=tk.TOP, fill=tk.X, expand=False)

        fm = self.search_frame

        self.search_var = tkinter.StringVar()
        self.search_var.set("")
        self.search_entry = ttk.Entry(fm, textvariable=self.search_var, width=8)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.search_entry.bind("<Return>", self.search_text)
        self.search_var.trace_add("write",
                                  lambda name, index, mode, sv=self.search_var: self.on_search_text_changed(sv))

        image_search = TkUtils.photoimage_from_cache("search14.png")
        image_search_disabled = TkUtils.photoimage_from_cache("search14_disabled.png")
        image_next = TkUtils.photoimage_from_cache("arrow_right14.png")
        image_prev = TkUtils.photoimage_from_cache("arrow_left14.png")
        image_next_disabled = TkUtils.photoimage_from_cache("arrow_right14_disabled.png")
        image_prev_disabled = TkUtils.photoimage_from_cache("arrow_left14_disabled.png")
        image_cross = TkUtils.photoimage_from_cache("xmark14.png")

        # Search results summary x of y
        # Show/hide search button

        from ui.style_utils import STYLE_TOGGLE_BUTTON
        self.label_clear = ImageLabel(fm, image=image_cross, compound=tk.CENTER,
                                      command=self.clear_search_text)
        self.label_clear.pack(side=tk.LEFT, padx=0, pady=4)

        self.search_button = ImageButton(fm, text="Search", image_active=image_search,
                                         image_disabled=image_search_disabled, command=self.search_text,
                                         compound=tk.LEFT, style=STYLE_TOGGLE_BUTTON)
        self.search_button.pack(side=tk.LEFT, padx=5)
        self.search_button.configure(state=tk.DISABLED)

        self.no_match_text = "- / -"

        self.label_prev = ImageLabel(fm, image=image_prev, image_disabled=image_prev_disabled, compound=tk.CENTER,
                                     command=self.highlight_previous_search_result)
        self.label_prev.pack(side=tk.LEFT, padx=0, pady=4)
        self.label_search_hits = ttk.Label(fm, text=self.no_match_text, anchor=tk.CENTER)
        self.label_search_hits.pack(side=tk.LEFT, padx=5, pady=4)
        self.label_next = ImageLabel(fm, image_active=image_next, image_disabled=image_next_disabled,
                                     compound=tk.CENTER,
                                     command=self.highlight_next_search_result)
        self.label_next.pack(side=tk.LEFT, padx=0, pady=4)

        self.search_results = []
        self.search_index = 0
        self.search_highlight = None

        from ui.style_utils import UiPalette

        search_highlight_bg_color = TkUtils.default_palette_text_to_color(
            UiPalette.ColorNames.TEXT_HIGHLIGHT_INVERTED_BG)
        search_highlight_fg_color = TkUtils.default_palette_text_to_color(
            UiPalette.ColorNames.TEXT_HIGHLIGHT_INVERTED)
        self.search_highlight_tag = "search_highlight"
        self.text_output.tag_configure(self.search_highlight_tag, background=search_highlight_bg_color,
                                       foreground=search_highlight_fg_color)
        search_highlight2_bg_color = TkUtils.default_palette_text_to_color(
            UiPalette.ColorNames.TEXT_HIGHLIGHT_INVERTED2_BG)
        search_highlight2_fg_color = TkUtils.default_palette_text_to_color(
            UiPalette.ColorNames.TEXT_HIGHLIGHT_INVERTED2)
        self.search_highlight2_tag = "search_highlight2"
        self.text_output.tag_configure(self.search_highlight2_tag, background=search_highlight2_bg_color,
                                       foreground=search_highlight2_fg_color)

        self.text_output.bind("<KeyRelease>", self.clear_search_highlight)
        # self.text_output.bind("<Button-1>", self.clear_search_highlight)
        # self.text_output.bind("<FocusIn>", self.clear_search_highlight)
        # self.text_output.bind("<FocusOut>", self.clear_search_highlight)
        self.text_output.bind("<Control-f>", self.focus_search_entry)
        self.text_output.bind("<Control-F>", self.focus_search_entry)

        self.text_output.bind("<Control-g>", self.highlight_next_search_result)
        self.text_output.bind("<Control-G>", self.highlight_next_search_result)
        self.text_output.bind("<Control-h>", self.highlight_previous_search_result)
        self.text_output.bind("<Control-H>", self.highlight_previous_search_result)
        self.text_output.bind("<Control-n>", self.highlight_next_search_result)
        self.text_output.bind("<Control-N>", self.highlight_next_search_result)
        self.text_output.bind("<Control-p>", self.highlight_previous_search_result)
        self.text_output.bind("<Control-P>", self.highlight_previous_search_result)

        self.text_output.bind("<Control-a>", self.select_all)
        self.text_output.bind("<Control-A>", self.select_all)

    def focus_search_entry(self, event=None):
        self.search_entry.focus()
        print("Focus search entry")
        return "break"

    def search_text(self, event=None):
        print("Search text")
        search_term = self.search_var.get()
        if not search_term:
            return

        self.clear_search_all_highlights()

        self.search_results = []
        start_index = '1.0'
        while True:
            start_index = self.text_output.search(search_term, start_index, nocase=True, stopindex=tk.END)
            if not start_index:
                break
            end_index = f"{start_index}+{len(search_term)}c"

            self.text_output.tag_add(self.search_highlight2_tag, start_index, end_index)
            self.search_results.append((start_index, end_index))

            start_index = end_index

        self.search_button.config(state=tk.DISABLED)

        if self.search_results:
            self.search_index = -1
            self.search_highlight = None
            self.highlight_next_search_result()
        else:
            self.label_search_hits.config(text=self.no_match_text)
        return "break"

    def on_search_text_changed(self, sv):
        """
        Enable/disable the search button based on the search text.
        @param sv:
        @return:
        """
        # Reset the search results
        self.reset_search_results()

    def highlight_next_search_result(self, event=None):
        print("Highlight next search result")

        if not self.search_results:
            return

        if self.search_highlight:
            self.text_output.tag_remove(self.search_highlight_tag, *self.search_highlight)
            self.text_output.tag_add(self.search_highlight2_tag, *self.search_highlight)

        self.search_index = (self.search_index + 1) % len(self.search_results)
        self.search_highlight = self.search_results[self.search_index]
        self.text_output.tag_remove(self.search_highlight2_tag, *self.search_highlight)
        self.text_output.tag_add(self.search_highlight_tag, *self.search_highlight)
        self.text_output.see(self.search_highlight[0])
        self.label_search_hits.config(text=f"{self.search_index + 1} / {len(self.search_results)}")
        return "break"

    def highlight_previous_search_result(self, event=None):
        print("Highlight previous search result")

        if not self.search_results:
            return

        if self.search_highlight:
            self.text_output.tag_remove(self.search_highlight_tag, *self.search_highlight)
            self.text_output.tag_add(self.search_highlight2_tag, *self.search_highlight)

        self.search_index = (self.search_index - 1) % len(self.search_results)
        self.search_highlight = self.search_results[self.search_index]
        self.text_output.tag_remove(self.search_highlight2_tag, *self.search_highlight)
        self.text_output.tag_add(self.search_highlight_tag, *self.search_highlight)
        self.text_output.see(self.search_highlight[0])
        self.label_search_hits.config(text=f"{self.search_index + 1} / {len(self.search_results)}")
        return "break"

    def clear_search_highlight(self, event=None):
        print("Clear search highlight")
        if self.search_highlight:
            self.text_output.tag_remove(self.search_highlight_tag, *self.search_highlight)
            self.search_highlight = None
        return "break"

    def clear_search_text(self, event=None):
        print("Clear search text")

        self.search_var.set("")
        self.search_button.config(state=tk.DISABLED)
        self.text_output.tag_remove(self.search_highlight_tag, 1.0, tk.END)
        self.text_output.tag_remove(self.search_highlight2_tag, 1.0, tk.END)
        return "break"

    def clear_search_all_highlights(self, event=None):
        """
        Clear all search highlights in the output panel.
        @param event:
        @return:
        """
        print("Clear all search highlights")
        self.text_output.tag_remove(self.search_highlight_tag, 1.0, tk.END)
        self.text_output.tag_remove(self.search_highlight2_tag, 1.0, tk.END)
        return "break"

    def select_all(self, event=None):
        """
        Select all text in the output panel.
        @param event:
        @return:
        """
        print("Select all")
        self.text_output.tag_add(tk.SEL, '1.0', 'end')
        self.text_output.mark_set(tk.INSERT, '1.0')
        self.text_output.see(tk.INSERT)
        return "break"

    def reset_search_results(self):
        """
        Reset the search results and highlight.
        """
        self.clear_search_all_highlights()
        self.search_results = []
        self.search_index = 0
        self.search_highlight = None
        self.label_search_hits.config(text=self.no_match_text)

        search_term = self.search_var.get()
        if search_term:
            self.search_button.config(state=tk.NORMAL)
        else:
            self.search_button.config(state=tk.DISABLED)
