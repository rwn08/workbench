import os

import string_utils
from oo_utils import delegate_prototype_check
from src import process_command_neo
from worker_thread import WorkerThread


class AsyncFlashLlama(WorkerThread):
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