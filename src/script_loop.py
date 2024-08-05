from script_step import ScriptStep
from process_utils import Result
from ui.property_sheet import IDescribableProperties, PropertyDescriptorTable, PropertyDescriptor, PropertyItem


class ScriptLoop(ScriptStep, IDescribableProperties):
    """
    A script step to deal with looping.
    Jumps to the first script step it finds with a 'label' matching the 'dest_label' parameter.
    """

    def __init__(self, count=-1, dest_label="", **kwargs):
        """

        @param count: The remaining iterations. -1 = infinite loop.
        @param dest_label: The label of the script step to jump to
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.dest_label = dest_label
        self.name = "Jump to: " + dest_label
        self.count = count          # The number of times to loop (doesn't change). Needed to reset the script.
        self.runtime_count = count  # The number of times left (on this run) to loop.

    def reset(self):
        super().reset()
        self.runtime_count = self.count

    def play(self) -> Result:
        """
        Jumps (changes the script's PC for the appropriate jump).
        If the label is NOT found then it fails.
        """
        script = self.parent
        if self.runtime_count != 0:
            self.result = Result.from_bool(script.jump_to_labelled_step(self.dest_label))
        if self.runtime_count > 0:
            self.runtime_count -= 1
            print("Loop count = " + str(self.runtime_count))

        if not self.result:
            self.result = Result()

        return self.result

    @staticmethod
    def serialise_dict():
        result = {
            "count": -1,
            "dest_label": ""
        }
        result.update(ScriptStep.serialise_dict())
        return result

    def is_valid(self):
        if self.dest_label:
            return True
        return False

    destination_label_generator = None

    @classmethod
    def generate_dest_labels(cls, prop_item: PropertyItem):
        result = ["Empty"]

        if cls.destination_label_generator:
            result = cls.destination_label_generator()

        return result

    @classmethod
    def describe_properties(cls, property_table: PropertyDescriptorTable):
        super().describe_properties(property_table)
        props = [
            PropertyDescriptor("dest_label", style="highlight", force_type=list,
                               options_generator=cls.generate_dest_labels),
            PropertyDescriptor("count", style="highlight")
        ]
        property_table.add(cls, props)

class ScriptWait(ScriptStep):
    """
    A minimal (always succeeds) play() implementation, so you can introduce a pause.
        Use wait_ms= for the wait time.
    """

    # FIXME: Create unit tests - could use a string internal descriptor to make a more readable time interval
    #   For now use the default constructor and wait_ms.

    # def __init__(self, wait_str=None, **kwargs):
    #     """
    #     @param wait_str:
    #     """
    #     real_wait_ms = 0
    #     if "wait_ms" in kwargs.keys():
    #         real_wait_ms = kwargs.get("wait_ms")
    #
    #     if wait_str:
    #         wait_dur = parse_duration(wait_str)
    #         real_wait_ms = int(wait_dur.total_seconds() * 1000)
    #
    #     super().__init__(wait_ms=real_wait_ms, **kwargs)

    def play(self) -> Result:
        self.result = Result()
        print("Waiting(ms): " + str(self.wait_ms))
        return self.result
