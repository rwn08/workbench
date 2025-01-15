from time import sleep

from async_flash_cherry import AsyncFlashCherry
from async_flash_llama import AsyncFlashLlama
from async_flash_rcu import AsyncFlashRcu
from async_flash_stem import AsyncFlashStem
from async_reboot import AsyncReboot
from flash_worker import WorkerTextIODelegate
from script_step import ScriptStep
from process_utils import Result
from llama_device import LlamaDevice
from ui.property_sheet import PropertyDescriptorTable, PropertyDescriptor


class ScriptFlash(ScriptStep):
    """
    Reboots the Llama and waits for it to wake.
    """

    # FIXME: Need to have a mode enabling premature stopping during flashing.

    def __init__(self, device="glass", wait_for_device="", folder_path="", filename="", **kwargs):
        """
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.device = device
        self.folder_path = folder_path
        self.filename = filename
        self.wait_for_device = wait_for_device

    def to_value(self):
        return f"{self.filename}"

    def play(self) -> Result:
        """
        Runs the command over SSH and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama

        io_delegate = WorkerTextIODelegate()
        script = None
        if self.device in ["glass", "llama"]:
            script = AsyncFlashLlama(llama=llama, image_dir=self.folder_path, image_name=self.filename,
                                     io_delegate=io_delegate)
        elif self.device in ["live", "cherry"]:
            script = AsyncFlashCherry(llama=llama, image_dir=self.folder_path, image_name=self.filename,
                                      io_delegate=io_delegate)
        elif self.device in ["rcu"]:
            script = AsyncFlashRcu(llama=llama, image_dir=self.folder_path, image_name=self.filename,
                                   io_delegate=io_delegate)
        elif self.device in ["stem"]:
            script = AsyncFlashStem(llama=llama, image_dir=self.folder_path, image_name=self.filename,
                                    io_delegate=io_delegate)
        script.set_wait_for_wake_device(self.wait_for_device)
        script.start()

        while script.is_running():
            print("Waiting...")
            sleep(5)

        self.result = script.result

        return self.result

    @staticmethod
    def serialise_dict():
        result = {"device": "glass", "wait_for_device": "", "folder_path": "", "filename": ""}
        result.update(ScriptStep.serialise_dict())
        return result

    def is_valid(self):
        if not self.device:
            return False
        if not self.folder_path:
            return False
        if not self.filename:
            return False
        return True

    @classmethod
    def get_flash_device_generator(cls, prop_item):
        aliases = ["glass", "live", "stem", "rcu"]
        return aliases

    @classmethod
    def get_wait_for_device_generator(cls, prop_item):
        aliases = ["glass", "live", "both"]
        return aliases

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("device", force_type=list, style="highlight",
                               options_generator=cls.get_flash_device_generator, options_filter=True,
                               tip_text="The device to flash."),
            PropertyDescriptor("wait_for_device", force_type=list, style="highlight",
                               options_generator=cls.get_wait_for_device_generator, options_filter=True,
                               tip_text="The device to wait for reboot before proceeding to the next script step."),
            PropertyDescriptor("folder_path", style="highlight",
                               tip_text="The local folder in which to find the flash (bin) file."),
            PropertyDescriptor("filename", style="highlight", tip_text="The filename of the flash (bin) file.")
        ]
        property_table.add(cls, props)
