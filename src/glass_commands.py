import json

# from json_utils import get_with_default
from json_utils import *

# from logtools import get_with_default

# Some extra commands/documentation here:
# https://wiki.at.sky/display/CHY/AV+Cast+Thunder+API
# https://wiki.at.sky/display/CHY/Implemented+-+Device+Bridge+API
# See also, detailing WS/AS/Thunder: https://wiki.at.sky/pages/viewpage.action?pageId=520457414

# See below for a number of debug options:
# https://www.stb.bskyb.com/confluence/pages/viewpage.action?pageId=82512057

# See AS documentation /system/setting /<setting> - there's a LOT to fill in.
# AS documents it's own calls, see AS/methods call (in Workbench).
"""
Command format:
    {
        "title": "Name as it appears in combos/lists",
        "alias": "Short name that is NOT user facing, used so code can invoke a command",
        "cmd": 'The command line txt e.g. ls -l',
        "desc": "A user facing friendly description of the function.",
        "target": "adb | ssh | url | tip | raw | rdk",
            adb - command is sent to adb, ensuring 'adb connect' issued prior to execution
            ssh - command is sent to the llama via ssh
            rdk - command is sent to RDK (ssh + extra wrapper to format the RDK command)
            url - command is sent to web-browser
            raw - command executed on local machine - consider Win/Mac portability
        "group": "The filter group of the command [UTILITIES]",
        "format": "raw | json - a hint to the output window to allow 'pretty' formatting.",
    },

"""

"""
Check:
curl -X POST -s -d '{"jsonrpc":"2.0","id":23,"method":"org.rdk.System.2.getPlatformConfiguration","params":{}}' http://127.0.0.1:9998/jsonrpc
"""

glass_cmds = [
    {
        "title": "Cherry processes (top)",
        "alias": "CherryTop",
        "cmd": 'adb shell top -b -n1 -m20',
        "desc": "The Cherry process list as shown by 'top' (default to 20 - change or remove m parameter). NOTE: sh will appear high in the list as the command is processed through ssh.",
        "target": "adb",
        "group": "Cherry",
        "format": "raw",
    },
    {
        "title": "Cherry version (image)",
        "alias": "Cherryversion(image)",
        "cmd": 'adb shell getprop ro.odm.build.sky.release.version',
        "desc": "The Cherry firmware version (image name)",
        "target": "adb",
        "group": "Cherry",
        "format": "raw",
    },
    {
        "title": "Cherry sw version",
        "alias": "Cherryswversion",
        "cmd": 'adb shell getprop ro.odm.build.sky.swrelease.version',
        "desc": "The Cherry release version (short name)",
        "target": "adb",
        "group": "Cherry",
        "format": "raw",
    },
    {
        "title": "Cherry hardware model",
        "alias": "Cherryhardwaremodel",
        "cmd": 'adb shell getprop ro.product.model',
        "desc": "The Cherry model",
        "target": "adb",
        "group": "Cherry",
        "format": "raw",
    },
    {
        "title": "Cherry MAC",
        "alias": "CherryMAC",
        "cmd": 'adb shell cat /mnt/vendor/persist/br_mac',
        "desc": "The Cherry MAC address",
        "target": "adb",
        "group": "Cherry",
        "format": "raw",
    },
    {
        "title": "Cherry check XConf exclusion",
        "alias": "CherrycheckXConfexclusion",
        "cmd": 'adb shell ls /opt/swupdate.conf',
        "desc": "Checks if the Cherry XConf exclusion file is present.",
        "target": "adb",
        "group": "Cherry",
        "format": "raw",
    },
    {
        "title": "Cherry set XConf exclusion (DISABLE XConf)",
        "alias": "CherrysetXConfexclusion(DISABLEXConf)",
        "cmd": 'adb shell touch /opt/swupdate.conf',
        "desc": "Creates the Cherry XConf exclusion file.",
        "target": "adb",
        "group": "Cherry",
        "format": "raw",
    },
    {
        "title": "Cherry remove XConf exclusion",
        "alias": "CherryremoveXConfexclusion",
        "cmd": 'adb shell rm /opt/swupdate.conf',
        "desc": "Removes the Cherry XConf exclusion file.",
        "target": "adb",
        "group": "Cherry",
        "format": "raw",
    },
    {
        "title": "Llama restart",
        "alias": "LlamaRestart",
        "cmd": '/sbin/shutdown -r now >/dev/null &',
        "switches": "-f",
        "desc": "Llama restart/shutdown.\nNote: The 'shutdown -r now' is sufficient on device, the rest is to ensure the ssh session is closed and the process can exit.",
        "target": "ssh",
        "group": "Llama",
        "format": "raw",
    },
    {
        "title": "Llama processes (top)",
        "alias": "LlamaTop",
        "cmd": 'top -b -n1 | head -n35',
        "desc": "Snapshot of top processes CPU use",
        "target": "ssh",
        "group": "Llama",
        "format": "raw",
    },
    {
        "title": "Llama processes tree (pstree)",
        "alias": "LlamaTree",
        "cmd": 'pstree -p',
        "desc": "The process tree, including PIDs",
        "target": "ssh",
        "group": "Llama",
        "format": "raw",
    },
    {
        "title": "Llama check XConf exclusion",
        "alias": "LlamaCheckXConfExclusion",
        "cmd": 'ls /opt/swupdate.conf',
        "desc": "Checks if the Llama XConf exclusion file is present.",
        "target": "ssh",
        "group": "Llama",
        "format": "raw",
    },
    {
        "title": "Llama set XConf exclusion (DISABLE XConf)",
        "alias": "LlamaSetXConfExclusion(DISABLEXConf)",
        "cmd": 'touch /opt/swupdate.conf',
        "desc": "Creates the Llama XConf exclusion file.",
        "target": "ssh",
        "group": "Llama",
        "format": "raw",
    },
    {
        "title": "Llama remove XConf exclusion",
        "alias": "LlamaRemoveXConfExclusion",
        "cmd": 'rm /opt/swupdate.conf',
        "desc": "Removes the Llama XConf exclusion file.",
        "target": "ssh",
        "group": "Llama",
        "format": "raw",
    },
    {
        "title": "AS Inputs",
        "alias": "ASInputs",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/inputs',
        "desc": "Status of HDMI inputs",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Methods",
        "alias": "ASMethods",
        "cmd": 'curl -s http://127.0.0.1:9001/as/methods',
        "desc": "Get AS to list available methods",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Player 1 stop",
        "alias": "ASPlayer1Stop",
        "cmd": 'curl -d "" http://127.0.0.1:9001/as/players/1/action/stop 2>/dev/null',
        "desc": "Player 1 stop playback",
        "target": "ssh",
        "group": "AS",
        "format": "raw",
    },
    {
        "title": "AS Player 2 stop",
        "alias": "ASPlayer2Stop",
        "cmd": 'curl -d "" http://127.0.0.1:9001/as/players/2/action/stop 2>/dev/null',
        "desc": "Player 2 stop playback",
        "target": "ssh",
        "group": "AS",
        "format": "raw",
    },
    {
        "title": "AS Player 1 watch HDMI1",
        "alias": "ASPlayer1WatchHdmi1",
        "cmd": 'curl -d "" http://127.0.0.1:9001/as/players/1/action/watchinput?portid=HDMI1 2>/dev/null',
        "desc": "Player 1 watch HDMI1",
        "target": "ssh",
        "group": "AS",
        "format": "raw",
    },
    {
        "title": "AS Player 1 watch HDMI2",
        "alias": "ASPlayer1WatchHdmi2",
        "cmd": 'curl -d "" http://127.0.0.1:9001/as/players/1/action/watchinput?portid=HDMI2 2>/dev/null',
        "desc": "Player 1 watch HDMI2",
        "target": "ssh",
        "group": "AS",
        "format": "raw",
    },
    {
        "title": "AS Player 1 watch HDMI3",
        "alias": "ASPlayer1WatchHdmi3",
        "cmd": 'curl -d "" http://127.0.0.1:9001/as/players/1/action/watchinput?portid=HDMI3 2>/dev/null',
        "desc": "Player 1 watch HDMI3",
        "target": "ssh",
        "group": "AS",
        "format": "raw",
    },
    {
        "title": "AS Player 2 watch HDMI1",
        "alias": "ASPlayer2WatchHdmi1",
        "cmd": 'curl -d "" http://127.0.0.1:9001/as/players/2/action/watchinput?portid=HDMI1 2>/dev/null',
        "desc": "Player 2 watch HDMI1",
        "target": "ssh",
        "group": "AS",
        "format": "raw",
    },
    {
        "title": "AS Player 2 watch HDMI2",
        "alias": "ASPlayer2WatchHdmi2",
        "cmd": 'curl -d "" http://127.0.0.1:9001/as/players/2/action/watchinput?portid=HDMI2 2>/dev/null',
        "desc": "Player 2 watch HDMI2",
        "target": "ssh",
        "group": "AS",
        "format": "raw",
    },
    {
        "title": "AS Player 2 watch HDMI3",
        "alias": "ASPlayer2WatchHdmi3",
        "cmd": 'curl -d "" http://127.0.0.1:9001/as/players/2/action/watchinput?portid=HDMI3 2>/dev/null',
        "desc": "Player 2 watch HDMI3",
        "target": "ssh",
        "group": "AS",
        "format": "raw",
    },
    {
        "title": "EPGVersion",
        "alias": "EPGVersion",
        "cmd": 'curl -s http://127.0.0.1:9001/as/apps | grep -C 3 EPG_UI | grep version | cut -f4 -d\\"',
        "desc": "EPG/IUI/IMMUI version. This captures the EPG widget version as listed in the AS Apps call.\nThis is likely to ONLY be applicable to RDKe devices.",
        "target": "ssh",
        "group": "AS",
        "format": "raw",
    },
    {
        "title": "EPGWidget",
        "alias": "EPGWidget",
        "cmd": "grep -o 'epg.*wgt' /opt/logs/sky-messages.log",
        "desc": "EPG/IUI/IMMUI widget name. This captures the EPG widget from the sky-messages.log file.\nThis is likely to ONLY be applicable to RDKe devices.",
        "target": "ssh",
        "group": "AS",
        "format": "raw",
    },
    {
        "title": "AS Information",
        "alias": "ASInformation",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/information',
        "desc": "AS information, including: IP, serial, f/w version, uptime, ram, cpu load.",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Device Information",
        "alias": "ASDeviceInformation",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/deviceinformation',
        "desc": "Brief information, including ASVersion, Serial, IP",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS HDMI",
        "alias": "ASHDMI",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/hdmi',
        "desc": "HDMI configuration",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS State",
        "alias": "ASState",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/state',
        "desc": "Power related states, including last known state and resume reason.",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS API Versions",
        "alias": "ASAPIVersions",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/apiversions',
        "desc": "The versions of AS APIs",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS CEC",
        "alias": "ASCEC",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/cec',
        "desc": "CEC version",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Audio",
        "alias": "ASAudio",
        "cmd": 'curl -s http://127.0.0.1:9001/as/audio',
        "desc": "AS HDMI audio capabilities",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Apps",
        "alias": "ASApps",
        "cmd": 'curl -s http://127.0.0.1:9001/as/apps',
        "desc": "AS application information, including enablements, certificates, blocked, pin locked...",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS AppIds",
        "alias": "ASAppIds",
        "cmd": 'curl -s http://127.0.0.1:9001/as/apps |grep appId | cut -f4 -d\\"',
        "desc": "AS application ids only. See AS Apps for complete (unfiltered) info.",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS App Catalogue URI",
        "alias": "ASAppCatalogue",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/setting/appCatalogueURI',
        "desc": "The appCatalogue URI",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Entitlements",
        "alias": "ASEntitlements",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/entitlements',
        "desc": "Lists the active entitlements",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Display",
        "alias": "ASDisplay",
        "cmd": 'curl -s http://127.0.0.1:9001/as/display',
        "desc": "Display bit depth and pixel width",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Services",
        "alias": "ASServices",
        "cmd": 'curl -s http://127.0.0.1:9001/as/services',
        "desc": "Not supported on Glass???",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS OTT",
        "alias": "ASOTT",
        "cmd": 'curl -s http://127.0.0.1:9001/as/ott',
        "desc": "Sign in status",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Pin",
        "alias": "ASPin",
        "cmd": 'curl -s http://127.0.0.1:9001/as/pin',
        "desc": "Status of PIN retries",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS IPConfig",
        "alias": "ASIPConfig",
        "cmd": 'curl -s http://127.0.0.1:9001/as/network/ipconfig/settings',
        "desc": "IPConfig status",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Bootstate",
        "alias": "ASBootstate",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/bootstate',
        "desc": "Bootstate - TODO: More detail, NORMAL is the only output I've seen",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Time",
        "alias": "ASTime",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/time',
        "desc": "Time and UTC offset (BST=3600)",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Bluetooth paired devices",
        "alias": "ASBluetoothpaireddevices",
        "cmd": 'curl -s http://127.0.0.1:9001/as/bluetooth/paireddevices',
        "desc": "Lists Bluetooth devices and their status",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Current build config",
        "alias": "ASCurrentbuildconfig",
        "cmd": 'curl -s http://127.0.0.1:9001/as/configmanager/currentbuildconfig',
        "desc": "Configuration of the current build",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Current dynamic config",
        "alias": "ASCurrentdynamicconfig",
        "cmd": 'curl -s http://127.0.0.1:9001/as/configmanager/currentdynamicconfig',
        "desc": "Current dynamic config info (verbose)",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Capabilities",
        "alias": "ASCapabilities",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/capabilities',
        "desc": "Capabilities; hdr, uhd...",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Maintenance status",
        "alias": "ASMaintenancestatus",
        "cmd": 'curl -s http://127.0.0.1:9001/as/test/maintenancestatus',
        "desc": "*Might* be the countdown to the next maintenance window.",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Player preferences",
        "alias": "ASPlayerpreferences",
        "cmd": 'curl -s http://127.0.0.1:9001/as/test/playerpreferences',
        "desc": "jspp player prefs.",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS preferences",
        "alias": "ASPreferences",
        "cmd": 'curl -s http://127.0.0.1:9001/as/test/preferences',
        "desc": "Preferences inc accountId and DeviceID",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Get stubbed",
        "alias": "ASGetstubbed",
        "cmd": 'curl -s http://127.0.0.1:9001/as/test/getstubbed',
        "desc": "Looks like AS calls which are stubbed. You can try them (change the URL keeping /as/).",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Sleep",
        "alias": "ASSleep",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/action/sleep?type=active&reason=SLEEP_TIMER',
        "desc": "FIXME - looks like this doesn't work",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS Voice farfield",
        "alias": "ASVoiceFarfield",
        "cmd": 'curl -s http://127.0.0.1:9001/as/system/setting/voice.farfield',
        "desc": "Returns the farfield voice setting.",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "AS ***TEST*** write to log",
        "alias": "ASLogTest",
        "cmd": 'curl -X POST -s -d \'{"id": "1", "message": "Workbench..."}\' http://127.0.0.1:9001/as/test/action/log',
        "desc": "FIXME - looks like this doesn't work",
        "target": "ssh",
        "group": "AS",
        "format": "json",
    },
    {
        "title": "Service controller",
        "alias": "ThunderService",
        "cmd": 'curl -s GET http://127.0.0.1:9998/Service/Controller',
        "desc": "Comprehensive info on services and their state. Looks like a wrapper for RDK controller status.",
        "target": "ssh",
        "notes": "TODO: see https://wiki.rdkcentral.com/pages/viewpage.action?pageId=90117335",
        "group": "Thunder",
        "format": "json",
    },
    {
        "title": "AppService help",
        "alias": "AppServicehelp",
        "cmd": 'appsservicectl --help',
        "desc": "Print help for appservicectl module (appsserviced manager)",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService log level DEBUG",
        "alias": "AppServiceloglevelDEBUG",
        "cmd": 'appsservicectl set-log-level DEBUG',
        "desc": "Sets DEBUG level logging",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService log level INFO (highest?)",
        "alias": "AppServiceloglevelINFO(highest?)",
        "cmd": 'appsservicectl set-log-level INFO',
        "desc": "Sets INFO level logging",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService log level MILESTONE",
        "alias": "AppServiceloglevelMILESTONE",
        "cmd": 'appsservicectl set-log-level MILESTONE',
        "desc": "Sets MILESTONE level logging",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService log level WARNING",
        "alias": "AppServiceloglevelWARNING",
        "cmd": 'appsservicectl set-log-level WARNING',
        "desc": "Sets WARNING level logging",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService log level ERROR",
        "alias": "AppServiceloglevelERROR",
        "cmd": 'appsservicectl set-log-level ERROR',
        "desc": "Sets ERROR level logging",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService log level FATAL",
        "alias": "AppServiceloglevelFATAL",
        "cmd": 'appsservicectl set-log-level FATAL',
        "desc": "Sets FATAL level logging",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService compositor bk color BLACK (default)",
        "alias": "AppServicecompositorbkcolorBLACK(default)",
        "cmd": 'appsservicectl set-test-preference compositorbkgndcolor "#000000"',
        "desc": "Sets the compositor background color to the default BLACK",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService compositor bk color MAGENTA",
        "alias": "AppServicecompositorbkcolorMAGENTA",
        "cmd": 'appsservicectl set-test-preference compositorbkgndcolor "#800080"',
        "desc": "Sets the compositor background color to magenta",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService compositor bk color RED",
        "alias": "AppServicecompositorbkcolorRED",
        "cmd": 'appsservicectl set-test-preference compositorbkgndcolor "#800000"',
        "desc": "Sets the compositor background color to red",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService video overlay ON",
        "alias": "AppServicevideooverlayON",
        "cmd": 'appsservicectl set-test-preference compositordebugoverlay true',
        "desc": "Adds the compositor video overlay describing each window.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService video overlay OFF",
        "alias": "AppServicevideooverlayOFF",
        "cmd": 'appsservicectl set-test-preference compositordebugoverlay false',
        "desc": "Removes the compositor video overlay descriptions.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService compositor tiles ON",
        "alias": "AppServicecompositortilesON",
        "cmd": 'appsservicectl set-test-preference compositordebugmode true',
        "desc": "Turns on the video compositor tiles mode.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService compositor tiles OFF",
        "alias": "AppServicecompositortilesOFF",
        "cmd": 'appsservicectl set-test-preference compositordebugmode false',
        "desc": "Turns off the video compositor tiles mode.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService compositor layers ON",
        "alias": "AppServicecompositorlayersON",
        "cmd": 'appsservicectl set-test-preference compositordebuglayers true',
        "desc": "Turns on the video compositor layers mode.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService compositor layers OFF",
        "alias": "AppServicecompositorlayersOFF",
        "cmd": 'appsservicectl set-test-preference compositordebuglayers false',
        "desc": "Turns off the video compositor layers mode.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump (All)",
        "alias": "AppServiceDumpAll",
        "cmd": 'appsservicectl dumpsys',
        "desc": "Dump of all AppService service/components. Comprehensive, but long.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump Dial Service",
        "alias": "AppServiceDumpDialService",
        "cmd": 'appsservicectl dumpsys DialService',
        "desc": "Dump of DialService",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump Forwarded Launch Manager",
        "alias": "AppServiceDumpForwardedLaunchManager",
        "cmd": 'appsservicectl dumpsys ForwardedLaunchManager',
        "desc": "Dump of ForwardedLaunchManager",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump Input Handler",
        "alias": "AppServiceDumpInputHandler",
        "cmd": 'appsservicectl dumpsys InputHandler',
        "desc": "Dump of InputHandler including keymappers.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump Package Manager",
        "alias": "AppServiceDumpPackageManager",
        "cmd": 'appsservicectl dumpsys PackageManager',
        "desc": "Dump of PackageManager including; installer activity, apps, versions and UserIDs.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump Platform",
        "alias": "AppServiceDumpPlatform",
        "cmd": 'appsservicectl dumpsys Platform',
        "desc": "Dump of Platform SystemInfo including s/w version, build time and country code.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump Power State Manager",
        "alias": "AppServiceDumpPowerStateManager",
        "cmd": 'appsservicectl dumpsys PowerStateManager',
        "desc": "Dump of PowerStateManager, current and previous state.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump Runtime Manager",
        "alias": "AppServiceDumpRuntimeManager",
        "cmd": 'appsservicectl dumpsys RuntimeManager',
        "desc": "Dump of RuntimeManager; GUIAppManager and FireboltLifecycle... \nTODO: more detail needed.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump SoftCat",
        "alias": "AppServiceDumpSoftCat",
        "cmd": 'appsservicectl dumpsys SoftCat',
        "desc": "Dump of SoftCat including; location, refresh time, apps, their state (UpToDate)",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump Startup App Launcher",
        "alias": "AppServiceDumpStartupAppLauncher",
        "cmd": 'appsservicectl dumpsys StartupAppLauncher',
        "desc": "Dump of StartupAppLauncher, including apps launched inactive and last used apps.",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump System Apps Manager",
        "alias": "AppServiceDumpSystemAppsManager",
        "cmd": 'appsservicectl dumpsys SystemAppsManager',
        "desc": "Dump of SystemAppsManager",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump Thunder Service Manager",
        "alias": "AppServiceDumpThunderServiceManager",
        "cmd": 'appsservicectl dumpsys ThunderServiceManager',
        "desc": "Dump of ThunderServiceManager",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "AppService dump window manager",
        "alias": "AppServiceDumpWindowManager",
        "cmd": 'appsservicectl dumpsys WindowManager',
        "desc": "Dump of WindowManager state. Window; location, size, z-order. OpenGl surfaces. VNC status...",
        "target": "ssh",
        "group": "AppService",
        "format": "raw",
    },
    {
        "title": "Control Manager Help",
        "alias": "ControlManagerHelp",
        "cmd": 'ctrlmTestApp --help',
        "desc": "Control Manager full syntax",
        "target": "ssh",
        "group": "ControlManager",
        "format": "raw",
    },
    {
        "title": "Control Manager BT settings: RCU (DEPRECATED)",
        "alias": "BTSettings",
        "cmd": 'ctrlmTestApp -g -n ble',
        "desc": "BlueTooth settings including RCU (remote control) sw version./nDEPRECATED/nsee Remote proxy params: RCU.",
        "target": "ssh",
        "group": "ControlManager",
        "format": "raw",
    },
    {
        "title": "Remote proxy params: RCU",
        "alias": "RCUParams",
        "cmd": 'cat /tmp/rc-proxy-params.json',
        "desc": "RCU (remote control) sw version",
        "target": "ssh",
        "group": "Remote",
        "format": "json",
    },
    {
        "title": "Connection status",
        "alias": "getconnectionstatus",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getConnectionStatus","params":{}}',
        "desc": "DeviceBridge requesting the connection status.",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "Reboot device (Cherry)",
        "alias": "RebootCherry",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.rebootDevice","params":{}}',
        "desc": "DeviceBridge requesting the Cherry reboot.",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "hdmiMode",
        "alias": "hdmiMode",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"hdmiMode"}}',
        "desc": "DeviceBridge requesting how Cherry is set to use HDMI (off/normal/allm). Note this is ONLY updated when a new Cherry app is run.",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "Device details",
        "alias": "DeviceDetails",
        "cmd": 'cat /tmp/.deviceDetails.cache',
        "desc": "The contents of /tmp/.deviceDetails.cache including bluetooth_mac, imageVersion and mac addresses.",
        "target": "ssh",
        "group": "Comcast",
        "format": "raw",
    },
    {
        "title": "Serial number",
        "alias": "SerialNumber",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.System.getSerialNumber"}',
        "desc": "Get the device serial number.",
        "target": "rdk",
        "group": "Rdk",
        "format": "json",
    },
    {
        "title": "Get Bluetooth connected devices",
        "alias": "BluetoothConnectedDevices",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.Bluetooth.getConnectedDevices"}',
        "desc": "Gets details of bluetooth connected devices; deviceID, name, deviceType, activeState...",
        "target": "rdk",
        "group": "Rdk",
        "format": "json",
    },
    {
        "title": "Get Bluetooth device info",
        "alias": "BluetoothDeviceInfo",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.Bluetooth.getDeviceInfo", "params": {"deviceID": "xxxxx"}}',
        "desc": "Gets device information for a specific bluetooth connected device. You need to replace the xxxxx with the deviceID (see BluetoothConnectedDevices).",
        "target": "rdk",
        "group": "Rdk",
        "format": "json",
    },
    {
        "title": "DeviceProvisioning SOC Id",
        "alias": "DeviceProvisioningSOCId",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "com.comcast.DeviceProvisioning.1.getSOCId"}',
        "desc": "This is an unusual call - check the method url - getSOCId",
        "target": "rdk",
        "group": "Comcast",
        "format": "json",
    },
    {
        "title": "pairedDeviceMAC",
        "alias": "pairedDeviceMAC",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedDeviceMAC"}}',
        "desc": "DeviceBridge pairedDeviceMAC is the Glass MAC",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "deviceMAC",
        "alias": "deviceMAC",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"deviceMAC"}}',
        "desc": "DeviceBridge deviceMAC is the Live (Cherry) MAC",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "Get networkedStandbyMode",
        "alias": "networkedStandbyMode",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"networkedStandbyMode"}}',
        "desc": "DeviceBridge networkedStandbyMode",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "pairedHostMAC",
        "alias": "pairedHostMAC",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostMAC"}}',
        "desc": "FIXME - returns false",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "pairedHostSerialNumber",
        "alias": "pairedHostSerialNumber",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostSerialNumber"}}',
        "desc": "FIXME - returns false",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "pairedHostFirmwareVersion",
        "alias": "pairedHostFirmwareVersion",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedHostFirmwareVersion"}}',
        "desc": "FIXME - returns false,",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "firmwareVersion",
        "alias": "firmwareVersion",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"firmwareVersion"}}',
        "desc": "DeviceBridge firmwareVersion is the Live (Cherry) version",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "pairedFirmwareVersion",
        "alias": "pairedFirmwareVersion",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"pairedFirmwareVersion"}}',
        "desc": "DeviceBridge pairedFirmwareVersion is the Glass version",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "hdmiPhysicalAddress",
        "alias": "hdmiPhysicalAddress",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceBridge.1.getProperty","params":{"property":"hdmiPhysicalAddress"}}',
        "desc": "DeviceBridge reporting the HDMI id of the Cherry",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "getAppMuteState",
        "alias": "getAppMuteState",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.DeviceBridge.1.getAppMuteState", "params":{"appId":"uk.sky.cherry"}}',
        "desc": "DeviceBridge - gets the current app mute state for microphone and camera",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    }, {
        "title": "getMuteControl",
        "alias": "getMuteControl",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.DeviceBridge.1.getMuteControl", "params":{}}',
        "desc": "DeviceBridge - Gets the current device mute state for microphone and camera",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "getFirmwareUpdateState",
        "alias": "getFirmwareUpdateState",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.DeviceBridge.1.getFirmwareUpdateState", "params":{}}',
        "desc": "DeviceBridge - gets the firmware update state of the Live/Cherry.",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "getLowLatencyState",
        "alias": "getLowLatencyState",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.getLowLatencyState","params":{}}',
        "desc": "The low latency state of the Glass panel. NOT the ALLM state of the Cherry.",
        "target": "rdk",
        "group": "Rdk TV",
        "format": "json",
    },
    {
        "title": "* setLowLatencyState = 1",
        "alias": "*setLowLatencyState=1",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.setLowLatencyState","params":{"LowLatencyState":"1"}}',
        "desc": "Sets the TV control low latency state to 1 = ON",
        "target": "rdk",
        "group": "Rdk TV",
        "format": "json",
    },
    {
        "title": "* setLowLatencyState = 0",
        "alias": "*setLowLatencyState=0",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.tv.ControlSettings.2.setLowLatencyState","params":{"LowLatencyState":"0"}}',
        "desc": "Sets the TV control low latency state to 0 = OFF",
        "target": "rdk",
        "group": "Rdk TV",
        "format": "json",
    },
    {
        "title": "STANDBY",
        "alias": "STANDBY",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "STANDBY","standbyReason": "APIShell"}}',
        "desc": "Puts the Glass into STANDBY",
        "target": "rdk",
        "group": "Llama",
        "format": "json",
    },
    {
        "title": "DEEP_SLEEP",
        "alias": "DEEP_SLEEP",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "DEEP_SLEEP","standbyReason": "APIShell"}}',
        "desc": "Puts the Glass into DEEP_SLEEP",
        "target": "rdk",
        "group": "Llama",
        "format": "json",
    },
    {
        "title": "LIGHT_SLEEP",
        "alias": "LIGHT_SLEEP",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "LIGHT_SLEEP","standbyReason": "APIShell"}}',
        "desc": "Puts the Glass into LIGHT_SLEEP",
        "target": "rdk",
        "group": "Llama",
        "format": "json",
    },
    {
        "title": "ON",
        "alias": "ON",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.System.setPowerState", "params": {"powerState": "ON","standbyReason": "APIShell"}}',
        "desc": "Turns the Glass ON",
        "target": "rdk",
        "group": "Llama",
        "format": "json",
    },
    {
        "title": "Wipe device for pairing",
        "alias": "Wipedeviceforpairing",
        "cmd": '{"jsonrpc": "2.0", "id":1, "method": "org.rdk.DeviceBridge.1.wipeDeviceForNewPairing", "params": {}}',
        "desc": "Wipe Cherry for (re)pairing",
        "target": "rdk",
        "group": "Bridge",
        "format": "json",
    },
    {
        "title": "getAllBacklightDimmingModes",
        "alias": "getAllBacklightDimmingModes",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getAllBacklightDimmingModes"}',
        "desc": "List the dimming modes; local, fixed",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
        "format": "json",
    },
    {
        "title": "getPictureMode",
        "alias": "getPictureMode",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.2.getPictureMode"}',
        "desc": "The picture mode; entertainment, movie, sports...",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
        "format": "json",
    },
    {
        "title": "getSupportedPictureModes",
        "alias": "getSupportedPictureModes",
        "cmd": '{"jsonrpc":"2.0", "id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getSupportedPictureModes"}',
        "desc": "List the supported picture modes; entertainment, dynamic, expert, movie...",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
        "format": "json",
    },
    {
        "title": "getVideoFormat",
        "alias": "getVideoFormat",
        "cmd": '{"jsonrpc":"2.0","id":1234567890, "method":"org.rdk.tv.ControlSettings.2.getVideoFormat"}',
        "desc": "Supported and current video format; none, sdr, hlg...",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
        "format": "json",
    },
    {
        "title": "getVideoFrameRate",
        "alias": "getVideoFrameRate",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.1.getVideoFrameRate", "params":{}}',
        "desc": "Supported and current frame rates; 24, 25, 30...",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
        "format": "json",
    },
    {
        "title": "getVideoResolution",
        "alias": "getVideoResolution",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.1.getVideoResolution", "params":{}}',
        "desc": "Supported and current video resolutions; 720*240p...",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
        "format": "json",
    },

    {
        "title": "getPictureMode",
        "alias": "getPictureMode",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.2.getPictureMode", "params":{}}',
        "desc": "The picture mode; entertainment, movie, sports...",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
        "format": "json",
    },
    {
        "title": "getSaturation",
        "alias": "getSaturation",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.2.getSaturation", "params":{}}',
        "desc": "The saturation level of the picture mode; 0-100",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
        "format": "json",
    },
    {
        "title": "getSharpness",
        "alias": "getSharpness",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"org.rdk.tv.ControlSettings.2.getSharpness", "params":{}}',
        "desc": "The sharpness level of the picture mode; 0-100",
        "target": "rdk",
        "group": "Rdk tv.ControlSettings",
        "format": "json",
    },

    {
        "title": "getColorSpace",
        "alias": "getColorSpace",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"DisplayInfo.1.colorspace", "params":{}}',
        "desc": "The color space of the current video; FormatRgb444...",
        "target": "rdk",
        "group": "Rdk DisplayInfo",
        "format": "json",
    },
    {
        "title": "getColourDepth",
        "alias": "getColourDepth",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"DisplayInfo.1.colourdepth", "params":{}}',
        "desc": "The colour depth of the current video; 8, 10, 12...",
        "target": "rdk",
        "group": "Rdk DisplayInfo",
        "format": "json",
    },
    {
        "title": "getColorimetry",
        "alias": "getColorimetry",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"DisplayInfo.1.colorimetry", "params":{}}',
        "desc": "The colorimetry of the current video; ColorimetryBt2020Yccbcbrc...",
        "target": "rdk",
        "group": "Rdk DisplayInfo",
        "format": "json",
    },
    {
        "title": "getEotf",
        "alias": "getEotf",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"DisplayInfo.1.eotf", "params":{}}',
        "desc": "???",
        "target": "rdk",
        "group": "Rdk DisplayInfo",
        "format": "json",
    },

    {
        "title": "getFramerate",
        "alias": "getFramerate",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"DisplayInfo.1.framerate", "params":{}}',
        "desc": "The framerate of the current video; Framerate5994...",
        "target": "rdk",
        "group": "Rdk DisplayInfo",
        "format": "json",
    },
    {
        "title": "getHdrSetting",
        "alias": "getHdrSetting",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"DisplayInfo.1.hdrsetting", "params":{}}',
        "desc": "The HDR setting of the current video; Hdr10, HdrHlg...",
        "target": "rdk",
        "group": "Rdk DisplayInfo",
        "format": "json",
    },
    {
        "title": "getStbCapabilities",
        "alias": "getStbCapabilities",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"DisplayInfo.1.stbcapabilities", "params":{}}',
        "desc": "The STB capabilities; DolbyVision, Hdr10...",
        "target": "rdk",
        "group": "Rdk DisplayInfo",
        "format": "json",
    },
    {
        "title": "getVerticalFreq",
        "alias": "getVerticalFreq",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"DisplayInfo.1.verticalfreq", "params":{}}',
        "desc": "The vertical frequency of the current video; 50, 60, 120...\nNote: May not be working - only returns 0?",
        "target": "rdk",
        "group": "Rdk DisplayInfo",
        "format": "json",
    },
    {
        "title": "getPortName",
        "alias": "getPortName",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"DisplayInfo.1.portname", "params":{}}',
        "desc": "The port name of the current video; Internal0, HDMI0, HDMI1, HDMI2...",
        "target": "rdk",
        "group": "Rdk DisplayInfo",
        "format": "json",
    },
    {
        "title": "getQuantizationRange",
        "alias": "getQuantizationRange",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"DisplayInfo.1.quantizationrange", "params":{}}',
        "desc": "The quantization range of the current video; QuantizationrangeFull...",
        "target": "rdk",
        "group": "Rdk DisplayInfo",
        "format": "json",
    },
    {
        "title": "getTvCapabilities",
        "alias": "getTvCapabilities",
        "cmd": '{"jsonrpc":"2.0", "id":3, "method":"DisplayInfo.1.tvcapabilities", "params":{}}',
        "desc": "The TV capabilities; DolbyVision, Hdr10, HdrHlg...",
        "target": "rdk",
        "group": "Rdk DisplayInfo",
        "format": "json",
    },

    {
        "title": "* AVInput.startInput -> 1",
        "alias": "*AVInput.startInput->1",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 0, "typeOfInput": "HDMI"}}',
        "desc": "Activates the specified HDMI/Composite Input port as the primary video source.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "* AVInput.startInput -> 2",
        "alias": "*AVInput.startInput->2",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 1, "typeOfInput": "HDMI"}}',
        "desc": "Activates the specified HDMI/Composite Input port as the primary video source.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "* AVInput.startInput -> 3",
        "alias": "*AVInput.startInput->3",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 2, "typeOfInput": "HDMI"}}',
        "desc": "Activates the specified HDMI/Composite Input port as the primary video source.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "* AVInput.startInput -> 1 (topmost)",
        "alias": "*AVInput.startInput->1-top",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 0, "typeOfInput": "HDMI", "planeType": 0, "topMost":true}}',
        "desc": "Activates the specified HDMI/Composite Input port as the primary video source. Requesting the window is topmost in the z-order.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "* AVInput.startInput -> 2 (topmost)",
        "alias": "*AVInput.startInput->2-top",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 1, "typeOfInput": "HDMI", "topMost":true}}',
        "desc": "Activates the specified HDMI/Composite Input port as the primary video source. Requesting the window is topmost in the z-order.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "* AVInput.startInput -> 3 (topmost)",
        "alias": "*AVInput.startInput->3-top",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.startInput","params":{"portId": 2, "typeOfInput": "HDMI", "topMost":true}}',
        "desc": "Activates the specified HDMI/Composite Input port as the primary video source. Requesting the window is topmost in the z-order.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "* AVInput.stopInput",
        "alias": "*AVInput.stopInput",
        "cmd": '{"jsonrpc":"2.0","id":42,"method":"org.rdk.AVInput.stopInput","params":{"typeOfInput": "HDMI"}}',
        "desc": "Deactivates the HDMI/Composite Input port currently selected as the primary video source.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "AVInput.readEDID",
        "alias": "AVInput.readEDID",
        "cmd": '{"jsonrpc":"2.0","id":42,"method":"org.rdk.AVInput.readEDID","params":{"portId": "0"}}',
        "desc": "Reads the EDID of port 0",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "AVInput.getInputDevices",
        "alias": "AVInput.getInputDevices",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.AVInput.getInputDevices","params":{"typeOfInput": "HDMI"}}',
        "desc": "Status of HDMI input devices.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "FrontPanel.getBrightness",
        "alias": "FrontPanel.getBrightness",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.FrontPanel.1.getBrightness", "params":{"index":"power_led"}}',
        "desc": "Get the brightness of the front panel LED.",
        "target": "rdk",
        "group": "Rdk FrontPanel",
        "format": "json",
    },
    {
        "title": "FrontPanel.getFrontPanelLights",
        "alias": "FrontPanel.getFrontPanelLights",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.FrontPanel.getFrontPanelLights"}',
        "desc": "Get the status of the front panel LED lights.",
        "target": "rdk",
        "group": "Rdk FrontPanel",
        "format": "json",
    },
    {
        "title": "FrontPanel.powerLedOff",
        "alias": "FrontPanel.powerLedOff",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.FrontPanel.powerLedOff", "params":{"index": "power_led"}}',
        "desc": "Turns off the power LED.",
        "target": "rdk",
        "group": "Rdk FrontPanel",
        "format": "json",
    },
    {
        "title": "FrontPanel.powerLedOn",
        "alias": "FrontPanel.powerLedOn",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.FrontPanel.powerLedOn", "params":{"index": "power_led"}}',
        "desc": "Turns on the power LED.",
        "target": "rdk",
        "group": "Rdk FrontPanel",
        "format": "json",
    },
    {
        "title": "FrontPanel.setBrightness",
        "alias": "FrontPanel.setBrightness",
        "cmd": '{"jsonrpc":"2.0","id":1,"method":"org.rdk.FrontPanel.setBrightness", "params":{"brightness":50, "index": "power_led"}}',
        "desc": "Set the brightness of the front panel LED.",
        "target": "rdk",
        "group": "Rdk FrontPanel",
        "format": "json",
    },
    {
        "title": "HdmiCecSink.getActiveSource",
        "alias": "HdmiCecSink.getActiveSource",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiCecSink.getActiveSource"}',
        "desc": "Gets details for the current active source. physicalAddress, deviceType, osdName...",
        "target": "rdk",
        "group": "Rdk HdmiCec",
        "format": "json",
    },
    {
        "title": "HdmiCecSink.getDeviceList",
        "alias": "HdmiCecSink.getDeviceList",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiCecSink.getDeviceList"}',
        "desc": "List CEC devices along with their addresses, type and friendly name (including Cherry/Live)",
        "target": "rdk",
        "group": "Rdk HdmiCec",
        "format": "json",
    },
    {
        "title": "systeminfo",
        "alias": "SystemInfo",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "DeviceInfo.1.systeminfo"}',
        "desc": "System info, including: name, RAM, uptime, CPU load and RDK version",
        "target": "rdk",
        "group": "Rdk",
        "format": "json",
    },
    {
        "title": "Controller.1.status",
        "alias": "Controller.1.status",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.status"}',
        "desc": "All RDK controllers (modules/plugins), their status, libraries, environment variables... verbose.\nSee: https://rdkcentral.github.io/rdkservices/#/README",
        "target": "rdk",
        "group": "Rdk",
        "format": "json",
    },
    {
        "title": "DeviceAppManager",
        "alias": "DeviceAppManager",
        "cmd": '{"jsonrpc":"2.0","id":531,"method":"org.rdk.DeviceAppManager.1.getInstalledAppList", "params":{ "packageName" : ""}}',
        "desc": "RDK installed apps with their versions.",
        "target": "rdk",
        "group": "Rdk",
        "format": "json",
    },
    {
        "title": "* Module activate: DisplaySettings",
        "alias": "*Moduleactivate:DisplaySettings",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.DisplaySettings"}}',
        "desc": "Activate the RDK DisplaySettings module/plugin.",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
        "format": "json",
    },
    {
        "title": "getConnectedVideoDisplays",
        "alias": "getConnectedVideoDisplays",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.1.getConnectedVideoDisplays"}',
        "desc": "Returns connected video displays.",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
        "format": "json",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 0 (None)",
        "alias": "DisplaySettings.getActiveInputHDMI0(None)",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI0"}}',
        "desc": "Returns true if the STB HDMI output is currently connected to the active input of the sink device.",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
        "format": "json",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 1",
        "alias": "DisplaySettings.getActiveInputHDMI1",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI1"}}',
        "desc": "Returns true if the STB HDMI output is currently connected to the active input of the sink device.",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
        "format": "json",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 2",
        "alias": "DisplaySettings.getActiveInputHDMI2",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI2"}}',
        "desc": "Returns true if the STB HDMI output is currently connected to the active input of the sink device.",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
        "format": "json",
    },
    {
        "title": "DisplaySettings.getActiveInput HDMI 3",
        "alias": "DisplaySettings.getActiveInputHDMI3",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.DisplaySettings.getActiveInput","params": {"videoDisplay": "HDMI3"}}',
        "desc": "Returns true if the STB HDMI output is currently connected to the active input of the sink device.",
        "target": "rdk",
        "group": "Rdk DisplaySettings",
        "format": "json",
    },
    {
        "title": "Network.isConnectedToInternet",
        "alias": "isConnectedToInternet",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.Network.1.isConnectedToInternet"}',
        "desc": "Check if device has internet connection.",
        "target": "rdk",
        "group": "Rdk Network",
        "format": "json",
    },
    {
        "title": "Network.getIPSettings",
        "alias": "getIPSettings",
        "cmd": '{"jsonrpc": "2.0","id": 42, "method": "org.rdk.Network.getIPSettings", "params": {"interface": "WIFI","ipversion": "IPv4"}}',
        "desc": "Gets the IP settings for the specified interface and IP version.",
        "target": "rdk",
        "group": "Rdk Network",
        "format": "json",
    },
    {
        "title": "* Module activate: AVInput",
        "alias": "*Moduleactivate:AVInput",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.AVInput"}}',
        "desc": "Activate the RDK AVInput module/plugin.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "AVInput.getSupportedGameFeatures",
        "alias": "AVInput.getSupportedGameFeatures",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getSupportedGameFeatures"}',
        "desc": "Returns the list of supported game features. Inc. ALLM",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "AVInput.getGameFeatureStatus ALLM, HDMI 1",
        "alias": "AVInput.getGameFeatureStatusALLM,HDMI1",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 0,"gameFeature": "ALLM"}}',
        "desc": "Returns the Game Feature Status. For example: ALLM.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "AVInput.getGameFeatureStatus ALLM, HDMI 2",
        "alias": "AVInput.getGameFeatureStatusALLM,HDMI2",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 1,"gameFeature": "ALLM"}}',
        "desc": "Returns the Game Feature Status. For example: ALLM.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "AVInput.getGameFeatureStatus ALLM, HDMI 3",
        "alias": "AVInput.getGameFeatureStatusALLM,HDMI3",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.AVInput.getGameFeatureStatus", "params": {"portId": 2,"gameFeature": "ALLM"}}',
        "desc": "Returns the Game Feature Status. For example: ALLM.",
        "target": "rdk",
        "group": "Rdk AVInput",
        "format": "json",
    },
    {
        "title": "* Module activate: HdmiInput",
        "alias": "*Moduleactivate:HdmiInput",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.HdmiInput"}}',
        "desc": "Activate the RDK HdmiInput module/plugin. This module is deprecated.",
        "target": "rdk",
        "group": "Rdk HdmiInput",
        "format": "json",
    },
    {
        "title": "HdmiInput.getSupportedGameFeatures",
        "alias": "HdmiInput.getSupportedGameFeatures",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getSupportedGameFeatures"}',
        "desc": "Returns the list of supported game features.",
        "target": "rdk",
        "group": "Rdk HdmiInput",
        "format": "json",
    },
    {
        "title": "HdmiInput.getHdmiGameFeatureStatus ALLM, HDMI 1",
        "alias": "HdmiInput.getHdmiGameFeatureStatusALLM,HDMI1",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 0,"gameFeature": "ALLM"}}',
        "desc": "Returns a boolean for the Game Feature Status of ALLM on the requested port.",
        "target": "rdk",
        "group": "Rdk HdmiInput",
        "format": "json",
    },
    {
        "title": "HdmiInput.getHdmiGameFeatureStatus ALLM, HDMI 2",
        "alias": "HdmiInput.getHdmiGameFeatureStatusALLM,HDMI2",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 1,"gameFeature": "ALLM"}}',
        "desc": "Returns a boolean for the Game Feature Status of ALLM on the requested port.",
        "target": "rdk",
        "group": "Rdk HdmiInput",
        "format": "json",
    },
    {
        "title": "HdmiInput.getHdmiGameFeatureStatus ALLM, HDMI 3",
        "alias": "HdmiInput.getHdmiGameFeatureStatusALLM,HDMI3",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "org.rdk.HdmiInput.getHdmiGameFeatureStatus", "params": {"portId": 2,"gameFeature": "ALLM"}}',
        "desc": "Returns a boolean for the Game Feature Status of ALLM on the requested port.",
        "target": "rdk",
        "group": "Rdk HdmiInput",
        "format": "json",
    },
    {
        "title": "* HdmiInput.startHdmiInput HDMI 1",
        "alias": "*HdmiInput.startHdmiInputHDMI1",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiInput.startHdmiInput","params": {"portId": "0"}}',
        "desc": "Activates the specified HDMI Input port as the primary video source.\nThis API is deprecated and may be removed in the future.\nSee AVInput.startInput",
        "target": "rdk",
        "group": "Rdk HdmiInput",
        "format": "json",
    },
    {
        "title": "* HdmiInput.startHdmiInput HDMI 2",
        "alias": "*HdmiInput.startHdmiInputHDMI2",
        "cmd": '{"jsonrpc": "2.0","id": 42,"method": "org.rdk.HdmiInput.startHdmiInput","params": {"portId": "1"}}',
        "desc": "Activates the specified HDMI Input port as the primary video source.\nThis API is deprecated and may be removed in the future.\nSee AVInput.startInput",
        "target": "rdk",
        "group": "Rdk HdmiInput",
        "format": "json",
    },
    {
        "title": "* Module activate: FrameRate",
        "alias": "*Moduleactivate:FrameRate",
        "cmd": '{"jsonrpc":"2.0","id":"3","method": "Controller.1.activate", "params": {"callsign":"org.rdk.FrameRate"}}',
        "desc": "Activate the RDK FrameRate module/plugin.",
        "target": "rdk",
        "group": "Rdk FrameRate",
        "format": "json",
    },

    {
        "title": "getDisplayFrameRate",
        "alias": "getDisplayFrameRate",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.FrameRate.1.getDisplayFrameRate", "params":{}}',
        "desc": "Get the current display frame rate.",
        "target": "rdk",
        "group": "Rdk FrameRate",
        "format": "json",
    },
    {
        "title": "getFrmMode",
        "alias": "getFrmMode",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.FrameRate.1.getFrmMode", "params":{}}',
        "desc": "Get the current frame rate mode; auto, fixed, passthrough.",
        "target": "rdk",
        "group": "Rdk FrameRate",
        "format": "json",
    },

    {
        "title": "AVCast connection status",
        "alias": "AVCastconnectionstatus",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.AVCast.1.getConnectionStatus", "params":{}}',
        "desc": "AVCast connection details including, ip, audioport and videoport.",
        "target": "rdk",
        "group": "Rdk AVCast",
        "format": "json",
    },
    {
        "title": "AVCast device status",
        "alias": "AVCastdevicestatus",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.AVCast.1.getDeviceStatus", "params":{}}',
        "desc": "AVCast device status including, region, encoder iFrameInterval, bitrate, fps and microphone connection status.",
        "target": "rdk",
        "group": "Rdk AVCast",
        "format": "json",
    },
    {
        "title": "AVCast audio capabilities",
        "alias": "AVCastaudiocapabilities",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.AVCast.1.getAudioCapabilities", "params":{}}',
        "desc": "AVCast audio capabilities including low latency and onExternalMicEvent",
        "target": "rdk",
        "group": "Rdk AVCast",
        "format": "json",
    },
    {
        "title": "AVCast video capabilities",
        "alias": "AVCastvideocapabilities",
        "cmd": '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.AVCast.1.getVideoCapabilities", "params":{}}',
        "desc": "AVCast video capabilities including setEncoderParameters.",
        "target": "rdk",
        "group": "Rdk AVCast",
        "format": "json",
    },
    {
        "title": "AAMP player config",
        "alias": "AAMPconfig",
        "cmd": 'cat /opt/aamp.cfg',
        "desc": "List the contents of the aamp.cfg file.",
        "target": "ssh",
        "group": "AAMP",
        "format": "raw",
    },
    {
        "title": "* AAMP player info, debug, trace",
        "alias": "AAMPconfig_info_debug_trace",
        "cmd": 'echo -e "info\ndebug\ntrace" > /opt/aamp.cfg',
        "desc": "Set aamp.cfg file for info, debug and trace.\n**Restart Glass to apply**",
        "target": "ssh",
        "group": "AAMP",
        "format": "raw",
    },
    {
        "title": "* AAMP player info ONLY",
        "alias": "AAMPconfig_info",
        "cmd": 'echo -e "info" > /opt/aamp.cfg',
        "desc": "Set aamp.cfg file for info only.\n**Restart Glass to apply**",
        "target": "ssh",
        "group": "AAMP",
        "format": "raw",
    },
    {
        "title": "Glass version.txt",
        "alias": "GlassVersion",
        "cmd": 'cat /opt/logs/version.txt',
        "desc": "Show the log version.txt file",
        "target": "ssh",
        "group": "Llama",
        "format": "raw",
    },
    {
        "title": "Glass firmware download fwdnldstatus.txt",
        "alias": "fwdnldstatus",
        "cmd": 'cat /opt/fwdnldstatus.txt',
        "desc": "Show the log fwdnldstatus.txt file. Includes the firmware download status, url, time etc.",
        "target": "ssh",
        "group": "Llama",
        "format": "raw",
    },
    {
        "title": "Vdec status",
        "alias": "VdecStatus",
        "cmd": 'cat /sys/class/vdec/vdec_status',
        "desc": "Video codec status",
        "target": "ssh",
        "group": "Video codec",
        "format": "raw",
    },
    {
        "title": "Vdec core",
        "alias": "VdecCore",
        "cmd": 'cat /sys/class/vdec/core',
        "desc": "Video codec core",
        "target": "ssh",
        "group": "Video codec",
        "format": "raw",
    },
    {
        "title": "Codec mm dump",
        "alias": "CodecMMDump",
        "cmd": 'cat /sys/class/codec_mm/codec_mm_dump',
        "desc": "Codec mem dump",
        "target": "ssh",
        "group": "Video codec",
        "format": "raw",
    },
    {
        "title": "PQ dump",
        "alias": "PQDump",
        "cmd": 'cat /opt/pq_info.json',
        "desc": "Dumps the pq_info.json file. This is the Picture Quality information file generated by Workbench.",
        "target": "ssh",
        "group": "Video codec",
        "format": "json",
    },
    {
        "title": "Stem version",
        "alias": "StemVersion",
        "cmd": "adb shell grep 'Stem FW' /opt/logs/StemApp.log | tail -1 | cut -f5- -d:",
        "desc": "Version of Stem cable firmware. This works on Cherry versions <=40.",
        "target": "adb",
        "group": "Stem",
        "format": "raw",
    },
    {
        "title": "Stem version - CH >= 41",
        "alias": "StemVersionData",
        "cmd": "adb shell grep 'Stem FW' /data/logs/StemApp.log | tail -1 | cut -f5- -d:",
        "desc": "Version of Stem cable firmware This works on Cherry versions >=41.",
        "target": "adb",
        "group": "Stem",
        "format": "raw",
    },
    {
        "title": "Check enforce mode",
        "alias": "EnforceMode",
        "cmd": "adb shell getenforce",
        "desc": "This prints the global SELinux mode: either Enforcing or Permissive.",
        "target": "adb",
        "group": "Cherry",
        "format": "raw",
    },
    {
        "title": "Cherry/Live app versions",
        "alias": "CherryAppVersions",
        "cmd": "adb shell cat /data/logs/uk.sky.cherry.log | grep -m 1 -o -E 'getInstalledApplicationList list=\"(.*)' | cut -d= -f2- | cut -d\\\" -f2-",
        "desc": "Shows Cherry app versions. versionName of APKs. This is pulled from the logs and is more verbose than the 'short' version.",
        "target": "adb",
        "group": "Cherry",
        "format": "json",
    },
    {
        "title": "Cherry/Live app versions (short)",
        "alias": "CherryAppVersionsShort",
        "cmd": "adb shell pm list packages -3 --show-versioncode",
        "desc": "Shows Cherry app versions. These are the short versions of APKs.",
        "target": "adb",
        "group": "Cherry",
        "format": "json",
    },
    {
        "title": "Test ssh connection",
        "alias": "TestSsh",
        "cmd": "ls /",
        "switches": "-vv",
        "desc": "Test ssh using -vv (very verbose) setting to debug connection issues.\nIf ssh connection is established ls is performed in Llama root.",
        "target": "ssh",
        "group": "Test",
        "format": "raw",
    },
    {
        "title": "A command that succeeds",
        "alias": "Succeed",
        "cmd": "pwd",
        "desc": "A command that returns a success code.\nProvided to test scripts.",
        "target": "raw",
        "group": "Test",
        "format": "raw",
    },
    {
        "title": "A command that fails",
        "alias": "Fail",
        "cmd": "ls /opt/not_a_file",
        "desc": "A command that returns a fail code.\nProvided to test script failures.",
        "target": "ssh",
        "group": "Test",
        "format": "raw",
    },
    {
        "title": "Launch App",
        "alias": "LaunchApp",
        "cmd": 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=pointer.cherry.com.halfbrick.fruitninjasky 2>/dev/null',
        "desc": "Launch an App (in this case FruitNinja).\n pointer.cherry.team.nex.luminous\n pointer.cherry.com.halfbrick.fruitninjasky\n pointer.cherry.team.nex.starri\n com.sky.trials.app\n pointer.cherry.us.zoom.tv",
        "target": "ssh",
        "group": "AS",
        "format": "raw",
    },
    {
        "title": "TIP: Secret CAL/APP scene",
        "alias": "TIP:SecretCAL/APPscene",
        "cmd": 'none',
        "desc": "Launch any Cherry/CAL app and enter:\nPLAY + 7327\n... to exit press 0",
        "target": "tip",
        "group": "[TIPS]",
        "format": "raw",
    },
    {
        "title": "TIP: Switch Glass to CUG softcat",
        "alias": "TIP:CugSoftcat",
        "cmd": 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=com.sky.trials.app 2>/dev/null',
        "desc": "Launch the Cherry Trails (Minions) app and enter:\n284555 CUG\n284444 Pre-CUG",
        "target": "ssh",
        "group": "[TIPS]",
        "format": "raw",
    },
    {
        "title": "TIP: Access Glass engineering settings",
        "alias": "TIP:EngSettings",
        "cmd": 'none',
        "desc": "Move the focus to the 'Settings' button and enter:\n78253 ENTER",
        "target": "tip",
        "group": "[TIPS]",
        "format": "raw",
    },
    {
        "title": "Omnia",
        "alias": "LaunchOmnia",
        "cmd": 'https://omnia.si.producthub.sky',
        "desc": "Home of Logs and Cherry/Live firmware images.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "RDK Portal",
        "alias": "LaunchRdkPortal",
        "cmd": 'https://rdkportal.ccp.xcal.tv/builds?image_name=SKTL11AEI_',
        "desc": "Home of Llama/Glass firmware images. (URL defaults to Llama UK images)",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "RDK Portal Glass v1 Releases",
        "alias": "LaunchRdkPortalReleases",
        "cmd": 'https://rdkportal.ccp.xcal.tv/builds?job_name%5B%5D=SKY-LLAMA-Panel-Yocto-Release&image_name=SKTL11AEI_',
        "desc": "Home of Llama/Glass v1 firmware images. (URL defaults to Llama UK release images)",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "RDK Portal Glass v2 Releases",
        "alias": "LaunchRdkPortalG2Releases",
        "cmd": 'https://rdkportal.ccp.xcal.tv/builds?job_name%5B%5D=SKY-LLAMA-PANEL-G2-Yocto-Build&image_name=SKTL21',
        "desc": "Home of Llama/Glass v2 firmware images. (URL defaults to Llama UK release images)",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Comcast RCU Releases",
        "alias": "LaunchComcastRcuReleases",
        "cmd": 'https://ccp.sys.comcast.net/issues/?jql=(text%20~%20LC103%20OR%20text%20~%20%22LC103-10%22)%20AND%20project%20%3D%20%22CPE%20Release%20Management%22%20ORDER%20BY%20created%20DESC',
        "desc": "Search Comcasts issues for possible RCU release pages (download image .tgz files).",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "RDK Analytics Portal",
        "alias": "RDKAnalyticsPortal",
        "cmd": 'https://rdkanalyticsportal.r53.xcal.sky/home/#/logs/file',
        "desc": "Home of Llama/Glass logs. (See also Omnia)",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "RDK API documentation",
        "alias": "RDKAPIDocumentation",
        "cmd": 'https://rdkcentral.github.io/rdkservices/#/README',
        "desc": "RDK API documentation.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Screen Gateway",
        "alias": "ScreenGateway",
        "cmd": 'http://$LLAMA_IP:5800',
        "desc": "Launch the Screen Gateway app in a web browser. Realtime screen (OST) viewing.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Appserviced Gateway",
        "alias": "AppservicedGateway",
        "cmd": 'http://$LLAMA_IP:8090/index.html',
        "desc": "Launch the Appserviced Gateway in web browser.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Web inspector",
        "alias": "WebInspector",
        "cmd": 'http://$LLAMA_IP:10000',
        "desc": "Launch the Web inspector in web browser. When the browser loads click 'Inspect' button.\n"
                "Documentation here:\n"
                "https://developer.comcast.com/docs/documentation/develop/testing--debugging/remote-web-inspector",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Mediarite web",
        "alias": "MediariteWeb",
        "cmd": 'http://$LLAMA_IP:40660',
        "desc": "Launch the Mediarite Web interface in web browser. When the browser loads About->double click 'Build Number' title for more options. See https://www.stb.bskyb.com/confluence/display/SI/Mediarite",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "AS diag contexts",
        "alias": "ASDiagContexts",
        "cmd": 'http://$LLAMA_IP:9005/as/diag/contexts',
        "desc": "Show the AS diagnostic contexts in a web browser.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "QMS3",
        "alias": "QMS3",
        "cmd": 'https://integration-qms.eu.entos.sky.com/',
        "desc": "Launch QMS3 in a web browser.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "ASDAQ",
        "alias": "ASDAQ",
        "cmd": 'http://build01.mw.ethan.bskyb.com/asda/',
        "desc": "Launch ASDAQ in a web browser.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Monitoring and Support Dashboard",
        "alias": "MonitoringDashboard",
        "cmd": 'https://dashboard.qcontentalert.co.uk/support-console/',
        "desc": "Launch Monitoring and Support Dashboard in a web browser. This may be defunct as it mostly links to other services.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Q Services Browser",
        "alias": "QServicesBrowser",
        "cmd": 'https://cdn.skyq.sky.com/uk/epg/live/qsb/download/',
        "desc": "Launch Q Services Browser download page in a web browser.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Pathway",
        "alias": "Pathway",
        "cmd": 'https://appmanager.sky.com/',
        "desc": "Launch Pathway in a web browser.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Glass Workbench Home on Wiki",
        "alias": "WorkbenchHome",
        "cmd": 'https://wiki.at.sky/display/~RWN08/Glass+Workbench',
        "desc": "Launch Glass Workbench wiki home page in a web browser.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "STEM version, wiki release page",
        "alias": "StemReleasePage",
        "cmd": 'https://wiki.at.sky/display/CHY/Stem+-+HDMI+Adapter#StemHDMIAdapter-StemFirmwareSkyReleasenotes',
        "desc": "Launch STEM firmware release page in a web browser.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "RDK crash report page",
        "alias": "RdkCrashReport",
        "cmd": 'https://rdkstacktrace.r53.xcal.sky/',
        "desc": "Launch RDK crash stack trace page in a web browser.",
        "target": "url",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Fix SSH key",
        "alias": "FixSshKey",
        "cmd": 'ssh-keygen -R [$LLAMA_IP]:10022',
        "desc": "A fix for a changed SSH key. Remove the SSH key from your .ssh/known_hosts file.",
        "target": "raw",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Sky Live Device Manager",
        "alias": "LiveDeviceManager",
        "cmd": 'adb shell monkey -p com.sky.cherrydevicemanager -c android.intent.category.LAUNCHER 1',
        "desc": "Launch the Sky Live Device Manager app on the Cherry (you need to be viewing Cherry output).",
        "target": "adb",
        "group": "[UTILITIES]",
        "format": "raw",
    },
    {
        "title": "Test internal command",
        "alias": "TestCommand",
        "cmd": 'Test command',
        "desc": "A test to run an internal function. See llama_device.py & builtin_commands.py for details.",
        "target": "builtin",
        "group": "[builtin]",
        "format": "raw",
    },
    {
        "title": "All telemetry",
        "alias": "AllTelemetry",
        "cmd": 'All telemetry',
        "desc": "Capture the telemetry from Cherry.",
        "target": "builtin",
        "group": "[builtin]",
        "format": "json",
    },
    {
        "title": "First telemetry",
        "alias": "FirstTelemetry",
        "cmd": 'First telemetry',
        "desc": "Capture the first telemetry entry from Cherry.",
        "target": "builtin",
        "group": "[builtin]",
        "format": "json",
    },
    {
        "title": "Last telemetry",
        "alias": "LastTelemetry",
        "cmd": 'Last telemetry',
        "desc": "Capture the telemetry from Cherry.",
        "target": "builtin",
        "group": "[builtin]",
        "format": "json",
    },
    {
        "title": "Telemetry frequency",
        "alias": "TelemetryFrequency",
        "cmd": 'Telemetry frequency',
        "desc": "Capture the telemetry and summerize the frequency from Cherry.",
        "target": "builtin",
        "group": "[builtin]",
        "format": "json",
    },
    {
        "title": "Pull log and search",
        "alias": "PullLogAndSearch",
        "cmd": 'Pull log and search',
        "desc": "Pull a log from the llama and search for the given term.",
        "target": "builtin",
        "group": "[builtin]",
        "format": "json",
    },
    {
        "title": "Pull cherry log and search",
        "alias": "PullCherryLogAndSearch",
        "cmd": 'Pull cherry log and search',
        "desc": "Pull a log from the cherry and search for the given term.",
        "target": "builtin",
        "group": "[builtin]",
        "format": "json",
    }

]

default_commands = None


def get_default_commands():
    """
    Getter for global (pseudo-singleton) GlassCommands object (lazily instantiated).
    """
    global default_commands
    if default_commands is None:
        default_commands = GlassCommands()
    return default_commands


class GlassCommands:
    """
    The collection of Glass commands
    """

    def __init__(self):
        self.commands = []
        for cmd in glass_cmds:
            command = Command(title=cmd.get("title"), command=cmd.get("cmd"), description=cmd.get("desc"),
                              target=cmd.get("target"), group=cmd.get("group"))
            command.alias = cmd.get('alias')
            command.format = cmd.get('format')
            command.switches = cmd.get('switches')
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

    def get_cmd_name_list(self, attribute=None, value=None, exact_match=True) -> list[str]:
        """
        attribute string or array of strings
        value: string or 'All' to match all commands
        exact_match: if True, the value must match exactly, otherwise it can be a substring
        @return: list of command titles that match the attribute and value
        """
        cmd_list = []
        count = 0

        if value == 'All':
            attribute = None

        if attribute and type(attribute) is str:
            # If a single attribute is given, convert it to a list for consistency
            attribute = [attribute]

        # If value is a string split it into words (removing blanks), otherwise assume it's already a list
        values = []
        if type(value) is str:
            for word in value.split(" "):
                if len(word) > 0:
                    values.append(word)
        else:
            values = value

        for cmd in self.commands:
            match = True
            matched_words = 0
            if attribute:
                for word in values:
                    match = False

                    for attribute_n in attribute:
                        attribute_value = getattr(cmd, attribute_n, "")
                        match = is_match(attribute_value, word, exact_match)
                        if match:
                            matched_words += 1
                            break
                match = (matched_words == len(values))
            if match:
                count += 1
                title = cmd.get_title()
                if len(title) > 0:
                    cmd_list.append(title)
        # print("Total commands: " + str(count))
        return cmd_list

    def get_cmd_attribute_set(self, name):
        result = set()
        count = 0
        for cmd in self.commands:
            count += 1
            value = cmd.__getattribute__(name)
            if value:
                result.add(value)
        # print("Total values: " + str(count))
        return result


class Command:
    """
    A command that can be used addressing Glass/Cherry features.
    """

    def __init__(self, title, command, description, target, group):
        self.title = title
        self.command = command
        self.description = description
        self.target = target
        self.group = group
        self.alias = None
        self.format = None
        self.switches = None

    def generate_full_command(self) -> str:
        """
        Generates the 'full' command - in the case of 'rdk' commands their curl/json wrapper is added.
        @return: str
        """
        target = self.get_target()
        result = self.get_command()  # default to raw
        if target == "rdk":
            result = generate_curl_rpc(result)
        return result

    def get_title(self):
        """
        Plain text, short description of the command (as it appears in menus/buttons).
        @return: str
        """
        return self.title

    def get_description(self):
        """
        Plain text - user facing description.
        @return: str
        """
        return self.description

    def get_command(self):
        """
        The command (line) - what needs to be 'typed' into a shell.
        @return: str: the command (although this can be in shortened form in the case of 'rdk' targets).
        """
        return self.command

    def get_target(self):
        """
        Where is this command going (how to execute it)
        'raw' local machine shell
        'ssh' executed on Glass via ssh
        'rdk' as ssh, but the command is only the JSON payload to an rdk call - it wrapper is added
        'adb' on Cherry via adb
        @return: str 'ssh', 'rdk', 'raw'
        """
        return self.target

    def get_format(self):
        """
        The output format; raw or json
        @return: "raw", "json"
        """
        return self.format

    def get_alias(self):
        """
        The shortened name of the command which needn't change even in the event of the command name changing.
        @return: str
        """
        return self.alias

    def get_switches(self):
        """
        Any additional switches to add to the command line "-f"
        @return:
        """
        return self.switches

    def get_response_is_json(self):
        """
        Is the output of the command JSON
        @return: bool
        """
        return self.format == "json"

    # def __str__(self):
    #     return self.title


def generate_curl_rpc(json_str):
    """
    If target is RDK the command may be defined as just the JSON payload.
    This function takes the JSON and generates the "curl" wrapper.

    Confirm of ALL RDK commands are POST? They seem to be.
    """
    cmd = "curl -X POST -s -d \'" + json_str + "\' http://127.0.0.1:9998/jsonrpc"
    return cmd


def cmds_reserialise():
    """
    Pretty serialise the commands - this lets you control order and programmatically add params if needed

    Output to string escaping \n in desc - one command had \n embedded, so doesn't play nicely with Print
    """
    result = ["glass_cmds = ["]
    first = True

    for cmd in glass_cmds:
        title = cmd.get('title')
        desc = cmd.get('desc').replace('\n', '\\n')
        command = cmd.get('cmd')
        switches = cmd.get('switches')
        target = get_with_default(cmd, 'target', "rdk")  # rdk, raw (determines the 'wrapper' curl endpoint)
        group = get_with_default(cmd, 'group', target)  # rdk, raw (determines the 'wrapper' curl endpoint)
        alias = get_with_default(cmd, 'alias', title.replace(' ', ''))
        cmd_format = cmd.get('format')
        if not cmd_format:
            if command.find("json") != -1 or command.find("curl") != -1:
                cmd_format = "json"
            else:
                cmd_format = "raw"
        notes = cmd.get("notes")

        # Close the previous with the necessary comma separator
        if not first:
            result.append("    },")
        first = False

        result.append("    {")
        result.append('        "title": "' + title + '",')
        result.append('        "alias": "' + alias + '",')
        result.append('        "cmd": ' + "'" + command + "'" + ',')
        if switches:
            result.append('        "switches": "' + switches + '",')
        result.append('        "desc": "' + desc + '",')
        result.append('        "target": "' + target + '",')
        if notes:
            result.append('        "notes": "' + notes + '",')
        result.append('        "group": "' + group + '",')
        result.append('        "format": "' + cmd_format + '",')

    result.append("    }")
    result.append("]")

    return "\n".join(result)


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
