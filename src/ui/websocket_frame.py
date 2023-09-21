import os.path
import tkinter
import tkinter as tk
from tkinter import ttk

from .path_widget import PathWidget
from src.file_utils import delete_folder_contents


class WebsocketFrame(ttk.Frame):
    """
    FIXME: TEST class to monitor ws
    """

    def update_output(self, text):
        self.text_output.delete(1.0, tk.END)
        self.text_output.insert(1.0, text)

    def async_line_update(self, line):
        """
        This is the callback fn for the log download (async) functions as debug lines appear from STDOUT we echo them.
        """
        non_cr_line = line.replace('\n', '')
        print(non_cr_line)
        self.text_output.insert(tk.END, line)
        self.text_output.see(tk.END)
        self.text_output.update()

    def click_ws_start(self):
        print("click_ws_start  ")
        import monitor_websocket
        # python3 monitor-websocket.py 10.54.41.127 as/peripherals/cherry/status
        ws = monitor_websocket.MonitorWebsocket(self.llama.ip, api="as/players/1/status",
                                                callback=self.async_line_update)
        ws.run()

    def click_ws_stop(self):
        print("click_ws_stop  ")
        # self.llama.cherry_logs_delete()

    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama = llama
        self.settings = settings

        self.text_output = tkinter.Text(self, width=120, height=40)
        self.text_output.pack(side=tk.TOP)

        warning_style = settings.STYLE_WARNING_BUTTON

        glass_delete_logs = ttk.Button(self, text="Stop", command=self.click_ws_stop, style=warning_style)
        glass_delete_logs.pack(side=tk.LEFT)

        glass_download_logs = ttk.Button(self, text="Start", command=self.click_ws_start)
        glass_download_logs.pack(side=tk.LEFT)



