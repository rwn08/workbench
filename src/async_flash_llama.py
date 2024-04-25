import os

import string_utils
from flash_worker import FlashWorker
from oo_utils import delegate_prototype_check
from src import process_command_neo
from worker_thread import WorkerThread


class AsyncFlashLlama(FlashWorker):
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
        self.async_line_update("Glass image upload: " + self.image_name + '\n')
        self.async_line_update("This can take a few minutes, please wait...\n", 'highlight')

        success = True  # Assume operation is working
        message = "OK"
        result = self.llama.scp_upload(self.image_path, "/tmp", line_handler=self.async_line_update)

        # Failing output:
        # debug1: connect to address 192.168.0.211 port 10022: Operation timed out
        # ssh: connect to host 192.168.0.211 port 10022: Operation timed out
        # scp: Connection closed
        if result.get_text().find("Operation timed out") != -1:
            success = False
            message = "Upload failed, operation timed out"

        if success:
            # FlashApp /tmp $LLAMA_IMAGE
            self.async_line_update("Glass flashing...\n", 'highlight')
            result = self.llama.post_ssh_command_line_callback('FlashApp /tmp ' + self.image_name,
                                                               line_handler=self.async_line_update)
            if result.get_text().find("Image flashing completed successfully") == -1:
                success = False
                message = "Flash failed."

        if success:
            self.progress_bar['value'] = 100
            self.async_line_update("Glass rebooting...", "highlight")
            result = self.llama.restart()
        else:
            self.progress_bar['value'] = 0
            self.async_line_update(message)