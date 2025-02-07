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
