import io
import os.path

import string_utils
from flash_worker import FlashWorker
from src import get_project_root, process_command_neo


class AsyncFlashStem(FlashWorker):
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

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        print("Thread working")

        self.clear_output_window()
        self.async_line_update("Stem image upload: " + self.image_name + '\n')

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

        # self.image_name = "VA100_1.2.1.bin"

        line_download_template = 'SWDownload "https://ssr.xdp.eu-1.xcal.tv/cgi-bin/sky-sign-redirect.pl?partnerid=sky-uk&F=stb_cdl/<IMAGE_NAME>"'
        # line_flash_template = 'test -e /data/<IMAGE_NAME> && nohup StemApp -u /data/<IMAGE_NAME> > /dev/null && rm -f /data/<IMAGE_NAME>'
        # line_flash_template = 'test -e /data/<IMAGE_NAME> && nohup StemApp -u /data/<IMAGE_NAME> && rm -f /data/<IMAGE_NAME>'
        line_flash_template = 'test -e /data/<IMAGE_NAME> && nohup StemApp -u /data/<IMAGE_NAME> && cat /data/logs/StemApp.log && rm -f /data/<IMAGE_NAME>'

        line_download = line_download_template.replace("<IMAGE_NAME>", self.image_name)
        line_flash = line_flash_template.replace("<IMAGE_NAME>", self.image_name)

        script = []
        script.append("# This is an-auto generated script file from Glass Workbench to flash Stem firmware.")
        script.append("# Feel free to delete me...")
        script.append("echo Workbench STEM flash script running...")
        script.append("cd /data")
        script.append("pwd")
        script.append(line_download)
        script.append("echo Download finished")
        script.append("sleep 2")
        script.append(line_flash)
        script.append("echo Flash finished")
        script.append("sleep 2")

        script_text = "\n".join(script)
        print("Script:")
        print(script_text)

        project_path = get_project_root()
        temp_folder_path = os.path.join(project_path, "tmp")
        if not os.path.exists(temp_folder_path):
            os.mkdir(temp_folder_path)

        script_file_name = "_workbench_fw_update.sh"
        script_file_path = os.path.join(temp_folder_path, script_file_name)

        with io.open(script_file_path, "wt") as file:
            file.write(script_text)

        # FIXME: adb connect

        result = self.llama.post_local_command("adb push " + script_file_path + " /data", line_handler=self.async_line_update)
        commands = ["adb", "shell", 'cd /data & ls -l & chmod +x /data/' + script_file_name]
        commands = ["adb", "shell", 'cd /data && pwd && ls -l _* && chmod +x /data/' + script_file_name + ' && ls -l _* && . ./' + script_file_name]
        result = process_command_neo(commands, line_handler=self.async_line_update)

        # result = self.llama.post_local_command('adb shell "chmod +x /data/' + script_file_name + '"', line_handler=self.async_line_update)


        return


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
