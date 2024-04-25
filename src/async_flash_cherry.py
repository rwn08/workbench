import os

import string_utils
from oo_utils import delegate_prototype_check
from src import process_command_neo
from worker_thread import WorkerThread


class AsyncFlashCherry(WorkerThread):
    """
    A thread to flash Cherry
    """

    def __init__(self, llama, image_dir, image_name, io_delegate=None, **kwargs):
        super().__init__(**kwargs)

        self.llama = llama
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

    def async_line_update(self, text, *args):
        if self.io_delegate:
            self.io_delegate.async_line_update(text, *args)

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
        self.async_line_update("Live image upload:  " + self.image_name + "\n")
        self.async_line_update("This can take a few minutes, please wait...\n", 'highlight')

        response = self.llama.ensure_adb_connected()
        if response.is_error():
            self.progress_bar['value'] = 0
            self.async_line_update("Error\n" + response.get_text(), "highlight")
            return

        # 'adb push $CHERRY_IMAGE /mnt/CDL/SKVC11LER_ota.bin'
        result = process_command_neo(['adb', 'push', '-p', self.image_path, "/mnt/CDL/SKVC11LER_ota.bin"],
                                     line_handler=self.async_line_update)

        if result.is_error():
            self.progress_bar['value'] = 0
            self.async_line_update("Image upload failed.", "highlight")
            return

        if self.is_abandoned():
            return

        # 'adb shell "FlashApp"'
        result = process_command_neo(['adb', 'shell', '"FlashApp"'], line_handler=self.async_line_update)
        if result.get_text().find("Successfully updated the OTA Image") != -1:
            self.progress_bar['value'] = 100
            result = process_command_neo(['adb', 'reboot'], line_handler=self.async_line_update)
            self.async_line_update("OK\nCherry rebooting...", "highlight")
        else:
            self.progress_bar['value'] = 0
            self.async_line_update("Flash failed.", "highlight")
