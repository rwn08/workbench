from json import loads
from time import sleep

# https://stackoverflow.com/questions/714063/importing-modules-from-parent-folder/50194143#50194143
import sys

sys.path.insert(0, '..')
sys.path.insert(0, '../..')

from flash_worker import FlashWorker, WorkerNullIODelegate
from script_step import ScriptStep
from process_utils import Result


class AsyncScript(FlashWorker):
    """
    A thread to work through a script (set of ScriptSteps)
    """
    NO_JUMP = -1

    def __init__(self, llama=None, io_delegate=None, **kwargs):
        if not io_delegate:
            io_delegate = WorkerNullIODelegate()
        super().__init__(llama=llama, io_delegate=io_delegate, **kwargs)
        self.steps: [ScriptStep] = []

        # The 'script' is a program, steps have access to the program and can affect data and flow.
        self.pc = 0  # index of current step (program_counter)
        self.jump_to_step = AsyncScript.NO_JUMP  # index of next step (if you wish to force a jump). -1 == no jump.
        self.data = {}  # common data/state
        self.step_count = 0  # Total steps executed (for stats)

        self.on_pre_step_callback = None  # Called just before the step is processed - updates UI
        self.on_step_result_callback = None  # Called at the end of the step when the result is known

        self.on_validator_callback = None
        self.on_validator_reset_callback = None

        self.reporting_options_delegate = None  # Delegate to handle reporting options (needs get_reporting_options)

    def add_step(self, step: ScriptStep) -> ScriptStep:
        """
        Adds a step to the script. The step is returned.
        @param step:
        @return: the step - so you can add and assign in a single step. step = script.add(YourStep())
        """
        step.parent = self
        self.steps.append(step)
        return step

    def find_labelled_step_and_pc(self, label):
        """

        @param label:
        @return: Step, pc: int : (None, -1)=Failure
        """
        result = None
        i = 0
        for step in self.steps:
            if step.label == label:
                result = step
                break
            i += 1

        if not result:
            i = -1

        return result, i

    def jump_to_labelled_step(self, label) -> bool:
        """
        Could this return a Result()?
        @param label:
        @return: bool (True if jumped)
        """
        dest_step, i = self.find_labelled_step_and_pc(label)

        if dest_step:
            self.jump_to_step = i
            return True

        print("jump_to_labelled_step: label NOT found in script: " + label)
        return False

    def reset(self):
        self.result = None
        self.step_count = 0
        self.pc = 0  # index of current step (program_counter)
        self.jump_to_step = AsyncScript.NO_JUMP  # index of next step (if you wish to force a jump). -1 == no jump.
        self.data.clear()  # common data/state
        for step in self.steps:  # type: ScriptStep
            step.reset()

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.

        All code paths should update self.result before returning.
        """
        self.clear_output_window()
        self.async_line_update("Working...")
        print("Work AsyncScript:" + self.name)

        self.pc = 0  # Step index

        total_steps = len(self.steps)  # if we didn't treat this like a const this could easily become a Turning machine

        # Keep monitoring AS bootstate to check when the Glass comes back up.
        done = False
        result = None  # Result of the last step

        while not done:

            if self.pc >= total_steps:
                break

            self.step_count += 1
            step = self.steps[self.pc]

            self.jump_to_step = AsyncScript.NO_JUMP

            # result is not (yet) known to be final - it's the result of the step.
            # noinspection PyProtectedMember
            result = step._play()  # Call the base (wrapper) implementation of _play()

            if self.is_abandoned():
                self.result = result
                return

            self.hold_on_pause()

            if self.is_abandoned():
                self.result = result
                return

            if self.on_step_result_callback:
                self.on_step_result_callback(step, result)

            keep_running = False
            if result.is_error():
                # The request failed (timeout OR AS didn't respond)
                self.async_line_update("Error: " + result.get_error_text(), 'highlight')
                self.async_line_update("Step " + str(self.pc + 1) + ": " + str(step) + " - error")
            else:
                # The request "succeeded" (we got a response from AS), BUT that could be AS reporting a further error.
                keep_running = True
                json_text = result.get_text()
                if result.is_json():
                    json = loads(json_text)
                    keep_running = not self.is_json_AS_error_code(json)
                self.async_line_update("Step " + str(self.pc + 1) + ": " + str(step) + " - success")
            if keep_running:
                if self.jump_to_step is not AsyncScript.NO_JUMP:
                    self.pc = self.jump_to_step
                else:
                    self.pc += 1
            else:
                done = True

        self.progress_bar['value'] = 100

        self.result = result

        return

    def on_script_pre_step(self, step):
        # Callback to script observer
        if self.on_pre_step_callback:
            self.on_pre_step_callback(step)
            print("on_step_callback")

    def on_validator(self, validator):
        """
        @param validator:
        """
        if self.on_validator_callback:
            self.on_validator_callback(validator)
        else:
            print("Script: on_validator - No callback!")

    def set_on_validator_callback(self, callback):
        self.on_validator_callback = callback

    def on_validator_reset(self, validator):
        if self.on_validator_reset_callback:
            self.on_validator_reset_callback(validator)
        else:
            print("Script: on_validator_reset - No callback!")

    def set_on_validator_reset_callback(self, callback):
        self.on_validator_reset_callback = callback

    def is_json_AS_error_code(self, json):
        """
        {
           "developerMessage" : "An URL which did not translate into an AS call was received. The URL was GET 9001/as/system/bootstate",
           "errorCode" : 101,
           "userMessage" : "Invalid URL"
        }
        @return: True if there is a JSON response with NO error.
        """
        result = False
        code = json.get("errorCode")
        if code is not None:
            result = True

        return result

    def str_step(self):
        if self.pc < len(self.steps):
            step = self.steps[self.pc]
            return str(step)
        else:
            return "<No step>"

    def summarise_test_result(self):
        """
        @return: str
        """
        text = []

        if self.result:
            text.append(self.result.get_text())
            if self.result.is_error():
                text.append("Error: " + self.result.get_error_text())
                for step in self.steps:
                    text.append(step.to_summary())
        else:
            text.append("No result")

        return "\n".join(text)


"""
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
