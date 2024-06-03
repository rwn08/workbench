import time

from glass_commands import generate_curl_rpc
from glass_vnc import GlassVnc
from src import Result, LlamaDevice
from worker_thread import WorkerThread


class ScriptStep:
    """
    Abstract base class for a single step of a script
    """
    def __init__(self, *, delay_ms=0, wait_ms=200, retries=0, confirm_fn=None):
        """

        @param delay_ms: Pre-delay before the command
        @param wait_ms: Post-delay after the command
        @param retries:
        @param confirm_fn:
        """
        self.name = str(self.__class__)
        self.delay_ms = delay_ms
        self.wait_ms = wait_ms
        self.retries = retries
        self.confirm_fn = confirm_fn
        self.parent = None
        self.result = None

    def _play(self) -> Result:
        """

        @return:
        """
        time.sleep(self.delay_ms / 1000)
        self.result = self.play()
        time.sleep(self.wait_ms / 1000)
        return self.result

    def play(self) -> Result:
        """
        Sub-classes to implement
        """
        raise RuntimeError("Subclass MUST implement method: play(), " + self.name)

    def success(self) -> bool:
        """
        @return: True on  success
        """
        if self.confirm_fn:
            return self.confirm_fn(self.result)
        return self.result.is_success()

    def __str__(self):
        return self.name

class ScriptCommandAlias(ScriptStep):
    def __init__(self, call, **kwargs):
        super().__init__(**kwargs)
        self.call = call

    def play(self) -> Result:
        llama: LlamaDevice = self.parent.llama
        self.result = llama.run_glass_command_by_alias(self.call)
        return self.result


class ScriptRdkCommand(ScriptStep):
    # FIXME: Untested
    def __init__(self, call, **kwargs):
        super().__init__(**kwargs)
        self.call = call

    def play(self) -> Result:
        llama: LlamaDevice = self.parent.llama
        curl_call = generate_curl_rpc(self.call)
        self.result = llama.post_ssh_command_line_callback(curl_call)
        return self.result

class ScriptSshCommand(ScriptStep):
    def __init__(self, call, **kwargs):
        super().__init__(**kwargs)
        self.call = call

    def play(self) -> Result:
        llama: LlamaDevice = self.parent.llama
        self.result = llama.post_ssh_command_line_callback(self.call)
        return self.result


class ScriptLaunchApp(ScriptSshCommand):
    """
    Uses AS to launch an app by id (e.g. "pointer.cherry.team.nex.luminous")
    """
    def __init__(self, appid, **kwargs):
        # Literal ssh shell call is:
        # 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=pointer.cherry.team.nex.luminous 2>/dev/null'
        call = 'curl -d "" http://127.0.0.1:9001/as/apps/action/launch?appId=pointer.cherry.team.nex.luminous 2>/dev/null'.replace("<appid>", appid)
        super().__init__(call, **kwargs)


class ScriptKey(ScriptStep):
    def __init__(self, key_name, delay_ms=200, **kwargs):
        super().__init__(delay_ms=delay_ms, **kwargs)
        self.key_name = key_name
        self.name = "Key: " + key_name

    def play(self) -> Result:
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
    """
    def __init__(self, worker, **kwargs):
        super().__init__(**kwargs)
        self.worker: WorkerThread = worker

    def play(self) -> Result:
        self.result = Result()
        result = self.result

        self.worker.start()

        while self.worker.is_running():
            print("Waiting...")
            time.sleep(1)

        return self.result

