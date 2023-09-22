import os.path
import tkinter
import tkinter as tk
from tkinter import ttk

from .path_widget import PathWidget
from src.file_utils import delete_folder_contents


class WebsocketFrame(ttk.Frame):
    """
    Select and monitor as ws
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

    def ws_start(self, api):
        import monitor_websocket
        if self.ws:
            self.ws.kill()
            self.update_output("")
        self.ws = monitor_websocket.MonitorWebsocket(self.llama.ip, api=api, callback=self.async_line_update)
        self.ws.start()
        self.status_text.set("Monitoring: " + api)

    def click_ws_start_apps_status(self):
        print("click_ws_start_apps_status")
        self.ws_start("as/apps/status")

    def click_ws_start_player_1_status(self):
        print("click_ws_start_player_1_status")
        self.ws_start("as/players/1/status")



    def click_ws_start_cherry_status(self):
        print("click_ws_start_cherry_status")
        self.ws_start("as/peripherals/cherry/status")
    def click_ws_start_system_updates(self):
        print("click_ws_start_system_updates")
        self.ws_start("as/system/updates")

    def click_ws_stop(self):
        print("click_ws_stop  ")
        self.status_text.set("Stopped")

        self.ws.kill()

    """
    Some of the ws endpoints:
    alias llama_monitor_as_apps_status='$PYTHON_CMD $WS_MONITOR_PATH $LLAMA_IP as/apps/status'
    
    alias llama_monitor_as_players_status='$PYTHON_CMD $WS_MONITOR_PATH $LLAMA_IP as/players/1/status'
    alias llama_monitor_as_peripherals_status='$PYTHON_CMD $WS_MONITOR_PATH $LLAMA_IP as/peripherals/cherry/status'
    
    # Mentioned here (not quite sure what it monitors) https://www.stb.bskyb.com/confluence/display/2016/HDMI+Low+Latency
    alias llama_monitor_as_system_updates='$PYTHON_CMD $WS_MONITOR_PATH $LLAMA_IP as/system/updates'
    """


    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama = llama
        self.settings = settings
        self.ws = None


        warning_style = settings.STYLE_WARNING_BUTTON

        frm = ttk.LabelFrame(self, text="Websockets", padding=10)
        ws_start_ = ttk.Button(frm, text="apps/status", command=self.click_ws_start_apps_status)
        ws_start_.pack(side=tk.TOP, fill=tk.X, pady=10)
        ws_start_ = ttk.Button(frm, text="players/1/status", command=self.click_ws_start_player_1_status)
        ws_start_.pack(side=tk.TOP, fill=tk.X, pady=10)
        ws_start_ = ttk.Button(frm, text="peripherals/cherry/status", command=self.click_ws_start_cherry_status)
        ws_start_.pack(side=tk.TOP, fill=tk.X, pady=10)
        ws_start_ = ttk.Button(frm, text="system/updates", command=self.click_ws_start_system_updates)
        ws_start_.pack(side=tk.TOP, fill=tk.X, pady=10)

        ws_stop = ttk.Button(frm, text="Stop", command=self.click_ws_stop, style=warning_style)
        ws_stop.pack(side=tk.TOP, fill=tk.X, pady=10)

        frm.pack(side=tk.LEFT, anchor=tk.NW)

        self.status_text = tkinter.StringVar()
        self.status_text.set("Stopped")
        self.lb_status = ttk.Label(self, textvariable=self.status_text)
        self.lb_status.pack(side=tk.TOP, anchor=tk.NW, padx=10)

        self.text_output = tkinter.Text(self, width=120, height=40)
        self.text_output.pack(side=tk.LEFT, fill=tk.BOTH, padx=10)



