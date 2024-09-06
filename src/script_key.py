from glass_vnc import GlassVnc
from script_step import ScriptStep
from process_utils import Result
from ui.property_sheet import IDescribableProperties, PropertyDescriptor, PropertyDescriptorTable


class ScriptKey(ScriptStep, IDescribableProperties):
    """
    Sends a named key to the Llama.
    """

    def __init__(self, key_name="HOME", wait_ms=200, **kwargs):
        """

        @param key_name: "SELECT", "BACK", "DOWN", "1", "HOME"... See glass_vnc.py key_map
        @param wait_ms:
        @param kwargs:
        """
        super().__init__(wait_ms=wait_ms, **kwargs)
        self.key_name = key_name

        if not self.name:
            self.name = "Key: " + key_name + " "

    def to_value(self):
        return f"{self.key_name}"

    def play(self) -> Result:
        """
        Sends the key via VNC and returns an appropriate Result object.
        """
        self.result = Result()
        result = self.result
        try:
            llama = self.parent.llama
            glass_vnc = GlassVnc(llama.ip, timeout=3.0)
            glass_vnc.send_key(self.key_name)
        except TimeoutError:
            result.set_error(text="Timeout")
        except OSError:
            result.set_error(text="OSError")
        return result

    @staticmethod
    def serialise_dict():
        """
        Returns a dictionary of attributes with the (constructor) default attributes.
        @return:
        """
        # We want the name to head the list, but we over-write the default delay - so 2 updates.
        result = {"key_name": ""}
        result.update(ScriptStep.serialise_dict())
        result.update({
            "wait_ms": 200
        })
        return result

    def is_valid(self):
        if self.key_name:
            return True
        return False

    @classmethod
    def get_key_options(cls, prop_item):
        return list(GlassVnc.key_map.keys())

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("key_name", style="highlight", force_type=list,
                               options_generator=cls.get_key_options, options_filter=True,
                               tip_text="The name of the key press (SELECT, BECK etc) to send to the device.")
        ]
        property_table.add(cls, props)
        # property_table.update(cls, "x", style="lowlight")
