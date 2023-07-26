import json

from logtools import get_with_default


glass_cmds = [
    {
        "title": "Cherry version (image)",
        "cmd": "adb shell getprop ro.odm.build.sky.release.version",
        "desc": "The Cherry firmware version (image name)",
        "target": "adb",
    },
    {
        "title": "Cherry sw version",
        "cmd": "adb shell getprop ro.odm.build.sky.swrelease.version",
        "desc": "The Cherry release version (short name)",
        "target": "adb",
    },
    {
        "title": "Cherry hardware model",
        "cmd": "adb shell getprop ro.product.model",
        "desc": "The Cherry model",
        "target": "adb",
    },
    {
        "title": "Cherry MAC",
        "cmd": "adb shell cat /mnt/vendor/persist/br_mac",
        "desc": "The Cherry MAC address",
        "target": "adb",
    },
    {
        "title": "Cherry version",
        "cmd": "adb shell getprop ro.odm.build.sky.release.version",
        "desc": "The Cherry firmware version",
        "target": "adb",
    },
    {
        "title": "Llama restart",
        "cmd": "/sbin/shutdown -r now",
        "desc": "",
        "target": "ssh",
    },
    {
        "title": "AS Inputs",
        "cmd": "curl -s http://127.0.0.1:9001/as/system/inputs",
        "desc": "Status of HDMI inputs",
        "target": "ssh",
    },
    {
        "title": "AS Information",
        "cmd": "curl -s http://127.0.0.1:9001/as/system/information",
        "desc": "",
        "target": "ssh",
    },
    {
        "title": "AS HDMI",
        "cmd": "curl -s http://127.0.0.1:9001/as/system/hdmi",
        "desc": "",
        "target": "ssh",
    },
    {
        "title": "AS State",
        "cmd": "curl -s http://127.0.0.1:9001/as/system/state",
        "desc": "Power related states",
        "target": "ssh",
    },
    {
        "title": "AS API Versions",
        "cmd": "curl -s http://127.0.0.1:9001/as/system/apiversions",
        "desc": "",
        "target": "ssh",
    },
    {
        "title": "AS CEC",
        "cmd": "curl -s http://127.0.0.1:9001/as/system/cec",
        "desc": "",
        "target": "ssh",
    },
    {
        "title": "AS Audio",
        "cmd": "curl -s http://127.0.0.1:9001/as/audio",
        "desc": "",
        "target": "ssh",
    },
    {
        "title": "AS Entitlements",
        "cmd": "curl -s http://127.0.0.1:9001/as/system/entitlements",
        "desc": "",
        "target": "ssh",
    },
    {
        "title": "AS Sleep",
        "cmd": "curl -s http://127.0.0.1:9001/as/system/action/sleep?type=active&reason=SLEEP_TIMER",
        "desc": "UNTESTED",
        "target": "ssh",
    },
    {
        "title": "hdmiMode",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"hdmiMode"}}',
        "desc": "DeviceBridge requesting how Cherry is set to use HDMI (off/normal/allm). Note this is ONLY updated when a new Cherry app is run.",
        "target": "rdk",
    },
    {
        "title": "pairedDeviceMAC",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedDeviceMAC"}}',
        "desc": "DeviceBridge pairedDeviceMAC is the Glass IP",
        "target": "rdk",
    },
    {
        "title": "deviceMAC",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"deviceMAC"}}',
        "desc": "DeviceBridge deviceMAC is the Live (Cherry) IP",
        "target": "rdk",
    },
    {
        "title": "networkedStandbyMode",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"networkedStandbyMode"}}',
        "desc": "DeviceBridge networkedStandbyMode",
        "target": "rdk",
    },
    {
        "title": "pairedHostMAC",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostMAC"}}',
        "desc": "FIXME",
        "target": "rdk",
    },
    {
        "title": "pairedHostSerialNumber",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostSerialNumber"}}',
        "desc": "FIXME",
        "target": "rdk",
    },
    {
        "title": "pairedHostFirmwareVersion",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostFirmwareVersion"}}',
        "desc": "FIXME",
        "target": "rdk",
    },
    {
        "title": "firmwareVersion",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"firmwareVersion"}}',
        "desc": "DeviceBridge firmwareVersion is the Live (Cherry) version",
        "target": "rdk",
    },
    {
        "title": "pairedFirmwareVersion",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedFirmwareVersion"}}',
        "desc": "DeviceBridge pairedFirmwareVersion is the Glass version",
        "target": "rdk",
    },
    {
        "title": "hdmiPhysicalAddress",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"hdmiPhysicalAddress"}}',
        "desc": "DeviceBridge reporting the HDMI id of the Cherry",
        "target": "rdk",
    },
    {
        "title": "getLowLatencyState",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.getLowLatencyState","params":{}}',
        "desc": "The low latency state of the Glass panel. NOT the ALLM state of the Cherry.",
        "target": "rdk",
    },
    {
        "title": "* setLowLatencyState = 1",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.setLowLatencyState","params":{"LowLatencyState":"1"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "* setLowLatencyState = 0",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.setLowLatencyState","params":{"LowLatencyState":"0"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "STANDBY",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "STANDBY","standbyReason": "APIShell"}}',
        "desc": "Puts the Glass into STANDBY",
        "target": "rdk",
    },
    {
        "title": "DEEP_SLEEP",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "DEEP_SLEEP","standbyReason": "APIShell"}}',
        "desc": "Puts the Glass into DEEP_SLEEP",
        "target": "rdk",
    },
    {
        "title": "LIGHT_SLEEP",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "LIGHT_SLEEP","standbyReason": "APIShell"}}',
        "desc": "Puts the Glass into LIGHT_SLEEP",
        "target": "rdk",
    },
    {
        "title": "ON",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "ON","standbyReason": "APIShell"}}',
        "desc": "Turns the Glass ON",
        "target": "rdk",
    },
    {
        "title": "Wipe device for pairing",
        "cmd": '{"jsonrpc": "2.0", "id":1, "method": "org.rdk.DeviceBridge.1.wipeDeviceForNewPairing", "params": {}}',
        "desc": "Wipe Cherry for (re)pairing",
        "target": "rdk",
    },
    {
        "title": "getAllBacklightDimmingModes",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getAllBacklightDimmingModes"}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "getPictureMode",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.2.getPictureMode"}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "getSupportedPictureModes",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getSupportedPictureModes"}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "getVideoFormat",
        "cmd": '{"jsonrpc":"2.0","id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getVideoFormat"}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "getVideoFrameRate",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.1.getVideoFrameRate", "params":{}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "getVideoResolution",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.1.getVideoResolution", "params":{}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "* AVInput.startInput -> 1",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 0, "typeOfInput": "HDMI"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "* AVInput.startInput -> 2",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 1, "typeOfInput": "HDMI"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "* AVInput.startInput -> 3",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 2, "typeOfInput": "HDMI"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "AVInput.getInputDevices",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.getInputDevices","params":{"typeOfInput": "HDMI"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "HdmiCecSink.getActiveSource",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiCecSink.getActiveSource"}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "HdmiCecSink.getDeviceList",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiCecSink.getDeviceList"}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "systeminfo",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "DeviceInfo.1.systeminfo"}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "Controller.1.status",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.status"}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "* Module activate: DisplaySettings",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.DisplaySettings"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "getConnectedVideoDisplays",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.1.getConnectedVideoDisplays"}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 0 (None)",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI0"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 1",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI1"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 2",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI2"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 3",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI3"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "* Module activate: AVInput",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.AVInput"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "AVInput.getSupportedGameFeatures",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getSupportedGameFeatures"}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "AVInput.getGameFeatureStatus ALLM, HDMI 1",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 0,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "AVInput.getGameFeatureStatus ALLM, HDMI 2",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 1,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "AVInput.getGameFeatureStatus ALLM, HDMI 3",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 2,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "* Module activate: HdmiInput",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.HdmiInput"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "HdmiInput.getSupportedGameFeatures",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getSupportedGameFeatures"}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "HdmiInput.getHdmiGameFeatureStatus ALLM, HDMI 1",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 0,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "HdmiInput.getHdmiGameFeatureStatus ALLM, HDMI 2",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 1,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "HdmiInput.getHdmiGameFeatureStatus ALLM, HDMI 3",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 2,"gameFeature": "ALLM"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "* HdmiInput.startHdmiInput HDMI 1",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiInput.startHdmiInput","params": {"portId": "0"}}',
        "desc": "todo",
        "target": "rdk",
    },
    {
        "title": "* HdmiInput.startHdmiInput HDMI 2",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiInput.startHdmiInput","params": {"portId": "1"}}',
        "desc": "todo",
        "target": "rdk",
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
                              target=cmd.get("target"))
            self.commands.append(command)

    def get_cmd_by_title(self, title):
        if len(title) == 0:
            return None

        result = None
        for cmd in self.commands:
            if cmd.get_title() == title:
                result = cmd
                break
        return result

    def get_cmd_name_list(self):
        cmd_list = []
        count = 0
        for cmd in self.commands:
            count += 1
            title = cmd.get_title()
            if len(title) > 0:
                cmd_list.append(title)
        print("Total commands: " + str(count))
        return cmd_list


class Command:
    def __init__(self, title, command, description, target):
        self.title = title
        self.command = command
        self.description = description
        self.target = target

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

    # def __str__(self):
    #     return self.title


def generate_curl_rpc(json_str):
    """
    If target is RDK
    """
    cmd = "curl -X POST -s -d \'" + json_str + "\' http://127.0.0.1:9998/jsonrpc;echo"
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

        # Close the previous with the necessary comma separator
        if not first:
            print("    },")
        first = False

        print("    {")
        print('        "title": "' + title + '",')
        print('        "cmd": ' + "'" + command + "'" + ',')
        print('        "desc": "' + desc + '",')
        print('        "target": "' + target + '",')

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
