import datetime
import os
from json import loads
from time import sleep

import json_utils
from process_utils import Result
from dict_serialisable import DictSerialisable
from oo_utils import delegate_prototype_check
from llama_device import LlamaDevice
from timeout_delegate import ITimeoutDelegate
from worker_thread import WorkerThread, ReusableWorker


class FlashWorker(ReusableWorker, DictSerialisable):
    """
    An extension of the (generic) WorkerThread which reports progress, mainly for device flash updates.

    MUST be subclassed with implementation of work()

    TODO: Rename "DeviceWorker" and implement a FlashWorker sub-class with the paths in it.
    """

    def __init__(self, llama=None, image_dir="", image_name="", io_delegate=None, **kwargs):
        super().__init__(**kwargs)

        self.llama: LlamaDevice = llama
        self.image_dir = image_dir
        self.image_name = image_name
        self.wait_for_device = ""  # To flag functions that need will wait for "glass" or "live" or "both" to wake/reboot
        self.timeout_delegate = None  # type: ITimeoutDelegate | None # Delegate to check for timeout

        # Wire-in the io_delegate, mapping local attributes to the delegate.
        self.io_delegate = io_delegate
        self.progress_bar = {}  # Default empty dict - the UI Progressbar is updated by ['value'], so we can use a dict to stub it.

        if io_delegate:
            delegate_prototype_check(io_delegate,
                                     methods=["clear_output_window", "async_line_update"],
                                     attributes=["progress_bar"], require=True)
            self.progress_bar = io_delegate.progress_bar

        self.image_path = os.path.join(image_dir, image_name)

        print(self.image_path)

        if not self.llama:
            print("Binding to default llama instance")
            self.llama = LlamaDevice.default()

    def set_timeout_delegate(self, delegate):
        self.timeout_delegate = delegate

    def async_line_update(self, text, *args):
        if self.io_delegate:
            self.io_delegate.async_line_update(text, *args)

    def clear_output_window(self):
        if self.io_delegate:
            self.io_delegate.clear_output_window()

    def set_wait_for_wake_device(self, device):
        self.wait_for_device = device

    def wait_for_device_wakeup(self):
        """
        Waits (as determined by wait_for_device) for llama and then cherry wake-up.
        @return:
        """
        if self.wait_for_device in ["both", "glass", "llama", "live", "cherry"]:
            self.wait_for_llama_wakeup()
            if self.is_abandoned():
                return

        if self.wait_for_device in ["both", "live", "cherry"]:
            self.wait_for_cherry_wakeup()
            if self.is_abandoned():
                return

    def test_is_cherry_awake(self, is_llama_awake=None) -> bool:
        """
        Tests if the Cherry is awake by calling ASBootstate.
        Side-effect self.result is populated to the full text of any error can be bubbled-up.
        @return: True if awake
        """
        result = False

        if is_llama_awake is None:
            is_llama_awake = self.test_is_llama_awake()

        if is_llama_awake is not True:
            print(" is Cherry awake found Llama asleep - so quitting")
            return result

        self.result = self.llama.run_glass_command_by_alias("deviceMAC", callback_ssh_timeout=False)
        if self.result.is_error():
            # The request failed (timeout OR AS didn't respond)
            self.async_line_update("Timeout", 'highlight')
        else:
            # The request "succeeded" (we got a response from AS), BUT that could be AS reporting a further error.
            json_text = self.result.get_text()
            result = self.is_deviceMac_populated(json_text)

        print(" is Cherry awake = " + str(result))

        return result

    def test_is_llama_awake(self) -> bool:
        """
        Tests if the Llama is awake by calling ASBootstate.
        Side-effect self.result is populated to the full text of any error can be bubbled-up.
        @return: True if awake
        """
        result = False
        self.result = self.llama.run_glass_command_by_alias("ASBootstate", callback_ssh_timeout=False)
        if self.result.is_error():
            # The request failed (timeout OR AS didn't respond)
            self.async_line_update("Timeout", 'highlight')
        else:
            # The request "succeeded" (we got a response from AS), BUT that could be AS reporting a further error.
            json_text = self.result.get_text()
            result = not self.is_AS_error_code(json_text)

        print(" is Llama awake = " + str(result))
        return result

    def wait_for_llama_wakeup_DEPRECATED(self):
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

    def wait_for_llama_wakeup(self):
        # Keep monitoring AS bootstate to check when the Glass comes back up.
        done = False
        while not done:
            done = self.test_is_llama_awake()
            if self.is_abandoned():
                return
            if self.timeout_delegate and self.timeout_delegate.check_timeout():
                self.async_line_update(f"Timeout waiting for Llama to wake", 'highlight')
                return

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
            if self.timeout_delegate and self.timeout_delegate.check_timeout():
                self.async_line_update(f"Timeout waiting for Cherry to wake", 'highlight')
                inner_result = self.result
                inner_text = ""
                if inner_result:
                    inner_text = inner_result.get_text()
                self.result = Result(error_num=Result.ErrorNum.TIMEOUT,
                                     text="Timeout waiting for Cherry to wake. Last request response:\n" + inner_text)
                self.result.set_inner_result(inner_result)
                return
            if self.result.is_error():
                # The request failed (timeout OR AS didn't respond)
                self.async_line_update("Timeout", 'highlight')
                sleep(2)
            else:
                # The request "succeeded" (we got a response from AS), BUT that could be AS reporting a further error.
                json_text = self.result.get_text()
                done = self.is_deviceMac_populated(json_text)
                if not done:
                    print(f"Cherry not awake yet: {json_text}")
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

    @staticmethod
    def serialise_dict():
        result = WorkerThread.serialise_dict()
        result.update({
            "image_dir": "",
            "image_name": ""
        })
        return result


class WorkerTextIODelegate:
    """
    A text-only IOWorker Delegate for when you wish to run a worker with NO GUI, but you DO want feedback.
    """

    def __init__(self):
        self.progress_bar = {}

    def clear_output_window(self):
        ...

    def async_line_update(self, text, *args):
        print(text)


class WorkerNullIODelegate(WorkerTextIODelegate):
    """
    A 'silent' IOWorker Delegate for when you wish to run a worker with NO GUI, and you DON'T want feedback.
    """

    def async_line_update(self, text, *args):
        ...


class AsyncWorkerTest(FlashWorker):
    """
    A test worker to dummy into scripts to test (notably looping) when script re-init (called work twice) is an exception
    """

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        print("Thread working - AsyncWorkerTest")
        if not self.image_name:
            self.image_name = "Test"

        self.clear_output_window()
        self.async_line_update("Worker1:  " + self.image_name + "\n")
        sleep(2)
        self.async_line_update("Worker2:  " + self.image_name + "\n")
        sleep(2)
        self.async_line_update("Worker3:  " + self.image_name + "\n")
