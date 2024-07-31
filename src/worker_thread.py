from enum import Enum
from threading import Thread
from typing import Callable

from dict_serialisable import DictSerialisable


class WorkerState(Enum):
    READY = 0
    RUNNING = 1
    FINISHED = 2

class WorkerDriverThread(Thread):
    def __init__(self, worker, daemon=True, **kwargs):
        super().__init__(daemon=daemon, **kwargs)
        self.worker = worker

    def run(self):
        self.worker.run()

class WorkerThread(DictSerialisable):

    """
    As a thread, but adding the option to 'abandon'. This is a 'cooperative' way of asking the thread to stop. 
    It does NOT force the thread to stop. The thread must poll for 'abandonment' and stop if possible.
    
    Subclasses MUST implement work()
    """

    def __init__(self, daemon=True,
                 on_progress: Callable[["WorkerThread", int], None] = None,
                 on_finished: Callable[["WorkerThread"], None] = None,
                 name=None,
                 **kwargs):
        # super().__init__(daemon=daemon, **kwargs)

        if name is None:
            name = "No name"
        self.on_progress = on_progress
        self.on_finished = on_finished
        self.name = name
        self.state = WorkerState.READY
        self.abandoned = False

        # Keep the thread settings for the Thread creation
        self.daemon = daemon
        self.kwargs = kwargs
        self.thread: Thread or None = None

    def create_thread(self):
        print("Create thread: " + self.name)
        if self.thread:
            print("...Previous thread")
        self.thread = WorkerDriverThread(self, daemon=self.daemon, **self.kwargs)

    def start(self):
        print("start: " + self.name)
        self.create_thread()
        self.thread.start()

    def run(self):
        if not self.thread:
            self.create_thread()

        print("Run: " + self.name)
        if not self.abandoned:
            self.state = WorkerState.RUNNING
            self.work()
            self.state = WorkerState.FINISHED
            self._update_finished()

    def work(self):
        """
        MUST implement - does the actual work.
        @return: None - you may test for is_abandoned and return for clean exit (state changes and on_finished callback).
        """
        raise NotImplementedError("work() method needs implementing")

    def abandon(self, *, disable_progress: bool = False):
        print("Thread abandoned")
        self.abandoned = True
        if disable_progress:
            self.on_progress = None

    def is_abandoned(self) -> bool:
        return self.abandoned

    def is_running(self) -> bool:
        """
        Neither finished NOR abandoned
        @return:
        """
        return not (self.is_abandoned() or self.state == WorkerState.FINISHED)

    def update_progress(self, percent: int):
        if self.on_progress:
            self.on_progress(self, percent)

    def _update_finished(self):
        if self.on_finished:
            self.on_finished(self)

    def get_state_description(self):
        if self.state == WorkerState.READY:
            return "Ready"
        if self.state == WorkerState.RUNNING:
            return "Running"
        if self.state == WorkerState.FINISHED:
            if self.abandoned:
                return "Finished (abandoned)"
            else:
                return "Finished (completed)"

    def __str__(self):
        name = self.name
        return name + ": " + self.get_state_description()

    @staticmethod
    def serialise_dict():
        return {
            "name": "No name"
        }