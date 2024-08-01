import time
from functools import partial

from script_step import ScriptStep
from process_utils import Result
from worker_thread import WorkerThread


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

    @staticmethod
    def serialise_dict():
        result = ScriptStep.serialise_dict()
        result.update({})
        return result
