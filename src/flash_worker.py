import os
from time import sleep

from dict_serialisable import DictSerialisable
from oo_utils import delegate_prototype_check
from llama_device import LlamaDevice
from worker_thread import WorkerThread, ReusableWorker


class FlashWorker(ReusableWorker, DictSerialisable):
    """
    An extension of the (generic) WorkerThread which reports progress, mainly for device flash updates.

    MUST be subclassed with implementation of work()
    """

    def __init__(self, llama=None, image_dir="", image_name="", io_delegate=None, **kwargs):
        super().__init__(**kwargs)

        self.llama: LlamaDevice = llama
        self.image_dir = image_dir
        self.image_name = image_name

        # Wire-in the io_delegate, mapping local attributes to the delegate.
        self.io_delegate = io_delegate
        self.progress_bar = {}  # Default empty dict

        if io_delegate:
            delegate_prototype_check(io_delegate,
                                     methods=["clear_output_window", "async_line_update"],
                                     attributes=["progress_bar"], require=True)
            self.progress_bar = io_delegate.progress_bar

        self.image_path = os.path.join(image_dir, image_name)

        print(self.image_path)

        if not self.llama:
            print("Binding to default llama instance")
            self.llama = LlamaDevice.default()

    def async_line_update(self, text, *args):
        if self.io_delegate:
            self.io_delegate.async_line_update(text, *args)

    def clear_output_window(self):
        if self.io_delegate:
            self.io_delegate.clear_output_window()

    @staticmethod
    def serialise_dict():
        result = WorkerThread.serialise_dict()
        result.update({
            "image_dir": "",
            "image_name": ""
        })
        return result

class WorkerTextIODelegate:
    """
    A text-only IOWorker Delegate for when you wish to run a worker with NO GUI, but you DO want feedback.
    """
    def __init__(self):
        self.progress_bar = {}

    def clear_output_window(self):
        ...

    def async_line_update(self, text, *args):
        print(text)


class WorkerNullIODelegate(WorkerTextIODelegate):
    """
    A 'silent' IOWorker Delegate for when you wish to run a worker with NO GUI, and you DON'T want feedback.
    """
    def async_line_update(self, text, *args):
        ...

class AsyncWorkerTest(FlashWorker):
    """
    A test worker to dummy into scripts to test (notably looping) when script re-init (called work twice) is an exception
    """

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        print("Thread working - AsyncWorkerTest")
        if not self.image_name:
            self.image_name = "Test"

        self.clear_output_window()
        self.async_line_update("Worker1:  " + self.image_name + "\n")
        sleep(2)
        self.async_line_update("Worker2:  " + self.image_name + "\n")
        sleep(2)
        self.async_line_update("Worker3:  " + self.image_name + "\n")
