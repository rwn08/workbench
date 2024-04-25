import os

import string_utils
from oo_utils import delegate_prototype_check
from src import LlamaDevice
from worker_thread import WorkerThread


class AsyncFlashStem(WorkerThread):
    """
    A thread to flash Stem

    https://wiki.at.sky/display/CHY/Stem+-+HDMI+Adapter#StemHDMIAdapter-StemFWUpgradeFlow
    adb shell
    Update FW file Name
    FW_NAME="VA100_1.2.1.bin"
        Download and Program Stem using StemApp
    cd /data/
    SWDownload "https://ssr.xdp.eu-1.xcal.tv/cgi-bin/sky-sign-redirect.pl?partnerid=sky-uk&F=stb_cdl/$FW_NAME"
    test -e /data/$FW_NAME && nohup StemApp -u /data/$FW_NAME > /dev/null && rm -f /data/$FW_NAME


    XXX: Implement
    """

    def __init__(self, llama, image_dir, image_name, io_delegate=None, **kwargs):
        super().__init__(**kwargs)

        self.llama: LlamaDevice = llama
        self.image_dir = image_dir
        self.image_name = image_name

        # Wire-in the io_delegate, mapping local attributes to the delegate.
        self.io_delegate = io_delegate

        delegate_prototype_check(io_delegate,
                                 methods=["clear_output_window", "async_line_update"],
                                 attributes=["progress_bar"], require=True)
        self.progress_bar = io_delegate.progress_bar

        self.image_path = os.path.join(image_dir, image_name)

        print(self.image_path)

    def async_line_update(self, text):
        if self.io_delegate:
            self.io_delegate.async_line_update(text)

    def clear_output_window(self):
        if self.io_delegate:
            self.io_delegate.clear_output_window()

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        print("Thread working")

        self.clear_output_window()
        self.async_line_update("Stem image upload: " + self.image_name)

        """
        adb shell
        Update FW file Name
        FW_NAME="VA100_1.2.1.bin"
            Download and Program Stem using StemApp
        cd /data/
        SWDownload "https://ssr.xdp.eu-1.xcal.tv/cgi-bin/sky-sign-redirect.pl?partnerid=sky-uk&F=stb_cdl/$FW_NAME"
        test -e /data/$FW_NAME && nohup StemApp -u /data/$FW_NAME > /dev/null && rm -f /data/$FW_NAME


        cd /data/
        SWDownload "https://ssr.xdp.eu-1.xcal.tv/cgi-bin/sky-sign-redirect.pl?partnerid=sky-uk&F=stb_cdl/VA100_1.2.1.bin"
        test -e /data/VA100_1.2.1.bin && nohup StemApp -u /data/VA100_1.2.1.bin > /dev/null && rm -f /data/VA100_1.2.1.bin

        It may be necessary to create a client (Cherry) side shell script for the above:
        adb push scriptfile /opt
        adb shell "chmod +x /opt/scriptfile"
        adb shell ". /opt/scriptfile"
        """

        success = True  # Assume operation is working
        message = "OK"
        result = self.llama.scp_upload(self.image_path, "/tmp", line_handler=self.async_line_update)

        commands = '"cd /data/ & "'
        self.llama.post_local_command("adb shell ")

        if self.is_abandoned():
            return

        # Failing output:
        # debug1: connect to address 192.168.0.211 port 10022: Operation timed out
        # ssh: connect to host 192.168.0.211 port 10022: Operation timed out
        # scp: Connection closed
        if result.get_text().find("Operation timed out") != -1:
            success = False
            message = "Upload failed, operation timed out"

        if success:
            # ctrlmTestApp -c /tmp/LC103-10_firmware_5103.3.4.tgz
            self.async_line_update("RCU flashing...\n")
            result = self.llama.post_ssh_command_line_callback('ctrlmTestApp -c /tmp/' + self.image_name,
                                                               line_handler=self.async_line_update)
            if self.is_abandoned():
                return

            if result.get_text().find("PeripheralUpgradeEvent") == -1:
                success = False
                message = "Flash failed."
            else:
                self.async_line_update("Confirming version...\n")
                result = self.llama.run_glass_command_by_alias('BTSettings',
                                                               line_handler=self.async_line_update)
                ver = string_utils.extract_between(result.get_text(), "rcuswver:", '\n')
                if not ver:
                    ver = "<known>"
                self.async_line_update("RCU s/w version:" + ver + "\n")
        if success:
            self.progress_bar['value'] = 100
            self.async_line_update("OK")
        else:
            self.progress_bar['value'] = 0
            self.async_line_update(message)
