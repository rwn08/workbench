import os

from oo_utils import delegate_prototype_check
from src import LlamaDevice
from worker_thread import WorkerThread


class FlashWorker(WorkerThread):
    """
    An extension of the (generic) WorkerThread for device flash updates
    """

    def __init__(self, llama, image_dir, image_name, io_delegate=None, **kwargs):
        super().__init__(**kwargs)

        self.llama: LlamaDevice = llama
        self.image_dir = image_dir
        self.image_name = image_name

        # Wire-in the io_delegate, mapping local attributes to the delegate.
        self.io_delegate = io_delegate

        delegate_prototype_check(io_delegate,
                                 methods=["clear_output_window", "async_line_update"],
                                 attributes=["progress_bar"], require=True)
        self.progress_bar = io_delegate.progress_bar

        self.image_path = os.path.join(image_dir, image_name)

        print(self.image_path)

    def async_line_update(self, text, *args):
        if self.io_delegate:
            self.io_delegate.async_line_update(text, *args)

    def clear_output_window(self):
        if self.io_delegate:
            self.io_delegate.clear_output_window()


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
