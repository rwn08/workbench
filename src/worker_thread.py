from enum import Enum
from threading import Thread
from typing import Callable


class WorkerThread(Thread):
    class WorkerState(Enum):
        READY = 0
        RUNNING = 1
        FINISHED = 2

    """
    As a thread, but adding the option to 'abandon'. This is a 'cooperative' way of asking the thread to stop. 
    It does NOT force the thread to stop. The thread must poll for 'abandonment' and stop if possible.
    
    Subclasses MUST implement work()
    """
    def __init__(self, daemon=True,
                 on_progress: Callable[["WorkerThread", int], None] = None,
                 on_finished: Callable[["WorkerThread"], None] = None,
                 **kwargs):
        super().__init__(daemon=daemon, **kwargs)

        self.on_progress = on_progress
        self.on_finished = on_finished
        self.state = WorkerThread.WorkerState.READY
        self.abandoned = False

    def run(self):
        if not self.abandoned:
            self.state = WorkerThread.WorkerState.RUNNING
            self.work()
            self.state = WorkerThread.WorkerState.FINISHED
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
        return not (self.is_abandoned() or self.state == WorkerThread.WorkerState.FINISHED)

    def update_progress(self, percent: int):
        if self.on_progress:
            self.on_progress(self, percent)

    def _update_finished(self):
        if self.on_finished:
            self.on_finished(self)

    def __str__(self):
        if self.state == WorkerThread.WorkerState.READY:
            return "Ready"
        if self.state == WorkerThread.WorkerState.RUNNING:
            return "Running"
        if self.state == WorkerThread.WorkerState.FINISHED:
            if self.abandoned:
                return "Finished (abandoned)"
            else:
                return "Finished (completed)"
