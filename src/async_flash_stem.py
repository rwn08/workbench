import io
import os.path

from file_utils import get_project_root
from flash_worker import FlashWorker
from process_utils import process_command_neo


class AsyncFlashStem(FlashWorker):
    """
    A thread to flash Stem

    https://wiki.at.sky/display/CHY/Stem+-+HDMI+Adapter#StemHDMIAdapter-StemFWUpgradeFlow
    https://wiki.at.sky/pages/viewpage.action?spaceKey=CHY&title=Stem+-+HDMI+Adapter

    Release notes link: (no automated way of parsing this)
    https://wiki.at.sky/display/CHY/Stem+-+HDMI+Adapter#StemHDMIAdapter-StemFirmwareSkyReleasenotes

    adb shell
    Update FW file Name
    FW_NAME="VA100_1.2.1.bin"
        Download and Program Stem using StemApp
    cd /data/
    SWDownload "https://ssr.xdp.eu-1.xcal.tv/cgi-bin/sky-sign-redirect.pl?partnerid=sky-uk&F=stb_cdl/$FW_NAME"
    test -e /data/$FW_NAME && nohup StemApp -u /data/$FW_NAME > /dev/null && rm -f /data/$FW_NAME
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
        print("Flashing STEM")
        print("url:      " + self.image_dir)
        print("filename: " + self.image_name)

        # line_download_template = 'SWDownload "https://ssr.xdp.eu-1.xcal.tv/cgi-bin/sky-sign-redirect.pl?partnerid=sky-uk&F=stb_cdl/<IMAGE_NAME>"'
        line_download_template = 'SWDownload "<IMAGE_DIR><IMAGE_NAME>"'
        # line_flash_template = 'test -e /data/<IMAGE_NAME> && nohup StemApp -u /data/<IMAGE_NAME> > /dev/null && rm -f /data/<IMAGE_NAME>'
        # line_flash_template = 'test -e /data/<IMAGE_NAME> && nohup StemApp -u /data/<IMAGE_NAME> && rm -f /data/<IMAGE_NAME>'
        line_flash_template = 'test -e /data/<IMAGE_NAME> && nohup StemApp -u /data/<IMAGE_NAME> && cat /data/logs/StemApp.log && rm -f /data/<IMAGE_NAME>'

        line_download = line_download_template
        line_download = line_download.replace("<IMAGE_NAME>", self.image_name)
        line_download = line_download.replace("<IMAGE_DIR>", self.image_dir)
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

        self.result = self.llama.ensure_adb_connected()

        if self.result.is_error():
            self.async_line_update("ADB connect failed. You could try menu Troubleshoot -> Cherry restart ADB",
                                   'highlight')
            return

        self.result = self.llama.post_local_command("adb push " + script_file_path + " /data",
                                                    line_handler=self.async_line_update)

        self.progress_bar['value'] = 50

        if self.is_abandoned():
            return

        # commands = ["adb", "shell", 'cd /data & ls -l & chmod +x /data/' + script_file_name]
        commands = ["adb", '-s', f'{self.llama.ip}', "shell",
                    'cd /data && pwd && ls -l _* && chmod +x /data/' + script_file_name + ' && ls -l _* && . ./' + script_file_name]
        self.result = process_command_neo(commands, line_handler=self.async_line_update)

        self.progress_bar['value'] = 100
        self.async_line_update("Please wait for Cherry to reboot before verifying STEM version.", 'highlight')

        return
