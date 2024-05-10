import io
import os.path
from json import loads
from time import sleep

import string_utils
from flash_worker import FlashWorker
from src import get_project_root, process_command_neo


class AsyncReboot(FlashWorker):
    """
    A thread to reboot (and wait for re-awake)

    """

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        print("Thread working")

        self.clear_output_window()
        self.async_line_update("Rebooting: " + self.image_name + '\n')

        """
        """

        success = True  # Assume operation is working
        message = "OK"

        print("Rebooting...")

        # result = self.llama.ensure_adb_connected()

        result = self.llama.run_glass_command_by_alias("LlamaRestart")
        self.progress_bar['value'] = 10
        sleep(2)

        done = False
        while not done:
            result = self.llama.run_glass_command_by_alias("ASBootstate")
            if self.is_abandoned():
                return
            if result.is_error():
                # The request failed (timeout OR AS didn't respond)
                self.async_line_update("Timeout", 'highlight')
                sleep(2)
            else:
                # The request "succeeded" (we got a response from AS), BUT that could be AS reporting a further error.
                json_text = result.get_text()
                done = not self.is_AS_error_code(json_text)
                sleep(1)

        self.progress_bar['value'] = 100

        return

    def is_AS_error_code(self, json_text):
        """
        {
           "developerMessage" : "An URL which did not translate into an AS call was received. The URL was GET 9001/as/system/bootstate",
           "errorCode" : 101,
           "userMessage" : "Invalid URL"
        }
        @param json_text:
        @return:
        """
        json = loads(json_text)
        result = False
        code = json.get("errorCode")
        if code is not None:
            result = True

        return result
