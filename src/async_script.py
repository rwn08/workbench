from json import loads
from time import sleep

from flash_worker import FlashWorker
from script_step import ScriptStep


class AsyncScript(FlashWorker):
    """
    A thread to work through a script
    """

    def __init__(self, llama, **kwargs):
        super().__init__(llama, **kwargs)
        self.steps: [ScriptStep] = []

    def add_step(self, step):
        step.parent = self
        self.steps.append(step)

    def work(self):
        """
        Does the work - required by WorkerThread.
        Premature 'return' may be used in the event of 'abandonment'.
        """
        self.clear_output_window()
        self.async_line_update("Working...")

        i = 0  # Step index

        total_steps = len(self.steps)

        # Keep monitoring AS bootstate to check when the Glass comes back up.
        done = False
        while not done:

            if i >= total_steps:
                break

            step = self.steps[i]

            result = step._play()   # Call the base (wrapper) implementation of _play()
            if self.is_abandoned():
                return

            next_step = False
            if result.is_error():
                # The request failed (timeout OR AS didn't respond)
                self.async_line_update("Timeout", 'highlight')
                self.async_line_update("Step " + str(i + 1) + ": " + str(step) + " - timeout")
            else:
                # The request "succeeded" (we got a response from AS), BUT that could be AS reporting a further error.
                next_step = True
                json_text = result.get_text()
                if result.is_json():
                    json = loads(json_text)
                    next_step = not self.is_json_AS_error_code(json)
                self.async_line_update("Step " + str(i + 1) + ": " + str(step) + " - success")
            if next_step:
                i += 1

        self.progress_bar['value'] = 100

        return

    def is_json_AS_error_code(self, json):
        """
        {
           "developerMessage" : "An URL which did not translate into an AS call was received. The URL was GET 9001/as/system/bootstate",
           "errorCode" : 101,
           "userMessage" : "Invalid URL"
        }
        @return: True if there is a JSON response with NO error.
        """
        result = False
        code = json.get("errorCode")
        if code is not None:
            result = True

        return result


"""
DeviceMac (bridge call for Cherry) 
{
    "jsonrpc": "2.0",
    "id": 531,
    "error": {
        "code": 1,
        "message": "ERROR_GENERAL"
    }
}

Success
{
    "jsonrpc": "2.0",
    "id": 531,
    "result": {
        "success": True,
        "deviceMAC": "D4:52:EE:FF:E5:6D"
    }
}

"""