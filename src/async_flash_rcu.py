import os

import string_utils
from flash_worker import FlashWorker
from oo_utils import delegate_prototype_check
from worker_thread import WorkerThread


class AsyncFlashRcu(FlashWorker):
    """
    A thread to flash RCU
    FIXME: Network Id: 21 Network Type: Bluetooth
      getBleStatusDeprecated - please use thunder plugin method
    """

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        print("Thread working")

        self.clear_output_window()
        self.async_line_update("Remote (RCU) image upload: " + self.image_name)

        success = True  # Assume operation is working
        message = "OK"
        result = self.llama.scp_upload(self.image_path, "/tmp", line_handler=self.async_line_update)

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
