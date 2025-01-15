import re
import json
from pprint import pprint

import string_utils


def extract_json_from_log(log_data):
    # Regular expression to match the JSON part of the log line
    json_pattern = re.compile(r'/(?<=uploaded : ).*')

    # List to store extracted JSON objects
    json_objects = []

    # Split the log data into lines
    lines = log_data.split('\n')

    # Iterate over each line
    for line in lines:
        # Search for JSON part in the line
        match = json_pattern.search(line)
        if match:
            # Extract JSON part and parse it
            json_str = match.group()
            try:
                json_obj = json.loads(json_str)
                json_objects.append(json_obj)
            except json.JSONDecodeError:
                pass

    return json_objects


def lines_to_json(lines):
    json_obj = None
    try:
        text = "".join(lines)
        text = text.replace("�", "")
        json_obj = json.loads(text)
    except json.JSONDecodeError as err:
        print(err)
        pass
    return json_obj


def extract_json_from_log2(log_data):
    # List to store extracted JSON objects
    json_objects = []

    # Split the log data into lines
    lines = log_data.split('\n')

    chunk = []

    # Iterate over each line
    for line in lines:

        idx = line.find("TELELOGIGNORE")

        if idx != -1:
            fragment = string_utils.extract_after_text(line, "uploaded : ")

            if fragment:
                print(fragment)
                chunk.append(fragment)
        else:
            if chunk:
                json_obj = lines_to_json(chunk)
                if json_obj:
                    json_objects.append(json_obj)
                chunk = []
    if chunk:
        json_obj = lines_to_json(chunk)
        if json_obj:
            json_objects.append(json_obj)
    return json_objects


# Log data provided by the user
log_data = """241111-16:15:54.493 1897 3007 [mod=RDKMgr  ,lvl=DEBUG] uploadDataInChunks: on attempt number 1 telemetry data upload was successful via xconf on chunk number 1
241111-16:15:54.493 1897 3007 [mod=RDKMgr  ,lvl=DEBUG] uploadDataInChunks: Telemetry chunk 1 uploaded, Chunkdata Size : 4774
241111-16:15:54.493 1897 3007 [mod=RDKMgr  ,lvl=DEBUG] TELELOGIGNORE Telemetry chunk 1 LogLine 0 uploaded : {"searchResult":[{"serialNumber":"VC09SK0222100402F"},{"Time":"2024-11-11 16:15:54"},{"mac":"d4:52:ee:ff:aa:bd"},{"PartnerId":"sky-uk"},{"pmi":"SKVC11LER"},{"Version":"SKVC11LER_user_release-keys_241111114228"},{"Experience":"VC"},{"Profile":"RDKV"},{"pairedMac":"B0:3E:51:FF:F1:A2"},{"ProductClass":"Camera"},{"chunkSequence":"1"},{"APP_INFO_Launched_split":"Displayed us.zoom.tv/us.zoom.zoompresence.LauncherActivity: +137ms | Displayed us.zoom.tv/zoom.us.azr.touch.mainscreen.ui.MainBoardActivity: +491ms | Displayed com.android.settings/.FallbackHome: +405ms | Displayed uk.sky.cherry.launcher/.CherryLauncher: +769ms | Displayed uk.sky.cherry.launcher/.CherryLauncher: +779ms"},{"SYS_INFO_Mem_TopApps_split":"Top memory consuming apps : system_server:5.6,zygote64:3.8,com.android.systemui:3.6,/vendor/bin/hw/android.hardware.camera.provider@2.4-service_64:3.5,zygote:3.3,uk.sky.cherry.launcher:2�
241111-16:15:54.493 1897 3007 [mod=RDKMgr  ,lvl=DEBUG] TELELOGIGNORE Telemetry chunk 1 LogLine 1 uploaded : .8,com.android.settings:2.5,uk.sky.cherry:2.4,org.rdk.cast:2.3,com.sky.cherry.devicemanagerservice:2.2 "},{"HdmiPort_split":"getHDMIPhysicalAddress HDMIPort=HDMIPort 1 | getHDMIPhysicalAddress HDMIPort=HDMIPort 1 | getHDMIPhysicalAddress HDMIPort=HDMIPort 1 | getHDMIPhysicalAddress HDMIPort=HDMIPort 1 | getHDMIPhysicalAddress HDMIPort=HDMIPort 1 | getHDMIPhysicalAddress HDMIPort=HDMIPort 1"},{"XCONF_INFO_MTLS_split":"XCONF_DCM_MTLS : DynamicXpki | XCONF_DCM_MTLS : DynamicXpki | XCONF_DCM_MTLS : DynamicXpki | XCONF_DCM_MTLS : DynamicXpki | XCONF_DCM_MTLS : DynamicXpki"},{"DONGLE_INFO_StemFwVer_split":"<updateStemFwVersionProperty:465>: Setting FW version [1.2.2] | <updateStemFwVersionProperty:465>: Setting FW version [1.2.2]"},{"FWXCONF_INFO_MTLS_split":"XCONF_FW_MTLS : TLS used, communicating to CI Xconf | XCONF_FW_MTLS : TLS used, communicating to CI Xconf"},{"DEVICE_INFO_GyroTilt_split�
241111-16:15:54.493 1897 3007 [mod=RDKMgr  ,lvl=DEBUG] TELELOGIGNORE Telemetry chunk 1 LogLine 2 uploaded : ":"[Telemetry] Current tilt value:  0.360993        | [Telemetry] Current tilt value:  0.339387       "},{"cherrystem_ser_split":"STEM SerialData:SerialNo: VA05SK0233400008H | STEM SerialData:SerialNo: VA05SK0233400008H"},{"MVMNT_INFO_AppVersion_split":"Found UI Package Information: MVMNT LIVE TV v1.12.7 [ com.withutraining.tv ]"},{"XCONF_INFO_DM_EndpointURL_split":"DM_Xconf_Endpoint : EU Prod Main | DM_Xconf_Endpoint : EU Prod Main"},{"XCONF_INFO_FW_EndpointURL_split":"FW_Xconf_Endpoint : NA CI Main | FW_Xconf_Endpoint : NA CI Main"},{"APP_INFO_LaunchIntent_split":"Creating launch intent from package name: us.zoom.tv"},{"DEV_INFO_HWVersion_split":" HW CAD value = 1 |  HW CAD value = 1"},{"AVCAST_INFO_USING_DYNAMICXPKI":"8"},{"CH_WARN_TimeNotValid":"2"},{"CH_INFO_TimeValid":"2"},{"CH_INFO_JavaNullPointExc":"3"},{"CHERRY_ERR_IllStateExptn":"2"},{"CH_WARN_NotReadyToAdt":"3"},{"APP_INFO_Lau�
241111-16:15:54.493 1897 3007 [mod=RDKMgr  ,lvl=DEBUG] TELELOGIGNORE Telemetry chunk 1 LogLine 3 uploaded : nch":"7"},{"NTWK_INFO_connectedEthernet":"26"},{"NWK_INFO_WIFI_Connected":"10"},{"CHERRY_TEST_JdwpEvntNtLdg":"67"},{"SYST_ERR_RegexCompile":"10"},{"DEV_INFO_HWDeviceType_PROD":"4"},{"SYS_ERROR_ENETUNREACH":"6"},{"LOGTAR_INFO_App_Logs_Included":"2"},{"CHERRY_ERR_FileNotFoundExptn":"22"},{"DONGLE_INFO_HdmiPort_1":"6"},{"SYS_INFO_GLASS_PairingRetained":"1"},{"DONGLE_INFO_StemSerialised":"2"},{"DONGLE_INFO_StemConnected":"2"},{"APP_INFO_LaunchIntent":"1"},{"PWR_INFO_ActiveMode":"2"},{"SYS_INFO_NETWORK_Success":"2"},{"SYS_INFO_NETWORK_Failure":"2"},{"AVC_ERROR_CntrlConnFail":"2"},{"SYS_INFO_GLASS_ConnectionSuccess":"2"},{"APP_INFO_ZoomLaunch":"1"},{"REBOOT_INFO_ powerOff":"2"},{"REBOOT_INFO_ powerOn":"2"},{"LOG_INFO_UploadSuccess":"1"},{"SYS_INFO_Reboot":"1"},{"NTWK_INFO_connectedEthernet":"26"},{"NWK_INFO_WIFI_Connected":"10"},{"CHERRY_INFO_TelProfileSyncTime":"16:15:47 PM"},{"SYS_INFO_CPU_C�
241111-16:15:54.493 1897 3007 [mod=RDKMgr  ,lvl=DEBUG] TELELOGIGNORE Telemetry chunk 1 LogLine 4 uploaded : puPolicy6MaxFrq_split":"2515 MHz"},{"SYS_INFO_CPU_CpuPolicy0MaxFrq_split":"1708 MHz"},{"SYS_INFO_CPU_CpuPolicy6CurrentFrq_split":"2515 MHz"},{"SYS_INFO_CPU_CpuPolicy0CurrentFrq_split":"1708 MHz"},{"SYS_INFO_GPU_GovernorPolicy_split":"msm-adreno-tz"},{"SYS_INFO_GPU_MaxClock_split":"780 MHz"},{"SYS_INFO_GPU_CurrentClock_split":"430 MHz"},{"SYS_INFO_GPU_NormalizedLoad_split":"0.00 %"},{"DEV_INFO_HWVersion_split":"CAD PP2 PROD"},{"SYS_INFO_STORAGE_Used_split":"4.0G"},{"SYS_INFO_STORAGE_Available_split":"78%"},{"SYS_INFO_STORAGE_Total_split":"19G"},{"PWR_INFO_USB_MaxPower_split":"0.639W"},{"PWR_INFO_USB_Power_split":"0.639W"},{"SYS_INFO_RebootReason_split":"power,pon:_triggered_from_usb"},{"SYS_INFO_GPU_Load_split":"0 %"},{"THERMAL_ZONE_TMP_split":"36 C"},{"TMP_INFO_CAMERA_TempMax_split":"0 C"},{"TMP_INFO_CAMERA_TempCurrent_split":"0 C"},{"TMP_INFO_CAMERA_TempCurrent_split":"0 C"},{"TMP_INFO_�
241111-16:15:54.493 1897 3007 [mod=RDKMgr  ,lvl=DEBUG] TELELOGIGNORE Telemetry chunk 1 LogLine 5 uploaded : FAN_RpmMax_split":"0"},{"TMP_INFO_FAN_RpmMax_split":"0"},{"TMP_INFO_FAN_RpmCurrent_split":"0"},{"SYS_INFO_Mem_Free_split":"74.14%"},{"SYS_INFO_MEM_Used_split":"980 M"},{"SYS_INFO_totalUptime":"45"},{"SYS_INFO_CPU_Load_split":"0.49 %"},{"SYS_INFO_MEM_Total_split":"3790 M"}"""

if __name__ == "__main__":
    # Extract JSON objects from the log data

    # FIXME: Expecting ',' delimiter: line 1 column 4773 (char 4772), it may be the lines are truncated.
    extracted_json = extract_json_from_log2(log_data)

    # Print the extracted JSON objects
    for obj in extracted_json:
        print(json.dumps(obj, indent=4))
