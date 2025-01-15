from enum import Enum
from threading import Thread
from time import sleep
from typing import Callable

from dict_serialisable import DictSerialisable
from process_utils import Result
from ui.iobserve import IObservable


class WorkerState(Enum):
    READY = 0
    RUNNING = 1
    PAUSED = 2
    FINISHED = 3


class WorkerDriverThread(Thread):
    """
    This the 'host' thread for the Worker object. When this thread runs it calls the 'run' in the
    """

    def __init__(self, worker, daemon=True, **kwargs):
        super().__init__(daemon=daemon, **kwargs)
        self.worker = worker

    def run(self):
        self.worker.run()


class IWorkable(IObservable, DictSerialisable):
    """
    Provides thread-like behaviour, but adding the option to 'abandon'. This is a 'cooperative' way of asking the
    thread to stop.
    It does NOT force the thread to stop. The thread must poll for 'abandonment' and stop if possible.

    Subclasses MUST implement work()
    """

    def __init__(self, daemon=True, on_progress: Callable[["IWorkable", int], None] = None,
                 on_finished: Callable[["IWorkable"], None] = None, name=None, **kwargs):
        super().__init__()
        print("Workable")
        if name is None:
            name = "No name"
        self.on_progress = on_progress
        self.on_finished = on_finished
        self._name = name
        self.state = WorkerState.READY
        self.abandoned = False
        self.result: Result or None = None  # XXX: Wire this in to the work() method

        # Keep the thread settings for the Thread creation
        self.daemon_setting = daemon
        self.kwargs = kwargs
        self.thread: Thread or None = None

    def prepare_thread(self):
        raise NotImplementedError("prepare_thread() method needs implementing")

    def start(self):
        print("start: " + self._name)
        self.prepare_thread()
        self.set_state(WorkerState.READY)
        self.abandoned = False

        self.thread.start()

    def run(self):
        """
        Called by thread.start() - don't call directly.
        @return:
        """
        if not self.thread:
            print("No thread! " + self._name)

        print("Run: " + self._name)
        if not self.abandoned:
            self.set_state(WorkerState.RUNNING)
            self.work()
            self.set_state(WorkerState.FINISHED)
            self._update_finished()

    def pause(self):
        if self.is_running():
            self.set_state(WorkerState.PAUSED)

    def resume(self):
        if self.is_running():
            self.set_state(WorkerState.RUNNING)

    def is_not_paused(self):
        return self.state is not WorkerState.PAUSED

    def hold_on_pause(self):
        # This doesn't seem reliable... More thread issues
        # Re-read: https://docs.python.org/3/library/threading.html#threading.Condition.wait
        i = 0
        while self.is_not_paused() is False:
            print("Paused " + str(i))
            sleep(0.1)
            i += 1
        print(str(self.state))

    def work(self):
        """
        MUST implement - does the actual work.
        @return: None - you may test for is_abandoned and return for clean exit (state changes and on_finished callback).
        """
        raise NotImplementedError("work() method needs implementing")

    def abandon(self, *, disable_progress: bool = False):
        print("Thread abandoned: " + str(self))
        self.abandoned = True
        # Side effect - we're finished
        self.set_state(WorkerState.FINISHED)
        if disable_progress:
            self.on_progress = None

    def is_abandoned(self) -> bool:
        return self.abandoned

    def is_running(self, require_started=False) -> bool:
        """
        Neither finished NOR abandoned (running OR paused)
        @return:
        """
        if require_started and self.state == WorkerState.READY:
            return False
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
        if self.state == WorkerState.PAUSED:
            return "Paused"
        if self.state == WorkerState.FINISHED:
            if self.abandoned:
                return "Finished (abandoned)"
            else:
                return "Finished (completed)"

    def __str__(self):
        name = self._name
        return name + ": " + self.get_state_description()

    @staticmethod
    def serialise_dict():
        return {
            "name": "No name"
        }

    def get_thread(self):
        print("get_thread")
        return self.thread

    def set_state(self, state: WorkerState):
        self.state = state
        self.notify_observers()


class WorkerThread(Thread, IWorkable):
    """
    As a thread, but adding the option to 'abandon'. This is a 'cooperative' way of asking the thread to stop. 
    It does NOT force the thread to stop. The thread must poll for 'abandonment' and stop if possible.

    A simple implementation of IWorkable which IS itself a Thread. This should ensure compatibility with older code.
    Subclasses MUST implement work()
    """

    def __init__(self, daemon=True,
                 on_progress: Callable[["IWorkable", int], None] = None,
                 on_finished: Callable[["IWorkable"], None] = None,
                 name=None,
                 **kwargs):
        print(WorkerThread.__mro__)
        IWorkable.__init__(self, daemon=daemon, on_progress=on_progress, on_finished=on_finished, name=name, **kwargs)
        Thread.__init__(self, name=self._name, daemon=daemon, **kwargs)

        self.thread = self

    def run(self):
        IWorkable.run(self)

    def prepare_thread(self):
        print("prepare_thread (nothing to do WorkerThread): " + self._name)


class ReusableWorker(IWorkable):
    """
    An implementation of IWorkable which permits re-running (normally a constraint on threads is that they cannot be re-run).
    This has a thread delegate which is repopulated each time the thread is finished.

    Not inheriting from Thread means you can't inter
    """

    def __init__(self, daemon=True,
                 on_progress: Callable[["IWorkable", int], None] = None,
                 on_finished: Callable[["IWorkable"], None] = None,
                 name=None,
                 **kwargs):
        print(ReusableWorker.__mro__)
        IWorkable.__init__(self, daemon=daemon, on_progress=on_progress, on_finished=on_finished, name=name, **kwargs)

        self.name = self._name
        self.count = 0

    def run(self):
        IWorkable.run(self)

    def prepare_thread(self):
        print(f"prepare_thread: {self._name}{self.count}")
        if self.thread:
            print(f"...Previous thread {self.thread.name}")
        self.count += 1
        self.thread = WorkerDriverThread(self, name=self._name + str(self.count), daemon=self.daemon_setting,
                                         **self.kwargs)
