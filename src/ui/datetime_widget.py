import tkinter
import tkinter as tk
from datetime import datetime
from tkinter import ttk, filedialog, StringVar


class DateTimeWidget(ttk.Frame):
    """
    TODO: FIXME: Work in PROGRESS...


    A widget comprising:
        A text entry field
        A "x" validated feedback label
        e.g.
            Select log folder: [   type here    ]  [...]
    An on_changed fn is triggered when either:
        Folder select dialog is closed
        Text is changed and user hits <Return>
        Text is changed and an idle period (default 2sec) expires
    """

    def check_for_update(self, dummy=None):
        """
        We should only send an update if the path has changed.
        """
        print("Check")
        if self.on_changed is not None:
            path = self.text_entry.get()
            if path != self.last_updated_path:
                print("  Update path")
                self.on_changed(path)
                self.last_updated_path = path

    def on_text_changed(self, str_var):
        """
        Fired every time the text is edited
        """
        # There is an autoupdate timer which is fired if the user stops typing for
        print("on_text_changed: " + str_var.get())
        # FIXME: Side-effect of validation
        dummy = self.get_datetime()

        if self.after_id:
            self.after_cancel(self.after_id)
            self.after_id = None
        if self.idle_refresh_ms_timer:
            self.after_id = self.after(self.idle_refresh_ms_timer, self.check_for_update)

    def validate_time(self, text):
        result: datetime | None = None
        time_text = self.text_entry.get()

        valid_indicator = "✓"
        try:
            result = datetime.fromisoformat(time_text)
        except ValueError as err:
            valid_indicator = "⨯"
        self.label_valid.configure(text=valid_indicator)

        return result

    def get_datetime(self):
        """
        Gets the selected text's datetime representation. OR None if invalid.
        """
        # FIXME:
        result: datetime | None = None
        time_text = self.text_entry.get()

        valid_indicator = "✓"
        try:
            result = datetime.fromisoformat(time_text)
        except ValueError as err:
            valid_indicator = "⨯"
        self.label_valid.configure(text=valid_indicator)

        return result

    def set_text(self, text):
        self.text_entry.delete(0, tk.END)
        self.text_entry.insert(0, text)

    def set_datetime(self, time):
        if time is not None:
            self.set_text(str(time))
        else :
            self.set_text("")

    def __init__(self, parent, prompt_text="", time_text="", on_changed=None):
        super().__init__(parent)
        if time_text is None:
            time_text = ""
        self.time_text = StringVar()
        self.on_changed = on_changed
        self.last_updated_path = None       # The last path we've sent an update for
        self.after_id = None                # The last timer ID (used to cancel/refresh idle timeout)
        self.idle_refresh_ms_timer = 2000   # Auto refresh after manual typing after 'idle' ms. None == disable.

        label_prompt = ttk.Label(self, text=prompt_text)
        label_prompt.pack(side=tk.LEFT, padx=(0, 10))

        self.time_text.trace("w", lambda name, index, mode, sv=self.time_text: self.on_text_changed(sv))

        self.text_entry = ttk.Entry(self, textvariable=self.time_text, width=60)
        self.text_entry.insert(0, time_text)
        self.text_entry.pack(side=tk.LEFT, fill="x", expand=100)
        self.text_entry.bind('<Return>', self.check_for_update)

        self.label_valid = ttk.Label(self, text="-", width=20)
        self.label_valid.pack(side=tk.LEFT, padx=(10, 0))
