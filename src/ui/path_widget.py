import tkinter
import tkinter as tk
from tkinter import ttk, filedialog, StringVar


class PathWidget(ttk.Frame):
    """
    A widget comprising:
        A folder prompt
        A text entry field
        A "..." button linking to a folder select dialog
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
        if self.on_changed is not None:
            path = self.text_path.get()
            if path != self.last_updated_path:
                print("  Update path")
                self.on_changed(path)
                self.last_updated_path = path

    def click_select_dir(self):
        """
        Open a folder select dialog
        """
        folder_selected = filedialog.askdirectory(initialdir=self.path.get())

        # Cancel is None
        if not folder_selected:
            return

        self.text_path.delete(0, tk.END)
        self.text_path.insert(0, folder_selected)

        self.check_for_update()

    def click_select_file(self):
        """
        Open a file select dialog
        """
        file_selected = filedialog.askopenfilename(initialdir=self.path.get())

        # Cancel is None
        if not file_selected:
            return
        self.text_path.delete(0, tk.END)
        self.text_path.insert(0, file_selected)

        self.check_for_update()

    def on_text_changed(self, str_var):
        """
        Fired every time the text is edited
        """
        # There is an autoupdate timer which is fired if the user stops typing for
        print("on_text_changed: " + str_var.get())
        if self.after_id:
            self.after_cancel(self.after_id)
            self.after_id = None
        if self.idle_refresh_ms_timer:
            self.after_id = self.after(self.idle_refresh_ms_timer, self.check_for_update)

    def get_folder(self):
        """
        Gets the selected text (path). The path does NOT have to exist at this point.
        see get_path() - this should be deprecated, but kept for compatibility.
        """
        return self.get_path()

    def set_folder(self, path):
        """
        Sets the selected text (path). The path does NOT have to exist at this point.
        see set_path() - this should be deprecated, but kept for compatibility.
        """
        self.set_path(path)

    # Aliases for the 'folder' methods which Copilot doesn't predict and (on reflection) are poorly named.
    def get_path(self):
        """
        Gets the selected text (path). The path does NOT have to exist at this point.
        """
        return self.text_path.get()

    def set_path(self, path, force_refresh=False):
        """
        Sets the selected text (path). The path does NOT have to exist at this point.
        """
        # Avoid potentially cyclic calls if the path is the same and we have an on_changed callback.
        if not force_refresh and path == self.path.get():
            return
        self.path.set(path)

    def __init__(self, parent, text="", path="", on_changed=None, select_file=False):
        super().__init__(parent)
        if path is None:
            path = ""
        self.path = StringVar(value=path)
        self.on_changed = on_changed
        self.last_updated_path = None  # The last path we've sent an update for
        self.after_id = None  # The last timer ID (used to cancel/refresh idle timeout)
        self.idle_refresh_ms_timer = 2000  # Auto refresh after manual typing after 'idle' ms. None == disable.

        label_path = ttk.Label(self, text=text)
        label_path.pack(side=tk.LEFT, padx=(0, 10))

        # FIXME: It MAY be better to initialise the StringVar with the path, AND delay this trace.
        #   If the callback references this widget it may not be fully initialised.
        self.path.trace_add("write", lambda name, index, mode, sv=self.path: self.on_text_changed(sv))

        self.text_path = tkinter.Entry(self, borderwidth=1, textvariable=self.path, width=20)
        self.text_path.pack(side=tk.LEFT, fill="x", expand=100)
        self.text_path.bind('<Return>', self.check_for_update)

        open_command = self.click_select_file if select_file else self.click_select_dir

        button_dir = ttk.Button(self, text="...", command=open_command, width=0, padding=0)
        button_dir.pack(side=tk.RIGHT, padx=(10, 0))

        # FIXME: Test for DnD support - needs tkinterDnD2 installed AND you start tkinter with the derived method.
        # try:
        #     self.text_path.drop_target_register(tkinter.DND_FILES)
        #     self.text_path.dnd_bind('<<Drop>>', self.on_text_changed)
        # except (tkinter.TclError, AttributeError):
        #     print("DnD not supported in this environment, ignoring.")

        # If a path is set, we should trigger an update, BUT don't do it synchronously as the caller may not have
        # finished creating the UI.
        self.after_id = self.after(20, self.check_for_update)
