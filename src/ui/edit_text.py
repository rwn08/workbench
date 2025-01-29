import tkinter as tk

from _tkinter import TclError


class EditText(tk.Text):
    """
    Text which gives a callback on ANY change
    https://stackoverflow.com/questions/40617515/python-tkinter-text-modified-callback

    """

    def __init__(self, *args, **kwargs):
        """A text widget that report on internal widget commands"""
        tk.Text.__init__(self, *args, **kwargs)

        # create a proxy for the underlying widget
        self._orig = self._w + "_orig"
        self.tk.call("rename", self._w, self._orig)
        self.tk.createcommand(self._w, self._proxy)

    def _proxy(self, command, *args):
        cmd = (self._orig, command) + args
        result = None
        try:
            result = self.tk.call(cmd)
        except TclError as error:
            # There seems to be a problem with pasting
            print("TclError exception: " + str(error))

        if command in ("insert", "delete", "replace"):
            self.event_generate("<<TextModified>>")

        return result

    def get_text(self):
        text = self.get("1.0", "end-1c")
        return text

    """
    Interesting note on cget and widget configs:
    https://stackoverflow.com/questions/3221908/is-it-possible-to-get-widget-settings-in-tkinter
    
    """

    def set_text(self, text):
        state = self.cget('state')
        if state != 'normal':
            self.configure(state="normal")

        self.delete(1.0, tk.END)
        if text:
            self.insert(1.0, text)

        self.configure(state=state)

    def clear(self):
        self.delete(1.0, tk.END)
