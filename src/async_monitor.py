from json import loads
from time import sleep

from flash_worker import FlashWorker


class AsyncMonitor(FlashWorker):
    """
    A thread to monitor a log file
    """

    def handle_line(self, text):
        print(text)

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        self.clear_output_window()
        self.async_line_update("Monitoring: " + self.image_name + '\n')

        print("Monitoring...")

        # This won't terminate...?!
        result = self.llama.post_ssh_command_line_callback("tail -f /opt/logs/sky-messages.log", self.handle_line)

        #
        done = False
        while not done:
            # result = self.llama.run_glass_command_by_alias("ASBootstate")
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

