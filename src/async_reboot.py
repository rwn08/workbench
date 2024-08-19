from time import sleep

from flash_worker import FlashWorker


class AsyncReboot(FlashWorker):
    """
    A thread to reboot (and wait for re-awake)

    """

    def __init__(self, device: str = "glass", wait_for_device: str = "glass", **kwargs):
        super().__init__(**kwargs)
        self.device = device.lower()
        self.wait_for_device = wait_for_device

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        self.clear_output_window()
        self.async_line_update("AsyncReboot: " + self.device + '\n')

        #  Reboot the Chery first (if it's been requested)
        if self.device in ["both", "live", "cherry"]:
            print("Rebooting... live")
            self.result = self.llama.run_glass_command_by_alias("RebootCherry", callback_ssh_timeout=False)
            self.progress_bar['value'] = 10
            if self.result.is_error():
                return
            sleep(2)

        if self.device in ["both", "glass", "llama"]:
            print("Rebooting... glass")
            self.result = self.llama.run_glass_command_by_alias("LlamaRestart", callback_ssh_timeout=False)
            self.progress_bar['value'] = 10
            if self.result.is_error():
                return
            sleep(2)

        if self.result.is_success():
            self.wait_for_device_wakeup()
            if self.is_abandoned():
                return

            self.progress_bar['value'] = 100

        return
