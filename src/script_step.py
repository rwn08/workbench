"""
Classes for defining test script steps (see AsyncScript)
"""
import abc
import time
from abc import abstractmethod
from functools import partial
from json import loads

import json_utils
from state_observer import StateObserver
from glass_commands import generate_curl_rpc
from glass_vnc import GlassVnc
from process_utils import Result
from llama_device import LlamaDevice
from time_range import parse_duration
from worker_thread import WorkerThread


class ScriptStep(StateObserver, abc.ABC):
    """
    Abstract base class for a single step of a script
    """

    def __init__(self, *, name=None, delay_ms=0, wait_ms=200, retries=0, confirm_fn=None, label=None, line_handler=None):
        """
        TODO: Add timeout option
        @param delay_ms: Pre-delay before the command
        @param wait_ms: Post-delay after the command
        @param retries: TODO: NOT IMPLEMENTED
        @param confirm_fn: Function to confirm the Result - takes the step as parameter fn(self)
        """
        self.name = name
        if not name:
            self.name = str(self.__class__)
        self.delay_ms = delay_ms
        self.wait_ms = wait_ms
        self.retries = retries
        self.confirm_fn = confirm_fn
        self.label = label
        self.line_handler = line_handler
        self.parent = None
        self.result = None

        """
        Step validate 
        
        reset
        state (pass/fail/state)
        timeout
        """

    def _play(self) -> Result:
        """
        The internal/private play step (calls sub-class play() implementations)
        @return:
        """
        self.result = None  # If we've looped we may have a previous result

        time.sleep(self.delay_ms / 1000)
        self.result = self.play()
        time.sleep(self.wait_ms / 1000)

        if self.confirm_fn:
            self.confirm_fn(self)

        return self.result

    @abstractmethod
    def play(self) -> Result:
        """
        Sub-classes to implement
        """
        raise RuntimeError("Subclass MUST implement method: play(), " + self.name)

    def success(self) -> bool:
        """
        @return: True on success
        """
        if self.confirm_fn:
            return self.confirm_fn(self.result)
        return self.result.is_success()

    def __str__(self):
        """
        Friendly string version of the step
        """
        return self.name

    def on_state_change(self, key, value, trigger):
        print("State: " + key + " " + value)


class ScriptLabel(ScriptStep):
    """
    No function other than to add a labelled step to the script - so you can jump to it.
    """
    def play(self) -> Result:
        """
        Just returns success
        """
        self.result = Result()
        return self.result


class ScriptCommandAlias(ScriptStep):
    """
    Call a command (glass_commands.py) by its alias.
    """
    def __init__(self, call, **kwargs):
        """
        @param call: str the command alias (see glass_commands.py)
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.call = call

    def play(self) -> Result:
        """
        Runs the command and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama
        self.result = llama.run_glass_command_by_alias(self.call)
        return self.result


class ScriptRdkCommand(ScriptStep):
    """
    Make an RDK call, e.g.
        '{"jsonrpc":"2.0", "id":1, "method":"org.rdk.DeviceBridge.1.getFirmwareUpdateState", "params":{}}'

    """
    def __init__(self, call, **kwargs):
        """
        {"jsonrpc":"2.0", "id":1, "method":"org.rdk.DeviceBridge.1.getFirmwareUpdateState", "params":{}}
        @param call: the rdk json call (without the curl and endpoint wrappers)
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.call = call

    def play(self) -> Result:
        """
        Runs the RDK command and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama
        curl_call = generate_curl_rpc(self.call)
        self.result = llama.post_ssh_command_line_callback(curl_call, line_handler=self.line_handler)
        print(self.result)
        return self.result


class ScriptSshCommand(ScriptStep):
    """
    Runs a shell command over an SSH connection to the Llama.
    """
    def __init__(self, call, **kwargs):
        """
        @param call: The shell command
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.call = call

    def play(self) -> Result:
        """
        Runs the command over SSH and returns the Result object.
        """
        llama: LlamaDevice = self.parent.llama
        self.result = llama.post_ssh_command_line_callback(self.call, line_handler=self.line_handler)
        return self.result


class ScriptLaunchApp(ScriptSshCommand):
    """
    Uses AS to launch an app by id (e.g. "pointer.cherry.team.nex.luminous")
    """

    def __init__(self, appid, **kwargs):
        """

        @param appid: The Llama appid, e.g. pointer.cherry.team.nex.luminous
        @param kwargs:
        """
        # Literal ssh shell call is:
        # 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=pointer.cherry.team.nex.luminous 2>/dev/null'
        call = 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=pointer.cherry.team.nex.luminous 2>/dev/null'.replace(
            "<appid>", appid)
        super().__init__(call, **kwargs)


class ScriptKey(ScriptStep):
    """
    Sends a named key to the Llama.
    """
    def __init__(self, key_name, wait_ms=200, **kwargs):
        """

        @param key_name: "SELECT", "BACK", "DOWN", "1", "HOME"... See glass_vnc.py key_map
        @param wait_ms:
        @param kwargs:
        """
        super().__init__(wait_ms=wait_ms, **kwargs)
        self.key_name = key_name
        self.name = "Key: " + key_name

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


class ScriptWorker(ScriptStep):
    """
    Runs a worker thread and waits for it to complete.

    If this Step is inside a Loop in your script, you will need to use the
    'factory' parameter.

    'worker' - an instance of a WorkerThread - fine if your step will run only once.
    'factory' - a 'partial' to make a WorkerThread which will be constructed EACH time that step is needed.

    worker=AsynchMyWorker(param1, param2)               <--- Okay to run once - it creates an object
    factory=partial(AsynchMyWorker, param1, param2)     <--- Okay to run in a loop - it stores the means to make an object (cls, p1, p2...)
    """

    def __init__(self, *, worker: WorkerThread or None = None, factory: partial or None = None, **kwargs):
        """
        @param worker: [Optional] An instance of a WorkerThread. NOTE: Can ONLY run once - if you're looping see 'factory'.
        @param factory: [Optional] A partial to create a WorkerThread. This can run in a loop.
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.worker = worker
        self.factory = factory

    def play(self) -> Result:
        """
        Runs the script (thread), waits for it to complete and returns the Result object.

        """
        self.result = Result()

        if self.factory:
            self.worker = self.factory()

        self.worker.start()

        while self.worker.is_running():
            print("ScriptWorker - waiting...")
            time.sleep(1)

        # TODO: Check if we need to update the Result object.

        return self.result


class ScriptLoop(ScriptStep):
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
        self.count = count

    def play(self) -> Result:
        """
        Jumps (changes the script's PC for the appropriate jump).
        If the label is NOT found then it fails.
        """
        script = self.parent
        if self.count != 0:
            self.result = Result.from_bool(script.jump_to_labelled_step(self.dest_label))
        if self.count > 0:
            self.count -= 1
            print("Loop count = " + str(self.count))

        if not self.result:
            self.result = Result()

        return self.result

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

class ScriptCheckJsonResult(ScriptStep):
    """
    test
        =
        not or !=
        absent or ?
        <
        >
    """
    def __init__(self, *, find_step_label, json_path, value=None, test="=", **kwargs):
        """
        @param kwargs:
        """
        super().__init__(**kwargs)
        self.find_step_label = find_step_label
        self.json_path = json_path
        self.value = value
        self.test = test

    def play(self) -> Result:
        """
        Runs the command over SSH and returns the Result object.
        """
        script = self.parent
        self.result = Result()
        step, i = script.find_labelled_step_and_pc(self.find_step_label)
        if step and step.result:
            text = step.result.get_text()
            try:
                json = loads(text)
                node = json_utils.get_json_node(json, self.json_path)
                if node:
                    if self.test == "=":
                        if node != self.value:
                            self.result.set_error(text="Node not expected value. Expected: " + str(self.value) + ", actual: " + str(node))
                    elif self.test == "not" or self.test == "!=":
                        if node == self.value:
                            self.result.set_error(text="Node equal to failure value: " + str(node))
                    elif self.test == "<":
                        if node >= self.value:
                            self.result.set_error(text="Node > than failure value of: " + str(self.value) + ", actual: " + str(node))
                    elif self.test == ">":
                        if node <= self.value:
                            self.result.set_error(text="Node < than failure value of: " + str(self.value) + ", actual: " + str(node))
                    elif self.test == "absent" or self.test == "!?":
                        self.result.set_error(text="Node found - expected to be absent: " + str(node))
                else:
                    if self.test == "any" or self.test == "?":
                        self.result.set_error(text="Node not found")
            except:
                self.result.set_error(text="Result not json")

        return self.result
