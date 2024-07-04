from abc import ABC

from async_script import AsyncScript
from flash_worker import WorkerTextIODelegate


class ScriptFramework(ABC):
    def __init__(self, llama):
        self.llama = llama
        self.script = None
        self.io_delegate = None
        self.setup()

    def setup(self):
        self.io_delegate = WorkerTextIODelegate()  # To output to console
        self.script = AsyncScript(llama=self.llama, io_delegate=self.io_delegate)

    def run(self):
        # This runs the script - it runs in its own thread
        self.script.start()
