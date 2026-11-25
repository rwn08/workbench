"""
Helpers for getting work from worker threads onto the Qt GUI thread.

Script/flash/monitor workers call UI callbacks from their own threads. Widgets must only be touched from the GUI thread,
so wrap such callbacks with gui_callback() (or use call_in_gui()) - the call is queued to the GUI thread.
"""
import functools
import threading

from PySide6.QtCore import QObject, Signal, QCoreApplication, Qt


class _Invoker(QObject):
    invoke = Signal(object)

    def __init__(self):
        super().__init__()
        self.invoke.connect(self._run, Qt.ConnectionType.QueuedConnection)

    @staticmethod
    def _run(fn):
        try:
            fn()
        except Exception as err:  # Never let a UI callback kill the event loop
            import traceback
            traceback.print_exc()
            print(f"Exception in GUI callback: {err}")


_invoker: _Invoker | None = None


def _get_invoker() -> _Invoker:
    global _invoker
    if _invoker is None:
        app = QCoreApplication.instance()
        _invoker = _Invoker()
        if app is not None:
            _invoker.moveToThread(app.thread())
    return _invoker


def init_gui_thread():
    """ Call once from the GUI thread after the QApplication exists. """
    _get_invoker()


def call_in_gui(fn, *args, **kwargs):
    """ Run fn(*args, **kwargs) on the GUI thread (queued - returns immediately). """
    _get_invoker().invoke.emit(functools.partial(fn, *args, **kwargs))


def gui_callback(fn):
    """
    Wrap fn so that calling it from any thread runs it on the GUI thread (queued, return value is None).
    """

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        call_in_gui(fn, *args, **kwargs)

    return wrapper
