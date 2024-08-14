from json import loads
from time import sleep

import json_utils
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
            if self.wait_for_device in ["both", "glass", "llama", "live", "cherry"]:
                self.wait_for_llama_wakeup()
                if self.is_abandoned():
                    return

            if self.wait_for_device in ["both", "live", "cherry"]:
                self.wait_for_cherry_wakeup()
                if self.is_abandoned():
                    return

            self.progress_bar['value'] = 100

        return

    def wait_for_llama_wakeup(self):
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

    def wait_for_cherry_wakeup(self):
        # Keep monitoring bridge deviceMAC to check when the Cherry comes back up (connects to Glass).
        done = False
        while not done:
            self.result = self.llama.run_glass_command_by_alias("deviceMAC", callback_ssh_timeout=False)
            if self.is_abandoned():
                return
            if self.result.is_error():
                # The request failed (timeout OR AS didn't respond)
                self.async_line_update("Timeout", 'highlight')
                sleep(2)
            else:
                # The request "succeeded" (we got a response from AS), BUT that could be AS reporting a further error.
                json_text = self.result.get_text()
                done = self.is_deviceMac_populated(json_text)
                sleep(1)


    def is_deviceMac_populated(self, json_text):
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

        @param json_text:
        @return: True if there is a JSON response with NO error.
        """
        json = loads(json_text)
        result = False
        mac = json_utils.get_json_node(json, ["result", "deviceMAC"])
        if mac is not None:
            result = True

        return result
