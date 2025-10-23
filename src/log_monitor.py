import datetime
import re

from dict_serialisable import DictSerialisable
from flash_worker import FlashWorker
from id_dict import IdDict
from log_file_llama import LogFileLlama
from process_utils import Result
from state_observer import StateObserver, StateContext
from ui.property_sheet import IDescribableProperties, PropertyDescriptorTable, PropertyDescriptor


class StateTrigger(DictSerialisable, IDescribableProperties):
    """
    A state trigger is a search term (the find string) which is fed lines of test to see if it is a match.
    Upon matching it stores the match. The owner of the trigger should then propagate a state change.
    """

    def __init__(self, find="", state_key="", state_value="", is_regex: bool = False):
        self.find = find
        self.is_regex = is_regex
        self.state_key = state_key
        self.state_value = state_value
        self.force_quit = False
        self.id = -1  # id in logmonitor dict
        self.matched_text = None

        self.iid = None  # Tag for ui (treeentry)
        self.found_regex_group_dict = None

    def set_id(self, id_val):
        """is is the id in the monitor's dict"""
        self.id = id_val

    def set_iid(self, iid_val):
        """ iid is the id in tree """
        self.iid = iid_val

    def is_match(self, text) -> bool:
        """
        Returns bool, True if the find term matches the text.
        If the find term is a regex, the self.found_regex_group_dict is populated with the match dict
        @param text:
        @return: True if there is a match
        """
        result = False
        self.found_regex_group_dict = None  # Clear any previous regex match.

        if self.is_regex:
            found = re.search(self.find, text)
            if found:
                result = True
                # found is Match[] - store the match to the dict
                print(f"Regex is_match: {found[0]}")

                self.found_regex_group_dict = found.groupdict()
                for k, v in self.found_regex_group_dict.items():
                    print(f"Regex match kv: {k} = {v}")

        else:
            if text.find(self.find) != -1:
                result = True

        # If we have a match - store it
        if result:
            self.matched_text = text

        return result

    def has_match(self):
        return self.matched_text is not None

    def reset_match(self):
        self.matched_text = None

    def get_matched_regex_dict(self):
        return self.found_regex_group_dict

    def get_matched_text(self):
        """
        The text from the last match that returned True. This is reset on further Failed tests, so you cannot rely on
        it after the on_state_changed handler has fired.
        @return: str
        """
        return self.matched_text

    @staticmethod
    def serialise_dict():
        """
        Returns a dictionary of attributes with the (constructor) default attributes.
        @return:
        """
        result = {
            "find": "",
            "state_key": None,
            "state_value": None,
            "is_regex": False
        }
        return result

    def is_valid(self):
        if self.find:
            return True
        return False

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        # XXX: Change "highlight" to "accent" for the state_key and state_value
        props = [
            PropertyDescriptor("find", style="highlight", annotation="Use regex capture: (?P<app>[\\S]*)",
                               tip_text="A named capture group provides key (name) and value.\ne.g.\nGoing to set FOREGROUND for (?P<app>[\\S]*)"),
            PropertyDescriptor("state_key", style="highlight",
                               tip_text="The key to set in the monitor's state dictionary when the trigger fires."),
            PropertyDescriptor("state_value", style="highlight",
                               tip_text="The value to set in the monitor's state dictionary when the trigger fires."),
            PropertyDescriptor("is_regex", force_type=bool,
                               tip_text="True if the find term is a regular expression.\nLeave unchecked for a simple text match.")
        ]
        property_table.add(cls, props)


class LogMonitor(FlashWorker, DictSerialisable, IDescribableProperties):
    """
    A thread to monitor a log file.
    You can add arbitrary numbers of 'triggers' and 'observers'. triggers respond to log lines by changing a state.
    Observers listen for state changes.
    """

    def __init__(self, log_path="/opt/logs/sky-messages.log", is_cherry=False, label=None, whole_log=False, **kwargs):
        super().__init__(**kwargs)
        self.log_path = log_path
        self.is_cherry = is_cherry

        self.states = {}  # A dictionary of states that triggers populate and observers get told about.
        self.states_set_by_trigger = {}  # A dictionary of states and the trigger that set them. Uses same keys as states.

        # A label so that steps can reference this monitor (if not given the 'name' is used as a default)
        self.label = label
        if not self.label:
            self.label = self.name

        self.state_triggers = IdDict(self)
        self.state_observers = IdDict(self)

        self.on_hit_callback = None
        self.on_hit_reset_callback = None

        self.log_file = None  # Handle to a log_file derived class to accumulate lines

        self.whole_log = whole_log  # If True, the whole log is read (inc history).

    def add_state_trigger(self, trigger: StateTrigger):
        key = self.state_triggers.add_item(trigger)
        trigger.set_id(key)
        return key

    def delete_state_trigger(self, trigger: StateTrigger):
        self.state_triggers.delete_matching_value(trigger)

    def set_state_entry(self, key, value, trigger=None, trigger_key=0, notify=False):
        """
        Sets an entry in the states (dict).
        This is NOT the 'observable state' from the inherited IObservable.
        @param key:
        @param value:
        @param trigger:
        @param trigger_key:
        @param notify:
        """
        self.states[key] = value
        self.states_set_by_trigger[key] = trigger
        print(f"Monitor: set_state {key} {value} {self.state_observers.items()}")
        if notify:
            for ob_key, observer in self.state_observers.items():  # type: int, StateObserver
                observer.on_state_change(key, value, StateContext(trigger, trigger_dict=self.state_triggers,
                                                                  trigger_key=trigger_key,
                                                                  observer_dict=self.state_observers,
                                                                  observer_key=ob_key))

    def reset_states(self):
        self.states.clear()
        self.states_set_by_trigger.clear()

        for key, trigger in self.state_triggers.items():  # type: int, StateTrigger
            print("Trigger reset")
            trigger.reset_match()
            self.on_hit_reset(trigger)

    def add_state_observer(self, observer: StateObserver):
        key = self.state_observers.add_item(observer, no_dupes=True)
        return key

    def on_hit(self, trigger):
        if self.on_hit_callback:
            self.on_hit_callback(self, trigger)
        else:
            print("No hit callback!!!")

    def set_on_hit_callback(self, on_hit_callback):
        self.on_hit_callback = on_hit_callback

    def on_hit_reset(self, trigger):
        if self.on_hit_reset_callback:
            self.on_hit_reset_callback(self, trigger)

    def set_on_hit_reset_callback(self, on_hit_reset_callback):
        self.on_hit_reset_callback = on_hit_reset_callback

    def handle_line(self, text):
        """
        As the monitor receives each line we need to check if it fires a Trigger.
        @param text:
        @return: non-None = force thread to quit
        """
        self.async_line_update(text)

        # =================
        # Test - check the time on the line
        #  Refactor line consume should be in the log_file class
        # Create item and add to list
        item = self.log_file.append_line(text)

        if item.is_canonical:
            # Get any known UTC and update the file's running UTC (this assumes events are sequential)
            # print(">>>")
            utc = item.datetime
            # print("Log: " + str(utc))
            now = datetime.datetime.now(datetime.timezone.utc)
            # print("NowU: " + str(now))
            # print("<<<")

            """
            >>>
            Log: 2024-09-10 13:48:34.523887
            Now: 2024-09-10 14:48:35.658152
            <<<
            """
        # END
        # =================

        # Debug: Dump text
        print(">>>>> " + text)

        for key, trigger in self.state_triggers.items():  # type: int, StateTrigger
            print(f"Testing trigger: {trigger.find}")
            found = trigger.is_match(text)
            if found:
                print("Monitor: Trigger HIT")

                # If there is a state key (there normally will be) write the value. This is True even if we have a
                # regex capture,
                if trigger.state_key:
                    self.set_state_entry(trigger.state_key, trigger.state_value, trigger=trigger, trigger_key=key,
                                         notify=True)

                # If we have a regex match we *may* have capture groups - both their var (names) and values also go
                # into the state dict
                if trigger.is_regex:
                    group_dict = trigger.get_matched_regex_dict()
                    if group_dict:
                        for group_key, group_value in group_dict.items():
                            # TODO: Review should trigger_key param be key or group_key?
                            self.set_state_entry(group_key, group_value, trigger=trigger, trigger_key=key, notify=True)

                self.on_hit(trigger)

                if trigger.force_quit:
                    self.abandon()
            else:
                # print("Monitor: Trigger MISS: " + text)
                ...

        if self.is_abandoned():
            # Force the Process to kill the thread - return non-None
            print("Abandoned - returning thread kill code")
            return 1
        return

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        self.clear_output_window()
        self.async_line_update("Monitoring: " + self.image_name + '\n')

        print("Monitoring..." + self.log_path)

        # TODO: LLAMA ONLY (and this isn't really a 'file'), MAY have to deal with restart etc
        self.log_file = LogFileLlama(file_path=self.log_path, full_parse=False)

        # This won't terminate!
        # tail -n0 -f  -> follows the file output only from new output -n0 is the count of 'back' lines to include.
        self.result = Result(text="Monitor started")
        if self.is_cherry:

            tail_cmd = self.llama.patch_adb_shell_command(f"adb shell tail -n1 -f {self.log_path}")

            if self.whole_log:
                tail_cmd = self.llama.patch_adb_shell_command(f"adb shell tail -n+1 -f {self.log_path}")

            # The android tail implementation is different - it doesn't respect -n0, we have to make do with -n1
            self.result = self.llama.post_local_command(tail_cmd,
                                                        line_handler=self.handle_line, quiet=True)
        else:
            # FIXME: Tail from start on whole_file - check this is correct
            tail_cmd = "tail -n0 -f " + self.log_path
            if self.whole_log:
                tail_cmd = "tail -n+1 -f " + self.log_path
            self.result = self.llama.post_ssh_command_line_callback(tail_cmd,
                                                                    line_handler=self.handle_line, quiet=True)
        self.result.set_text("Monitor finished")
        self.progress_bar['value'] = 100
        return

    def to_json_data(self):
        return super().to_json_data()

    @staticmethod
    def serialise_dict():
        """
        Returns a dictionary of attributes with the (constructor) default attributes.
        This facilitates object serialisation/de-serialisation (via class constructor to populate defaults).
        Defaults are provided so they can be omitted for simpler/minimal serialisation.
        @return:
        """
        result = FlashWorker.serialise_dict()
        del result["image_dir"]
        del result["image_name"]
        # NOTE: NO state_observers - they are populated dynamically by linking with the step monitor_label
        result.update({
            "log_path": "",
            "is_cherry": False,
            "label": None,
            "state_triggers": [],
            "whole_log": False
        })
        return result

    def is_valid(self):
        if self.log_path and self.label:
            return True
        return False

    # noinspection SpellCheckingInspection
    @classmethod
    def get_log_paths_generator(cls, prop_item):
        result = []

        result.append("===== Common =====")
        common_paths = [
            "/opt/logs/sky-messages.log",
            "/opt/logs/swupdate.log",
            "/opt/logs/wpeframework.log",
            "/data/logs/com.sky.apkmanager.log",
            "/data/logs/kernel.log",
            "/data/logs/uk.sky.cherry.log",
            "/data/logs/zygote64.log"
        ]
        result.extend(common_paths)

        result.append("===== All =====")
        llama_files = ["CapDebug.txt", "ConnectionStats.txt", "airplay.log", "audiocapturemgr.log", "audioserver.log",
                       "bluez.log", "btmgrlog.txt", "card-provision-check.log", "caupdate.log", "cec_log.txt",
                       "certinfo.txt", "cgrmemorytest.log", "cgrpmemory.log", "core_log.txt", "cridataparser.log",
                       "cronjobs_update.log", "crun.log", "ctrlm_log.txt", "dcmscript.log", "device_details.log",
                       "dibbler.log", "disk_cleanup.log", "diskinfo.log", "dnsmasq.log", "dropbear.log", "ecfs.txt",
                       "fog.log", "gst-cleanup.log", "ipSetupLogs.txt", "iptables.log", "libledger.log",
                       "lighttpd.error.log", "mediarite.log", "messages.txt", "mount_log.txt", "netsrvmgr.log",
                       "nlmon.log", "ntp.log", "parodus.log", "perfmonstatus.log", "ping_telemetry.log", "pqserver.log",
                       "pqstats.log", "pwrstate.log", "rdk_milestones.log", "rdk_shell.log", "rdkconfig.txt",
                       "rdkssa.txt", "rdkssaott.txt", "rdm_status.log", "rebootInfo.log", "rebootreason.log",
                       "remote-debugger.log", "restartXdial.txt", "rfcscript.log", "ripple.log", "rippleversion.txt",
                       "rtrouted.log", "servicenumber.log", "sky-messages.log", "skyversion.txt", "socprov.log",
                       "sslendpoints.log", "ssmdataparser.log", "startup_stdout_log.txt", "storagemgr.log",
                       "subttxrend-app.log", "swupdate.log", "syslog_fallback.log", "system.log", "systimemgr.log",
                       "telemetry2_0.txt.0", "top_log.txt", "tr69hostif.log", "tvservice.log", "uimgr_log.txt",
                       "usbpublish.log", "version.txt", "videodecoder.log", "webconfig.log", "wpa_supplicant.log",
                       "wpeframework.log", "xdial.log"]
        for file in llama_files:
            result.append("/opt/logs/" + file)
        cherry_files = ["AndroidRuntime.log", "BOOT.log", "BootAnimation.log", "DeviceInfoService.log",
                        "DeviceManagerUtilService.log", "Diag_Lib.log", "FWManagerService.log", "IPC.log",
                        "LEDManagerService.log", "LibBpfLoader.log", "MirroringApp.log", "PowerResetManagerService.log",
                        "QCOMSysDaemon.log", "RFCControlService.log", "ResourceMonitorService.log", "ResourceType.log",
                        "S3LogUpload.log", "SecurityManagerService.log", "StemApp.log", "StemSDR.log",
                        "UpdateBootReason.log", "WebViewLibraryLoader.log", "WebViewLoader-.log", "XConfInit.log",
                        "XpkiManagerService.log", "adbd.log", "adsprpcd.log", "android.ext.services.log",
                        "android.hardware.atrace@1.0-service.log", "android.hardware.audio@2.0-service.log",
                        "android.hardware.bluetooth@1.0-service-qti.log", "android.hardware.boot@1.0-service.log",
                        "android.hardware.camera.provider@2.4-service_64.log", "android.hardware.cas@1.1-service.log",
                        "android.hardware.configstore@1.1-service.log", "android.hardware.contexthub@1.0-service.log",
                        "android.hardware.drm@1.0-service.log", "android.hardware.drm@1.2-service.clearkey.log",
                        "android.hardware.gatekeeper@1.0-service-qti.log", "android.hardware.gnss@2.0-service-qti.log",
                        "android.hardware.graphics.composer@2.3-service.log", "android.hardware.health@2.0-service.log",
                        "android.hardware.keymaster@4.0-service-qti.log", "android.hardware.light@2.0-service.log",
                        "android.hardware.memtrack@1.0-service.log",
                        "android.hardware.neuralnetworks@1.2-service-qti.log", "android.hardware.power@1.0-service.log",
                        "android.hardware.sensors@2.0-service.log", "android.hardware.thermal@1.0-service.log",
                        "android.hardware.tv.cec@1.0-service.log", "android.hardware.usb@1.0-service.log",
                        "android.hardware.vibrator@1.0-service.log", "android.hardware.wifi@1.0-service.log",
                        "android.hidl.allocator@1.0-service.log", "android.process.acore.log",
                        "android.process.media.log", "android.system.suspend@1.0-service.log", "apexd.log",
                        "art_apex.log", "audioserver.log", "bootstat.log", "cameraserver.log", "cdsprpcd.log",
                        "cnss-daemon.log", "com.android.bluetooth.log", "com.android.dynsystem.log",
                        "com.android.keychain.log", "com.android.localtransport.log",
                        "com.android.managedprovisioning.log", "com.android.mtp.log", "com.android.music.log",
                        "com.android.onetimeinitializer.log", "com.android.packageinstaller.log",
                        "com.android.permissioncontroller.log", "com.android.printspooler.log",
                        "com.android.providers.calendar.log", "com.android.se.log", "com.android.settings.log",
                        "com.android.systemui.log", "com.android.traceur.log", "com.iwedia.skyaskeyboard.log",
                        "com.qti.diagservices.log", "com.qualcomm.qti.qdma.log",
                        "com.qualcomm.qti.qms.service.connectionsecurity.log",
                        "com.qualcomm.qti.services.secureui:sui_service.log", "com.qualcomm.qti.workloadclassifier.log",
                        "com.qualcomm.timeservice.log", "com.sky.analytics_manager.log", "com.sky.apkmanager.log",
                        "com.sky.bluetoothrcuservicehostapp.log", "com.sky.cherry.appsupport.log",
                        "com.sky.cherry.devicemanagerservice.log", "com.sky.cherry.pullswupdate.log",
                        "com.sky.cherry.wdmonitor.log", "com.sky.reporting_service.log", "console.log",
                        "dun-server.log", "flags_health_check.log", "fsverity_init.log", "gatekeeperd.log",
                        "hwservicemanager.log", "incidentd.log", "init.log", "init.qcom.early.log",
                        "initiatePullSWUpdate.log", "initiateSWUpdate.log", "installd.log", "ipacm.log",
                        "irsc_util.log", "kernel.log", "keystore.log", "libledger.log", "lmkd.log", "logd.log",
                        "media.codec.log", "media.extractor.log", "media.metrics.log", "media.swcodec.log",
                        "mediadrmserver.log", "mediaserver.log", "migrate-seriali.log", "migrate_legacy_obb_data.log",
                        "mini-keyctl.log", "mm-pp-dpps.log", "netd.log", "org.rdk.cast.log", "pd-mapper.log",
                        "perfservice.log", "pm-proxy.log", "pm-service.log", "properties.log", "qcom-system-daemon.log",
                        "qseecomd.log", "rdkutil.log", "rmt_storage.log", "sdcard.log", "sensors.qti.log",
                        "servicemanager.log", "slLogMonitor.log", "slXConfMgrService.log", "ssgqmigd.log", "statsd.log",
                        "storaged.log", "surfaceflinger.log", "sw_version.log", "system_server.log", "tftp_server.log",
                        "thermal-engine.log", "time_daemon.log", "tombstoned.log", "tzdatacheck.log",
                        "uk.sky.cherry.launcher.log", "uk.sky.cherry.log", "update_engine.log", "usbd.log",
                        "vendor.display.color@1.0-service.log", "vendor.qti.esepowermanager@1.0-service.log",
                        "vendor.qti.hardware.capabilityconfigstore@1.0-service.log",
                        "vendor.qti.hardware.cryptfshw@1.0-service-qti.log",
                        "vendor.qti.hardware.display.allocator@1.0-service.log",
                        "vendor.qti.hardware.perf@2.1-service.log",
                        "vendor.qti.hardware.qdutils_disp@1.0-service-qti.log",
                        "vendor.qti.hardware.qseecom@1.0-service.log",
                        "vendor.qti.hardware.qteeconnector@1.0-service.log",
                        "vendor.qti.hardware.sensorscalibrate@1.0-service.log",
                        "vendor.qti.hardware.soter@1.0-service.log", "vendor.qti.hardware.tui_comm@1.0-service-qti.log",
                        "vendor.qti.secure_element@1.0-service.log", "vndservicemanager.log", "vold.log",
                        "vold_prepare_subdirs.log", "webview_zygote.log", "wfdhdcphalservice.log", "wfdvndservice.log",
                        "wificond.log", "wifidisplayhalservice.log", "wpa_supplicant.log", "xconfTeleUpload.log",
                        "xconf_prop_service.log", "zygote.log", "zygote64.log"]
        for file in cherry_files:
            result.append("/data/logs/" + file)
        return result

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("log_path", force_type=list, style="highlight",
                               options_generator=cls.get_log_paths_generator, options_filter=True,
                               tip_text="The path on the device of the log file."),
            PropertyDescriptor("state_triggers", hidden=True),
            PropertyDescriptor("is_cherry", force_type=bool, tip_text="True = cherry log file. False = llama."),
            PropertyDescriptor("states", force_type=dict, tip_text="XXX - test debug."),
            PropertyDescriptor("whole_log", force_type=bool,
                               tip_text="If checked imports the whole file rather than only new lines.")
        ]
        property_table.add(cls, props)


# noinspection SpellCheckingInspection

"""
[Use: https://arraythis.com/ to convert raw ls list to array]
Llama logs


CapDebug.txt
ConnectionStats.txt
airplay.log
audiocapturemgr.log
audioserver.log
bluez.log
btmgrlog.txt
card-provision-check.log
caupdate.log
cec_log.txt
certinfo.txt
cgrmemorytest.log
cgrpmemory.log
core_log.txt
cridataparser.log
cronjobs_update.log
crun.log
ctrlm_log.txt
dcmscript.log
device_details.log
dibbler.log
disk_cleanup.log
diskinfo.log
dnsmasq.log
dropbear.log
ecfs.txt
fog.log
gst-cleanup.log
ipSetupLogs.txt
iptables.log
libledger.log
lighttpd.error.log
mediarite.log
messages.txt
mount_log.txt
netsrvmgr.log
nlmon.log
ntp.log
parodus.log
perfmonstatus.log
ping_telemetry.log
pqserver.log
pqstats.log
pwrstate.log
rdk_milestones.log
rdk_shell.log
rdkconfig.txt
rdkssa.txt
rdkssaott.txt
rdm_status.log
rebootInfo.log
rebootreason.log
remote-debugger.log
restartXdial.txt
rfcscript.log
ripple.log
rippleversion.txt
rtrouted.log
servicenumber.log
sky-messages.log
skyversion.txt
socprov.log
sslendpoints.log
ssmdataparser.log
startup_stdout_log.txt
storagemgr.log
subttxrend-app.log
swupdate.log
syslog_fallback.log
system.log
systimemgr.log
telemetry2_0.txt.0
top_log.txt
tr69hostif.log
tvservice.log
uimgr_log.txt
usbpublish.log
version.txt
videodecoder.log
webconfig.log
wpa_supplicant.log
wpeframework.log
xdial.log

=====

Cherry

AndroidRuntime.log
BOOT.log
BootAnimation.log
DeviceInfoService.log
DeviceManagerUtilService.log
Diag_Lib.log
FWManagerService.log
IPC.log
LEDManagerService.log
LibBpfLoader.log
MirroringApp.log
PowerResetManagerService.log
QCOMSysDaemon.log
RFCControlService.log
ResourceMonitorService.log
ResourceType.log
S3LogUpload.log
SecurityManagerService.log
StemApp.log
StemSDR.log
UpdateBootReason.log
WebViewLibraryLoader.log
WebViewLoader-.log
XConfInit.log
XpkiManagerService.log
adbd.log
adsprpcd.log
android.ext.services.log
android.hardware.atrace@1.0-service.log
android.hardware.audio@2.0-service.log
android.hardware.bluetooth@1.0-service-qti.log
android.hardware.boot@1.0-service.log
android.hardware.camera.provider@2.4-service_64.log
android.hardware.cas@1.1-service.log
android.hardware.configstore@1.1-service.log
android.hardware.contexthub@1.0-service.log
android.hardware.drm@1.0-service.log
android.hardware.drm@1.2-service.clearkey.log
android.hardware.gatekeeper@1.0-service-qti.log
android.hardware.gnss@2.0-service-qti.log
android.hardware.graphics.composer@2.3-service.log
android.hardware.health@2.0-service.log
android.hardware.keymaster@4.0-service-qti.log
android.hardware.light@2.0-service.log
android.hardware.memtrack@1.0-service.log
android.hardware.neuralnetworks@1.2-service-qti.log
android.hardware.power@1.0-service.log
android.hardware.sensors@2.0-service.log
android.hardware.thermal@1.0-service.log
android.hardware.tv.cec@1.0-service.log
android.hardware.usb@1.0-service.log
android.hardware.vibrator@1.0-service.log
android.hardware.wifi@1.0-service.log
android.hidl.allocator@1.0-service.log
android.process.acore.log
android.process.media.log
android.system.suspend@1.0-service.log
apexd.log
art_apex.log
audioserver.log
bootstat.log
cameraserver.log
cdsprpcd.log
cnss-daemon.log
com.android.bluetooth.log
com.android.dynsystem.log
com.android.keychain.log
com.android.localtransport.log
com.android.managedprovisioning.log
com.android.mtp.log
com.android.music.log
com.android.onetimeinitializer.log
com.android.packageinstaller.log
com.android.permissioncontroller.log
com.android.printspooler.log
com.android.providers.calendar.log
com.android.se.log
com.android.settings.log
com.android.systemui.log
com.android.traceur.log
com.iwedia.skyaskeyboard.log
com.qti.diagservices.log
com.qualcomm.qti.qdma.log
com.qualcomm.qti.qms.service.connectionsecurity.log
com.qualcomm.qti.services.secureui:sui_service.log
com.qualcomm.qti.workloadclassifier.log
com.qualcomm.timeservice.log
com.sky.analytics_manager.log
com.sky.apkmanager.log
com.sky.bluetoothrcuservicehostapp.log
com.sky.cherry.appsupport.log
com.sky.cherry.devicemanagerservice.log
com.sky.cherry.pullswupdate.log
com.sky.cherry.wdmonitor.log
com.sky.reporting_service.log
console.log
dun-server.log
flags_health_check.log
fsverity_init.log
gatekeeperd.log
hwservicemanager.log
incidentd.log
init.log
init.qcom.early.log
initiatePullSWUpdate.log
initiateSWUpdate.log
installd.log
ipacm.log
irsc_util.log
kernel.log
keystore.log
libledger.log
lmkd.log
logd.log
media.codec.log
media.extractor.log
media.metrics.log
media.swcodec.log
mediadrmserver.log
mediaserver.log
migrate-seriali.log
migrate_legacy_obb_data.log
mini-keyctl.log
mm-pp-dpps.log
netd.log
org.rdk.cast.log
pd-mapper.log
perfservice.log
pm-proxy.log
pm-service.log
properties.log
qcom-system-daemon.log
qseecomd.log
rdkutil.log
rmt_storage.log
sdcard.log
sensors.qti.log
servicemanager.log
slLogMonitor.log
slXConfMgrService.log
ssgqmigd.log
statsd.log
storaged.log
surfaceflinger.log
sw_version.log
system_server.log
tftp_server.log
thermal-engine.log
time_daemon.log
tombstoned.log
tzdatacheck.log
uk.sky.cherry.launcher.log
uk.sky.cherry.log
update_engine.log
usbd.log
vendor.display.color@1.0-service.log
vendor.qti.esepowermanager@1.0-service.log
vendor.qti.hardware.capabilityconfigstore@1.0-service.log
vendor.qti.hardware.cryptfshw@1.0-service-qti.log
vendor.qti.hardware.display.allocator@1.0-service.log
vendor.qti.hardware.perf@2.1-service.log
vendor.qti.hardware.qdutils_disp@1.0-service-qti.log
vendor.qti.hardware.qseecom@1.0-service.log
vendor.qti.hardware.qteeconnector@1.0-service.log
vendor.qti.hardware.sensorscalibrate@1.0-service.log
vendor.qti.hardware.soter@1.0-service.log
vendor.qti.hardware.tui_comm@1.0-service-qti.log
vendor.qti.secure_element@1.0-service.log
vndservicemanager.log
vold.log
vold_prepare_subdirs.log
webview_zygote.log
wfdhdcphalservice.log
wfdvndservice.log
wificond.log
wifidisplayhalservice.log
wpa_supplicant.log
xconfTeleUpload.log
xconf_prop_service.log
zygote.log
zygote64.log



"""
