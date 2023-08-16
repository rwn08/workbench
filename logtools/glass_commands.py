import json
from typing import Set, Any

# from logtools import get_with_default

from json_utils import get_with_default

# TODO: Review these commands
# https://wiki.at.sky/display/CHY/AV+Cast+Thunder+API

glass_cmds = [
    {
        "title": "Cherry processes (top)",
        "cmd": 'adb shell top -b -n1 -m20',
        "desc": "The Cherry process list as shown by 'top' (default to 20 - change or remove m parameter). NOTE: sh will appear high in the list as the command is processed through ssh.",
        "target": "adb",
        "group": "Cherry",
    },
    {
        "title": "Cherry version (image)",
        "cmd": 'adb shell getprop ro.odm.build.sky.release.version',
        "desc": "The Cherry firmware version (image name)",
        "target": "adb",
        "group": "Cherry",
    },
    {
        "title": "Cherry sw version",
        "cmd": 'adb shell getprop ro.odm.build.sky.swrelease.version',
        "desc": "The Cherry release version (short name)",
        "target": "adb",
        "group": "Cherry",
    },
    {
        "title": "Cherry hardware model",
        "cmd": 'adb shell getprop ro.product.model',
        "desc": "The Cherry model",
        "target": "adb",
        "group": "Cherry",
    },
    {
        "title": "Cherry MAC",
        "cmd": 'adb shell cat /mnt/vendor/persist/br_mac',
        "desc": "The Cherry MAC address",
        "target": "adb",
        "group": "Cherry",
    },
    {
        "title": "Cherry check XConf exclusion",
        "cmd": 'adb shell ls /opt/swupdate.conf',
        "desc": "Checks if the Cherry XConf exclusion file is present.",
        "target": "adb",
        "group": "Cherry",
    },
    {
        "title": "Cherry set XConf exclusion (DISABLE XConf)",
        "cmd": 'adb shell touch /opt/swupdate.conf',
        "desc": "Creates the Cherry XConf exclusion file.",
        "target": "adb",
        "group": "Cherry",
    },
    {
        "title": "Cherry remove XConf exclusion",
        "cmd": 'adb shell rm /opt/swupdate.conf',
        "desc": "Removes the Cherry XConf exclusion file.",
        "target": "adb",
        "group": "Cherry",
    },
    {
        "title": "Llama restart",
        "cmd": '/sbin/shutdown -r now',
        "desc": "",
        "target": "ssh",
        "group": "Llama",
    },
    {
        "title": "Llama processes (top)",
        "cmd": 'top -b -n1 | head -n35',
        "desc": "Snapshot of top processes CPU use",
        "target": "ssh",
        "group": "Llama",
    },
    {
        "title": "AS Inputs",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/inputs',
        "desc": "Status of HDMI inputs",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Information",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/information',
        "desc": "Comprehensive information",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Device Information",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/deviceinformation',
        "desc": "Brief information",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS HDMI",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/hdmi',
        "desc": "",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS State",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/state',
        "desc": "Power related states",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS API Versions",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/apiversions',
        "desc": "",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS CEC",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/cec',
        "desc": "",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Audio",
        "cmd": 'curl -s http://127.0.0.1:9001/as/audio',
        "desc": "",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Apps",
        "cmd": 'curl -s http://127.0.0.1:9001/as/apps',
        "desc": "",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Entitlements",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/entitlements',
        "desc": "",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Display",
        "cmd": 'curl -s http://127.0.0.1:9001/as/display',
        "desc": "???",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Services",
        "cmd": 'curl -s http://127.0.0.1:9001/as/services',
        "desc": "???",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS OTT",
        "cmd": 'curl -s http://127.0.0.1:9001/as/ott',
        "desc": "???",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Pin",
        "cmd": 'curl -s http://127.0.0.1:9001/as/pin',
        "desc": "Status of PIN retries",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS IPConfig",
        "cmd": 'curl -s http://127.0.0.1:9001/as/network/ipconfig/settings',
        "desc": "IPConfig status",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Bootstate",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/bootstate',
        "desc": "Bootstate - TODO: More detail, NORMAL is the only output I've seen",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Time",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/time',
        "desc": "Time and UTC offset (BST=3600)",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Bluetooth paired devices",
        "cmd": 'curl -s http://127.0.0.1:9001/as/bluetooth/paireddevices',
        "desc": "Lists Bluetooth devices and their status",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Current build config",
        "cmd": 'curl -s http://127.0.0.1:9001/as/configmanager/currentbuildconfig',
        "desc": "Configuration of the current build",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Current dynamic config",
        "cmd": 'curl -s http://127.0.0.1:9001/as/configmanager/currentdynamicconfig',
        "desc": "Current dynamic config info (verbose)",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Capabilities",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/capabilities',
        "desc": "Capabilities; hdr, uhd...",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Maintenance status",
        "cmd": 'curl -s http://127.0.0.1:9001/as/test/maintenancestatus',
        "desc": "*Might* be the countdown to the next maintenance window.",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Player preferences",
        "cmd": 'curl -s http://127.0.0.1:9001/as/test/playerpreferences',
        "desc": "jspp player prefs.",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS preferences",
        "cmd": 'curl -s http://127.0.0.1:9001/as/test/preferences',
        "desc": "Preferences inc accountId and DeviceID",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Get stubbed",
        "cmd": 'curl -s http://127.0.0.1:9001/as/test/getstubbed',
        "desc": "Looks like AS calls which are stubbed. You can try them (change the URL keeping /as/).",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AS Sleep",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/action/sleep?type=active&reason=SLEEP_TIMER',
        "desc": "FIXME - looks like this doesn't work",
        "target": "ssh",
        "group": "AS",
    },
    {
        "title": "AppService help",
        "cmd": 'appsservicectl --help',
        "desc": "Print help for appservicectl module (appsserviced manager)",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService log level DEBUG",
        "cmd": 'appsservicectl set-log-level DEBUG',
        "desc": "Sets DEBUG level logging",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService log level INFO (highest?)",
        "cmd": 'appsservicectl set-log-level INFO',
        "desc": "Sets INFO level logging",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService log level MILESTONE",
        "cmd": 'appsservicectl set-log-level MILESTONE',
        "desc": "Sets MILESTONE level logging",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService log level WARNING",
        "cmd": 'appsservicectl set-log-level WARNING',
        "desc": "Sets WARNING level logging",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService log level ERROR",
        "cmd": 'appsservicectl set-log-level ERROR',
        "desc": "Sets ERROR level logging",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService log level FATAL",
        "cmd": 'appsservicectl set-log-level FATAL',
        "desc": "Sets FATAL level logging",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService compositor bk color BLACK (default)",
        "cmd": 'appsservicectl set-test-preference compositorbkgndcolor "#000000"',
        "desc": "Sets the compositor background color to the default BLACK",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService compositor bk color MAGENTA",
        "cmd": 'appsservicectl set-test-preference compositorbkgndcolor "#800080"',
        "desc": "Sets the compositor background color to magenta",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService compositor bk color RED",
        "cmd": 'appsservicectl set-test-preference compositorbkgndcolor "#800000"',
        "desc": "Sets the compositor background color to red",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService video overlay ON",
        "cmd": 'appsservicectl set-test-preference compositordebugoverlay true',
        "desc": "Adds the overlay ",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService video overlay OFF",
        "cmd": 'appsservicectl set-test-preference compositordebugoverlay false',
        "desc": "FIXME",
        "target": "ssh",
        "group": "AppService",
    },

    {
        "title": "AppService compositor tiles ON",
        "cmd": 'appsservicectl set-test-preference compositordebugmode true',
        "desc": "FIXME",
        "target": "ssh",
        "group": "AppService",
    },
    {
        "title": "AppService compositor tiles OFF",
        "cmd": 'appsservicectl set-test-preference compositordebugmode false',
        "desc": "FIXME",
        "target": "ssh",
        "group": "AppService",
    },

    {
        "title": "get connection status",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getConnectionStatus","params":{}}',
        "desc": "DeviceBridge requesting the connection status.",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "Reboot device (Cherry)",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.rebootDevice","params":{}}',
        "desc": "DeviceBridge requesting the Cherry reboot.",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "hdmiMode",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"hdmiMode"}}',
        "desc": "DeviceBridge requesting how Cherry is set to use HDMI (off/normal/allm). Note this is ONLY updated when a new Cherry app is run.",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "pairedDeviceMAC",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedDeviceMAC"}}',
        "desc": "DeviceBridge pairedDeviceMAC is the Glass IP",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "deviceMAC",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"deviceMAC"}}',
        "desc": "DeviceBridge deviceMAC is the Live (Cherry) MAC",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "networkedStandbyMode",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"networkedStandbyMode"}}',
        "desc": "DeviceBridge networkedStandbyMode",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "pairedHostMAC",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostMAC"}}',
        "desc": "FIXME",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "pairedHostSerialNumber",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostSerialNumber"}}',
        "desc": "FIXME",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "pairedHostFirmwareVersion",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostFirmwareVersion"}}',
        "desc": "FIXME",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "firmwareVersion",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"firmwareVersion"}}',
        "desc": "DeviceBridge firmwareVersion is the Live (Cherry) version",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "pairedFirmwareVersion",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedFirmwareVersion"}}',
        "desc": "DeviceBridge pairedFirmwareVersion is the Glass version",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "hdmiPhysicalAddress",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"hdmiPhysicalAddress"}}',
        "desc": "DeviceBridge reporting the HDMI id of the Cherry",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "getLowLatencyState",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.getLowLatencyState","params":{}}',
        "desc": "The low latency state of the Glass panel. NOT the ALLM state of the Cherry.",
        "target": "rdk",
        "group": "Rdk TV",
    },
    {
        "title": "* setLowLatencyState = 1",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.setLowLatencyState","params":{"LowLatencyState":"1"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk TV",
    },
    {
        "title": "* setLowLatencyState = 0",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.setLowLatencyState","params":{"LowLatencyState":"0"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk TV",
    },
    {
        "title": "STANDBY",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "STANDBY","standbyReason": "APIShell"}}',
        "desc": "Puts the Glass into STANDBY",
        "target": "rdk",
        "group": "Llama",
    },
    {
        "title": "DEEP_SLEEP",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "DEEP_SLEEP","standbyReason": "APIShell"}}',
        "desc": "Puts the Glass into DEEP_SLEEP",
        "target": "rdk",
        "group": "Llama",
    },
    {
        "title": "LIGHT_SLEEP",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "LIGHT_SLEEP","standbyReason": "APIShell"}}',
        "desc": "Puts the Glass into LIGHT_SLEEP",
        "target": "rdk",
        "group": "Llama",
    },
    {
        "title": "ON",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "ON","standbyReason": "APIShell"}}',
        "desc": "Turns the Glass ON",
        "target": "rdk",
        "group": "Llama",
    },
    {
        "title": "Wipe device for pairing",
        "cmd": '{"jsonrpc": "2.0", "id":1, "method": "org.rdk.DeviceBridge.1.wipeDeviceForNewPairing", "params": {}}',
        "desc": "Wipe Cherry for (re)pairing",
        "target": "rdk",
        "group": "Bridge",
    },
    {
        "title": "getAllBacklightDimmingModes",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getAllBacklightDimmingModes"}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
    },
    {
        "title": "getPictureMode",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.2.getPictureMode"}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
    },
    {
        "title": "getSupportedPictureModes",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getSupportedPictureModes"}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
    },
    {
        "title": "getVideoFormat",
        "cmd": '{"jsonrpc":"2.0","id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getVideoFormat"}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
    },
    {
        "title": "getVideoFrameRate",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.1.getVideoFrameRate", "params":{}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
    },
    {
        "title": "getVideoResolution",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.1.getVideoResolution", "params":{}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
    },
    {
        "title": "* AVInput.startInput -> 1",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 0, "typeOfInput": "HDMI"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVInput",
    },
    {
        "title": "* AVInput.startInput -> 2",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 1, "typeOfInput": "HDMI"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVInput",
    },
    {
        "title": "* AVInput.startInput -> 3",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 2, "typeOfInput": "HDMI"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVInput",
    },
    {
        "title": "AVInput.getInputDevices",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.getInputDevices","params":{"typeOfInput": "HDMI"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVInput",
    },
    {
        "title": "HdmiCecSink.getActiveSource",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiCecSink.getActiveSource"}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk HdmiCec",
    },
    {
        "title": "HdmiCecSink.getDeviceList",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiCecSink.getDeviceList"}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk HdmiCec",
    },
    {
        "title": "systeminfo",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "DeviceInfo.1.systeminfo"}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk",
    },
    {
        "title": "Controller.1.status",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.status"}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk",
    },
    {
        "title": "* Module activate: DisplaySettings",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.DisplaySettings"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
    },
    {
        "title": "getConnectedVideoDisplays",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.1.getConnectedVideoDisplays"}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 0 (None)",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI0"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 1",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI1"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 2",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI2"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 3",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI3"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
    },
    {
        "title": "* Module activate: AVInput",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.AVInput"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVInput",
    },
    {
        "title": "AVInput.getSupportedGameFeatures",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getSupportedGameFeatures"}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVInput",
    },
    {
        "title": "AVInput.getGameFeatureStatus ALLM, HDMI 1",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 0,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVInput",
    },
    {
        "title": "AVInput.getGameFeatureStatus ALLM, HDMI 2",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 1,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVInput",
    },
    {
        "title": "AVInput.getGameFeatureStatus ALLM, HDMI 3",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 2,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVInput",
    },
    {
        "title": "* Module activate: HdmiInput",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.HdmiInput"}}',
        "desc": "This is needed to wake the HdmiInput module.",
        "target": "rdk",
        "group": "Rdk HdmiInput",
    },
    {
        "title": "HdmiInput.getSupportedGameFeatures",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getSupportedGameFeatures"}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk HdmiInput",
    },
    {
        "title": "HdmiInput.getHdmiGameFeatureStatus ALLM, HDMI 1",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 0,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk HdmiInput",
    },
    {
        "title": "HdmiInput.getHdmiGameFeatureStatus ALLM, HDMI 2",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 1,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk HdmiInput",
    },
    {
        "title": "HdmiInput.getHdmiGameFeatureStatus ALLM, HDMI 3",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 2,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk HdmiInput",
    },
    {
        "title": "* HdmiInput.startHdmiInput HDMI 1",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiInput.startHdmiInput","params": {"portId": "0"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk HdmiInput",
    },
    {
        "title": "* HdmiInput.startHdmiInput HDMI 2",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiInput.startHdmiInput","params": {"portId": "1"}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk HdmiInput",
    },
    {
        "title": "AVCast connection status",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.AVCast.1.getConnectionStatus", "params":{}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVCast",
    },
    {
        "title": "AVCast device status",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.AVCast.1.getDeviceStatus", "params":{}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVCast",
    },
    {
        "title": "AVCast audio capabilities",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.AVCast.1.getAudioCapabilities", "params":{}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVCast",
    },
    {
        "title": "AVCast video capabilities",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.AVCast.1.getVideoCapabilities", "params":{}}',
        "desc": "todo",
        "target": "rdk",
        "group": "Rdk AVCast",
    },
    {
        "title": "TIP: Secret CAL/APP scene",
        "cmd": 'none',
        "desc": "Launch any Cherry/CAL app and enter:\nPLAY + 7327\n... to exit press 0",
        "target": "tip",
        "group": "[TIPS]",
    },
    {
        "title": "Omnia",
        "cmd": 'https://omnia.si.producthub.sky',
        "desc": "Home of Logs and Cherry/Live firmware images.",
        "target": "url",
        "group": "[UTILITIES]",
    },
    {
        "title": "RDK Portal",
        "cmd": 'https://rdkportal.ccp.xcal.tv/builds?image_name=SKTL11AEI_',
        "desc": "Home of Llama/Glass firmware images. (URL defaults to Llama UK images)",
        "target": "url",
        "group": "[UTILITIES]",
    },
    {
        "title": "RDK Analytics Portal",
        "cmd": 'https://rdkanalyticsportal.r53.xcal.sky/home/#/logs/file',
        "desc": "Home of Llama/Glass logs. (See also Omnia)",
        "target": "url",
        "group": "[UTILITIES]",
    },
    {
        "title": "Screen Gateway",
        "cmd": 'http://$LLAMA_IP:5800',
        "desc": "",
        "target": "url",
        "group": "[UTILITIES]",
    },
    {
        "title": "Appserviced Gateway",
        "cmd": 'http://$LLAMA_IP:8090/index.html',
        "desc": "",
        "target": "url",
        "group": "[UTILITIES]",
    }

]


default_commands = None


def get_default_commands():
    global default_commands
    if default_commands is None:
        default_commands = GlassCommands()
    return default_commands


class GlassCommands:
    def __init__(self):
        self.commands = []
        for cmd in glass_cmds:
            command = Command(title=cmd.get("title"), command=cmd.get("cmd"), description=cmd.get("desc"),
                              target=cmd.get("target"), group=cmd.get("group"))
            command.alias = cmd.get('alias')
            self.commands.append(command)

    def get_cmd_by_attribute(self, attribute, value):
        if not value:
            return None

        result = None
        for cmd in self.commands:
            if cmd.__getattribute__(attribute) == value:
                result = cmd
                break
        return result

    def get_cmd_by_title(self, title):
        return self.get_cmd_by_attribute('title', title)

    def get_cmd_by_alias(self, alias):
        return self.get_cmd_by_attribute('alias', alias)

    def get_cmd_name_list(self, attribute=None, value=None):
        cmd_list = []
        count = 0

        if value == 'All':
            attribute = None

        for cmd in self.commands:
            if attribute:
                if cmd.__getattribute__(attribute) != value:
                    continue
            count += 1
            title = cmd.get_title()
            if len(title) > 0:
                cmd_list.append(title)
        print("Total commands: " + str(count))
        return cmd_list

    def get_cmd_attribute_set(self, name):
        result = set()
        count = 0
        for cmd in self.commands:
            count += 1
            value = cmd.__getattribute__(name)
            if value:
                result.add(value)
        print("Total values: " + str(count))
        return result


class Command:
    def __init__(self, title, command, description, target, group):
        self.title = title
        self.command = command
        self.description = description
        self.target = target
        self.group = group
        self.alias = None

    def generate_ssh_command(self) -> str:
        target = self.get_target()
        result = self.get_command()  # default to raw
        if target == "rdk":
            result = generate_curl_rpc(result)
        return result

    def get_title(self):
        return self.title

    def get_description(self):
        return self.description

    def get_command(self):
        return self.command

    def get_target(self):
        return self.target

    def get_response_is_json(self):
        # TODO: populate from data
        if self.target == "url":
            return False
        else:
            return True

    # def __str__(self):
    #     return self.title


def generate_curl_rpc(json_str):
    """
    If target is RDK
    """
    cmd = "curl -X POST -s -d \'" + json_str + "\' http://127.0.0.1:9998/jsonrpc"
    return cmd


def cmds_reserialise():
    """
    Pretty serialise the commands - this lets you control order and programmatically add params if needed
    """
    print("glass_cmds = [")
    first = True

    for cmd in glass_cmds:
        title = cmd.get('title')
        desc = cmd.get('desc')
        command = cmd.get('cmd')
        target = get_with_default(cmd, 'target', "rdk")  # rdk, raw (determines the 'wrapper' curl endpoint)
        group = get_with_default(cmd, 'group', target)  # rdk, raw (determines the 'wrapper' curl endpoint)
        alias = get_with_default(cmd, 'alias', title.replace(' ', ''))
        # Close the previous with the necessary comma separator
        if not first:
            print("    },")
        first = False

        print("    {")
        print('        "title": "' + title + '",')
        print('        "alias": "' + alias + '",')
        print('        "cmd": ' + "'" + command + "'" + ',')
        print('        "desc": "' + desc + '",')
        print('        "target": "' + target + '",')
        print('        "group": "' + group + '",')

    print("    }")
    print("]")


def json_format_cmd_array():
    """
    UNUSED - possible option to take the command array and export it as a JSON file.
    This creates an issue with all the JSON commands in a JSON file - all the quotes need escaping and it's horrible.
    The goal of having something human editable is lost. It appears better to use the Python source to define JSON
    where Python allows single quoting and hence it's easier to go from a text command to source code.
    """
    formatted = []
    for cmd in glass_cmds:
        cmd_text = cmd.get("cmd")
        print(cmd_text)
        obj = {}
        inner = json.loads(cmd_text)
        obj['cmd'] = cmd_text
        obj['name'] = inner['method']
        obj['desc'] = ''
        formatted.append(obj)

    json_blob = json.dumps(formatted)
    import os as os
    path = os.path.join(os.getcwd(), "commands.json")

    print(path)

    file = open(path, "w")
    # magic happens here to make it pretty-printed
    file.write(json.dumps(formatted, indent=4))
    file.close()
