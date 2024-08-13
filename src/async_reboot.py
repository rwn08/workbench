from json import loads
from time import sleep

from flash_worker import FlashWorker


class AsyncReboot(FlashWorker):
    """
    A thread to reboot (and wait for re-awake)

    """

    def __init__(self, device: str = "glass", **kwargs):
        super().__init__(**kwargs)
        self.device = device.lower()

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        self.clear_output_window()
        self.async_line_update("AsyncReboot: " + self.device + '\n')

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
            # Keep monitoring AS bootstate to check when the Glass comes back up.
            done = False
            while not done:
                self.result = self.llama.run_glass_command_by_alias("ASBootstate", callback_ssh_timeout=False)
                if self.is_abandoned():
                    return
                if self.result.is_error():
                    # The request failed (timeout OR AS didn't respond)
                    self.async_line_update("Timeout", 'highlight')
                    sleep(2)
                else:
                    # The request "succeeded" (we got a response from AS), BUT that could be AS reporting a further error.
                    json_text = self.result.get_text()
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
        @return: True if there is a JSON response with NO error.
        """
        json = loads(json_text)
        result = False
        code = json.get("errorCode")
        if code is not None:
            result = True

        return result


"""
For Cherry reboot...

DeviceMac (bridge call for Cherry) 
{
    "jsonrpc": "2.0",
    "id": 531,
    "error": {
        "code": 1,
        "message": "ERROR_GENERAL"
    }
}

Success
{
    "jsonrpc": "2.0",
    "id": 531,
    "result": {
        "success": True,
        "deviceMAC": "D4:52:EE:FF:E5:6D"
    }
}

"""