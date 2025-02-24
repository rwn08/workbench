from time import sleep

from flash_worker import FlashWorker
from log_monitor import LogMonitor
from process_utils import process_command_neo


class AsyncRebootSentry(FlashWorker):
    """
    A thread to monitor if the device is booting. Once up, the monitor threads are restarted
    """

    def __init__(self, framework, **kwargs):
        super().__init__(**kwargs)
        self.framework = framework

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        print("Thread AsyncRebootSentry working")

        self.clear_output_window()
        self.async_line_update("This can take a few minutes, please wait...\n", 'highlight')

        self.result = self.llama.ensure_adb_connected()
        if self.result.is_error():
            self.progress_bar['value'] = 0
            self.async_line_update("Error\n" + self.result.get_text(), "highlight")
            return

        # Monitor the test and output to console every 2sec to show it's still alive
        while self.framework.script.is_running():
            script_state = "\n Script: " + str(self.framework.script)

            summary = ""
            llama_up = None  # None=Unknown, False=Disconnected, True=Connected
            cherry_up = None  # None=Unknown, False=Disconnected, True=Connected
            for monitor in self.framework.monitors:  # LogMonitors
                summary += "\n  " + str(monitor)
                if not monitor.is_running():
                    if monitor.is_cherry:
                        print("Look for cherry")
                        if cherry_up is None:
                            cherry_up = self.test_is_cherry_awake(is_llama_awake=llama_up)
                        if cherry_up:
                            monitor.start()
                    else:
                        print("Look for llama")
                        if llama_up is None:
                            llama_up = self.test_is_llama_awake()
                        if llama_up:
                            monitor.start()

            print("Sentry waiting..." + script_state + summary + "\n")

            if self.is_abandoned():
                return

            # Tell the framework that the sentry is still running...
            self.framework.heartbeat()

            sleep(1)

        # Check each monitor to see if it is running...
        # If not note which device it was attached to - poll for bring-up...
        # Once back up - kick the monitors.

        # self.framework.monitor()

        # If requested, wait for the device to wake before proceeding
        # self.wait_for_device_wakeup()

    def poll_monitor(self, monitor: LogMonitor):
        if not monitor.is_running():
            if monitor.is_cherry:
                return "live"
            else:
                return "glass"
        return None
