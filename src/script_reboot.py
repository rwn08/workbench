import datetime
from time import sleep

from async_reboot import AsyncReboot
from flash_worker import WorkerTextIODelegate
from script_step import ScriptStep
from process_utils import Result
from llama_device import LlamaDevice
from ui.property_sheet import PropertyDescriptorTable, PropertyDescriptor


class ScriptReboot(ScriptStep):
    """
    Reboots the Llama and waits for it to wake.
    """

    def __init__(self, device="glass", wait_for_device: str = "glass", **kwargs):
        """
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.device = device
        self.wait_for_device = wait_for_device

        # HACK: Device reboot is a slow process, so we need to increase the timeout time.
        if self.timeout < datetime.timedelta(seconds=5):
            self.timeout = datetime.timedelta(seconds=180)

    def to_value(self):
        return f"{self.device}"

    def play(self) -> Result:
        """
        Runs the command over SSH and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama

        io_delegate = WorkerTextIODelegate()
        script = AsyncReboot(llama=llama, device=self.device, wait_for_device=self.wait_for_device,
                             io_delegate=io_delegate)
        script.set_timeout_delegate(self)
        script.start()

        while script.is_running():
            print("Waiting...")
            sleep(5)

        self.result = script.result

        return self.result

    @staticmethod
    def serialise_dict():
        result = {"device": "glass", "wait_for_device": "glass"}
        result.update(ScriptStep.serialise_dict())
        return result

    def is_valid(self):
        if not self.device:
            return False
        return True

    @classmethod
    def get_device_generator(cls, prop_item):
        aliases = ["glass", "live", "both"]
        return aliases

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("device", force_type=list, style="highlight",
                               options_generator=cls.get_device_generator, options_filter=True,
                               tip_text="Which device to reboot."),
            PropertyDescriptor("wait_for_device", force_type=list, style="highlight",
                               options_generator=cls.get_device_generator, options_filter=True,
                               tip_text="The device to wait for reboot before moving onto the next script step.")
        ]
        property_table.add(cls, props)
