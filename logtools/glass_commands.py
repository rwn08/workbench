import json

glass_cmds = [
    ['hdmiMode', '',
     '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"hdmiMode"}}'],
    ['pairedDeviceMAC', '',
     '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedDeviceMAC"}}'],
    ['deviceMAC', '',
     '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"deviceMAC"}}'],
    ['networkedStandbyMode', '',
     '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"networkedStandbyMode"}}'],
    ['pairedHostMAC', '',
     '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostMAC"}}'],
    ['pairedHostSerialNumber', '',
     '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostSerialNumber"}}'],
    ['pairedHostFirmwareVersion', '',
     '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostFirmwareVersion"}}'],
    ['firmwareVersion', '',
     '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"firmwareVersion"}}'],
    ['pairedFirmwareVersion', '',
     '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedFirmwareVersion"}}'],
    ['hdmiMode', '',
     '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"hdmiMode"}}'],
    ['hdmiPhysicalAddress', '',
     '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"hdmiPhysicalAddress"}}'],
    ['getLowLatencyState', '',
     '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.getLowLatencyState","params":{}}'],
    ['', '',
     '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.setLowLatencyState","params":{"LowLatencyState":"1"}}'],
    ['', '',
     '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.setLowLatencyState","params":{"LowLatencyState":"0"}}'],
    ['STANDBY', '',
     '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "STANDBY","standbyReason": "APIShell"}}'],
    ['DEEP_SLEEP', '',
     '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "DEEP_SLEEP","standbyReason": "APIShell"}}'],
    ['LIGHT_SLEEP', '',
     '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "LIGHT_SLEEP","standbyReason": "APIShell"}}'],
    ['ON', '',
     '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "ON","standbyReason": "APIShell"}}'],
    ['getAllBacklightDimmingModes', '',
     '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getAllBacklightDimmingModes"}'],
    ['getPictureMode', '', '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.2.getPictureMode"}'],
    ['getSupportedPictureModes', '',
     '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getSupportedPictureModes"}'],
    ['getVideoFormat', '', '{"jsonrpc":"2.0","id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getVideoFormat"}'],
    ['getVideoFrameRate', '',
     '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.1.getVideoFrameRate", "params":{}}'],
    ['getVideoResolution', '',
     '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.1.getVideoResolution", "params":{}}'],
    ['', '',
     '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 0, "typeOfInput": "HDMI"}}'],
    ['', '',
     '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 1, "typeOfInput": "HDMI"}}'],
    ['', '',
     '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 2, "typeOfInput": "HDMI"}}'],
    ['', '', '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.getInputDevices","params":{"typeOfInput": "HDMI"}}'],
    ['HdmiCecSink.getActiveSource', '', '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiCecSink.getActiveSource"}'],
    ['HdmiCecSink.getDeviceList', '', '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiCecSink.getDeviceList"}'],
    ['systeminfo', '', '{"jsonrpc":"2.0","id":"3","method": "DeviceInfo.1.systeminfo"}'],
    ['Controller.1.status', '', '{"jsonrpc":"2.0","id":"3","method": "Controller.1.status"}'],
    ['', '',
     '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.DisplaySettings"}}'],
    ['getConnectedVideoDisplays', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.1.getConnectedVideoDisplays"}'],
    ['', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI0"}}'],
    ['', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI1"}}'],
    ['', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI2"}}'],
    ['', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI3"}}'],
    ['', '', '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.AVInput"}}'],
    ['', '', '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getSupportedGameFeatures"}'],
    ['', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 0,"gameFeature": "ALLM"}}'],
    ['', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 1,"gameFeature": "ALLM"}}'],
    ['', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 2,"gameFeature": "ALLM"}}'],
    ['', '',
     '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.HdmiInput"}}'],
    ['HdmiInput.getSupportedGameFeatures', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getSupportedGameFeatures"}'],
    ['HdmiInput.getHdmiGameFeatureStatus:ALLM, port 0', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 0,"gameFeature": "ALLM"}}'],
    ['HdmiInput.getHdmiGameFeatureStatus:ALLM, port 1', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 1,"gameFeature": "ALLM"}}'],
    ['HdmiInput.getHdmiGameFeatureStatus:ALLM, port 2', '',
     '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 2,"gameFeature": "ALLM"}}'],
    ['', '', '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiInput.startHdmiInput","params": {"portId": "0"}}'],
    ['', '', '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiInput.startHdmiInput","params": {"portId": "1"}}']
]


def get_cmd_by_title(title):
    if len(title) == 0:
        return None

    result = None
    for cmd in glass_cmds:
        if cmd[0] == title:
            result = cmd
            break
    return result


def get_cmd_name_list():
    cmd_list = []
    for cmd in glass_cmds:
        title = cmd[0]
        if len(title) > 0:
            cmd_list.append(title)
    return cmd_list

def generate_curl_rpc(json_str):
    cmd = "curl -X POST -s -d \'" + json_str + "\' http://127.0.0.1:9998/jsonrpc;echo"
    return cmd



def json_format_cmd_array():
    """
    UNUSED - possible option to take the command array and export it as a JSON file.
    This creates an issue with all the JSON commands in a JSON file - all the quotes need escaping and it's horrible.
    The goal of having something human editable is lost. It appears better to use the Python source to define JSON
    where Python allows single quoting and hence it's easier to go from a text command to source code.
    """
    formatted = []
    for cmd in glass_cmds:
        print(cmd[2])
        obj = {}
        inner = json.loads(cmd[2])
        obj['cmd'] = cmd[2]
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
