from flash_worker import FlashWorker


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

        # success = True  # Assume operation is working
        message = "OK"
        self.result = self.llama.scp_upload(self.image_path, "/tmp", line_handler=self.async_line_update)

        # Failing output:
        # debug1: connect to address 192.168.0.211 port 10022: Operation timed out
        # ssh: connect to host 192.168.0.211 port 10022: Operation timed out
        # scp: Connection closed
        if self.result.get_text().find("Operation timed out") != -1:
            # success = False
            message = "Upload failed, operation timed out"
            self.result.set_error(error_num=1, text=message)

        if self.result.is_success():
            # FlashApp /tmp $LLAMA_IMAGE
            self.async_line_update("Glass flashing...\n", 'highlight')
            self.result = self.llama.post_ssh_command_line_callback('FlashApp /tmp ' + self.image_name,
                                                                    line_handler=self.async_line_update)
            if self.result.get_text().find("Image flashing completed successfully") == -1:
                # success = False
                message = "Flash failed."
                self.result.set_error(error_num=2, text=message)

        if self.result.is_success():
            self.progress_bar['value'] = 100
            self.async_line_update("Glass rebooting...", "highlight")
            self.result = self.llama.restart()
        else:
            self.progress_bar['value'] = 0
            self.async_line_update(message)

        # If requested, wait for the device to wake before proceeding
        self.wait_for_device_wakeup()
