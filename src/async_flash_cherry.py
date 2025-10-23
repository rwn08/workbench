from flash_worker import FlashWorker
from process_utils import process_command_neo


class AsyncFlashCherry(FlashWorker):
    """
    A thread to flash Cherry
    """

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        print("Thread working")

        self.clear_output_window()
        self.async_line_update("Live image upload:  " + self.image_name + "\n")
        self.async_line_update("This can take a few minutes, please wait...\n", 'highlight')

        self.result = self.llama.ensure_adb_connected()
        if self.result.is_error():
            self.progress_bar['value'] = 0
            self.async_line_update("Error\n" + self.result.get_text(), "highlight")
            return

        # 'adb push $CHERRY_IMAGE /mnt/CDL/SKVC11LER_ota.bin'
        self.result = process_command_neo(
            ['adb', '-s', f'{self.llama.ip}', 'push', '-p', self.image_path, "/mnt/CDL/SKVC11LER_ota.bin"],
            line_handler=self.async_line_update)

        if self.result.is_error():
            self.progress_bar['value'] = 0
            self.async_line_update("Image upload failed.", "highlight")
            return

        if self.is_abandoned():
            return

        # 'adb shell "FlashApp"'
        self.result = process_command_neo(['adb', '-s', f'{self.llama.ip}', 'shell', '"FlashApp"'],
                                          line_handler=self.async_line_update)
        if self.result.get_text().find("Successfully updated the OTA Image") != -1:
            self.progress_bar['value'] = 100
            self.result = process_command_neo(['adb', 'reboot'], line_handler=self.async_line_update)
            self.async_line_update("OK\nCherry rebooting...", "highlight")
        else:
            self.progress_bar['value'] = 0
            self.async_line_update("Flash failed.", "highlight")

        # If requested, wait for the device to wake before proceeding
        self.wait_for_device_wakeup()
