import tkinter
import tkinter as tk
from tkinter import ttk

from .style_utils import STYLE_WARNING_BUTTON, set_buttons_enable


class WebsocketFrame(ttk.Frame):
    """
    Select and monitor a ws
    This is the Monitor Websocket frame/tab in the main UI.
    """

    def reset_output(self):
        self.output_frame.set_text("")

    def update_output(self, text):
        self.output_frame.append_text(text)

    def async_line_update(self, line):
        """
        This is the callback fn for the log download (async) functions as debug lines appear from STDOUT we echo them.
        """
        non_cr_line = line.replace('\n', '')
        print(non_cr_line)
        self.output_frame.append_text(line)
        self.output_frame.update()

    def ws_start(self, api):
        import monitor_websocket
        if self.ws:
            self.ws.kill()
            self.reset_output()
            set_buttons_enable(self.ws_enabled_buttons, False)
            self.status_text.set("Stopped")

        # Hit start when nothing chosen on combo (api=="")
        if len(api) == 0:
            return

        port = 9005  # Default for AS
        # Fudge ascom interface
        if api.find("ascom") != -1:
            port = 9015

        self.ws = monitor_websocket.MonitorWebsocket(self.llama.ip, port=port, api=api, callback=self.async_line_update)
        self.ws.start()
        self.status_text.set("Monitoring: " + api)
        set_buttons_enable(self.ws_enabled_buttons, True)

    def click_ws_start_apps_status(self):
        print("click_ws_start_apps_status")
        self.ws_start("as/apps/status")

    def click_ws_start_player_1_status(self):
        print("click_ws_start_player_1_status")
        self.ws_start("as/players/1/status")

    def click_ws_start_player_2_status(self):
        print("click_ws_start_player_2_status")
        self.ws_start("as/players/2/status")

    def click_ws_start_cherry_status(self):
        print("click_ws_start_cherry_status")
        self.ws_start("as/peripherals/cherry/status")

    def click_ws_start_system_updates(self):
        print("click_ws_start_system_updates")
        self.ws_start("as/system/updates")

    def click_ws_start_cmd(self):
        print("click_ws_start_cmd")
        cmd = self.ws_combo.get()
        self.ws_start(cmd)

    def click_ws_stop(self):
        print("click_ws_stop  ")

        if self.ws:
            self.ws.kill()
        self.status_text.set("Stopped")
        set_buttons_enable(self.ws_enabled_buttons, False)

    def click_ws_sniff(self):
        print("click_ws_sniff")

        port = 9005  # Default for AS
        api = "as/system/updates"

        import monitor_websocket
        monitor_websocket.SniffWebsocket(self.llama.ip, port=port, api=api, callback=self.async_line_update)

    """
    Some of the ws endpoints:
    as/apps/status
    
    as/players/1/status
    as/peripherals/cherry/status
    
    # Mentioned here (not quite sure what it monitors) https://www.stb.bskyb.com/confluence/display/2016/HDMI+Low+Latency
    as/system/updates
    

    5900
    href = sprintf( "vncstb.php?ip=%s&port=%s&key1=%s&key2=%s&key3=%s&key4=%s",
                                  ipaddr, 
                                  port,
                                  typeof(keys[0]) !== 'undefined' ? keys[0] : "",
                                  typeof(keys[1]) !== 'undefined' ? keys[1] : "",
                                  typeof(keys[2]) !== 'undefined' ? keys[2] : "",
                                  typeof(keys[3]) !== 'undefined' ? keys[3] : "");
          
    http://192.168.0.112:8008/pm/packages
    http://192.168.0.112:9005/as/apps/action/refresh
    
 
    http://build01.mw.ethan.bskyb.com/asda/?#
    
    
    """

    as_ws_commands = [{"name": "System setting", "cmd": "as/system/setting/status"},
                      {"name": "System", "cmd": "as/system/status"},
                      {"name": "Services", "cmd": "as/services/status"},
                      {"name": "Player 1", "cmd": "as/players/1/status"},
                      {"name": "Apps", "cmd": "as/apps/status"},
                      {"name": "PVR", "cmd": "as/pvr/status"},
                      {"name": "DownloadQueue", "cmd": "as/downloadqueue/status"},
                      {"name": "DRM", "cmd": "as/drm/status"},
                      {"name": "PVR", "cmd": "as/pvr/activity/status"},
                      {"name": "Diag", "cmd": "as/diag/log"},
                      {"name": "Player 2", "cmd": "as/players/2/status"},
                      {"name": "Network", "cmd": "as/network/status"},
                      {"name": "AudioStreamer", "cmd": "as/audiostreamer/status"},
                      {"name": "AudioStreamer bluetooth", "cmd": "as/audiostreamer/bluetooth/status"},
                      {"name": "Network/wireless", "cmd": "as/network/wireless/scan/status"},
                      {"name": "Test", "cmd": "as/test/stats"},
                      {"name": "Player 1 hls", "cmd": "as/players/1/hls/streamstats"},
                      {"name": "Voice", "cmd": "as/voice/status"},
                      {"name": "Services scan", "cmd": "as/services/scan/status"},
                      {"name": "Healthcheck", "cmd": "as/healthcheck/status"},
                      {"name": "System updates", "cmd": "as/system/updates"},
                      {"name": "BT Remotes", "cmd": "as/peripherals/btremotes/status"},
                      {"name": "Soundbox", "cmd": "as/peripherals/soundbox/status"},
                      {"name": "Metrics", "cmd": "as/metrics/status"},
                      {"name": "Bluetooth", "cmd": "/as/bluetooth/status"},
                      {"name": "BluetoothScan", "cmd": "/as/bluetooth/scan/status"},
                      {"name": "ASCOM***", "cmd": "ascom/system/settings"},
                      {"name": "Cherry", "cmd": "as/peripherals/cherry/status"}]

    def __init__(self, parent, llama, settings, copy_to_clipboard):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama = llama
        self.settings = settings
        self.ws = None

        warning_style = STYLE_WARNING_BUTTON

        frm = ttk.LabelFrame(self, text="Websockets", padding=10)

        frm_quick = ttk.LabelFrame(frm, text="Common", padding=10)
        ws_start_ = ttk.Button(frm_quick, text="apps/status", command=self.click_ws_start_apps_status)
        ws_start_.pack(side=tk.TOP, fill=tk.X, pady=(0, 5))
        ws_start_ = ttk.Button(frm_quick, text="players/1/status", command=self.click_ws_start_player_1_status)
        ws_start_.pack(side=tk.TOP, fill=tk.X, pady=5)
        ws_start_ = ttk.Button(frm_quick, text="players/2/status", command=self.click_ws_start_player_2_status)
        ws_start_.pack(side=tk.TOP, fill=tk.X, pady=5)
        ws_start_ = ttk.Button(frm_quick, text="peripherals/cherry/status", command=self.click_ws_start_cherry_status)
        ws_start_.pack(side=tk.TOP, fill=tk.X, pady=5)
        ws_start_ = ttk.Button(frm_quick, text="system/updates", command=self.click_ws_start_system_updates)
        ws_start_.pack(side=tk.TOP, fill=tk.X, pady=5)
        frm_quick.pack(side=tk.TOP, fill=tk.X, pady=(0, 15))

        combo_ws_list = []
        for cmd in self.as_ws_commands:
            combo_ws_list.append(cmd["cmd"])
        self.ws_combo = ttk.Combobox(frm, values=combo_ws_list, state="readonly", width=20)
        self.ws_combo.pack(side=tk.TOP, fill=tk.X, pady=(15, 5))
        # self.ws_combo.bind("<<ComboboxSelected>>", self.pick_ws_command)
        bt_ws_start_cmd = ttk.Button(frm, text="Start", command=self.click_ws_start_cmd, default="active")
        bt_ws_start_cmd.pack(side=tk.TOP, anchor=tk.NE, pady=(5, 15))

        ws_stop = ttk.Button(frm, text="Stop", command=self.click_ws_stop, style=warning_style)
        ws_stop.pack(side=tk.TOP, fill=tk.X, pady=10)

        # HACK: Test code
        # ws_stop = ttk.Button(frm, text="Sniff", command=self.click_ws_sniff)
        # ws_stop.pack(side=tk.TOP, fill=tk.X, pady=10)

        frm.pack(side=tk.LEFT, anchor=tk.NW)

        self.status_text = tkinter.StringVar()
        self.status_text.set("Stopped")
        self.lb_status = ttk.Label(self, textvariable=self.status_text)
        self.lb_status.pack(side=tk.TOP, anchor=tk.NW, padx=10, pady=(0, 5))

        from ui.output_frame import OutputFrame
        self.output_frame = OutputFrame(self, text="Output", settings=settings)
        self.output_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        self.output_frame.copy_to_clipboard = copy_to_clipboard

        self.ws_enabled_buttons = [ws_stop]
