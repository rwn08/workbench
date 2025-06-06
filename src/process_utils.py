"""
Utility functions for interacting with the OS shell/processes.
"""
import subprocess
from enum import IntEnum


class Result:
    """
    A generic 'fallible' result, containing success/error and the value of the (text or bool) result.
    Contains an error parameter, OK == 0, error != 0

    We could extend the payloads for this class, but it may be better to sub-class.


    """

    # If the 'text' field is of a known format, we can describe it. This could expand into an enum
    FORMAT_JSON = 'json'
    FORMAT_RAW = 'raw'

    class ErrorNum(IntEnum):
        """
        Error codes for the result - THESE ARE SUGGESTED, NOT MANDATORY - although 0=success ALWAYS
        """
        SUCCESS = 0
        FAILED = -1
        TIMEOUT = -2
        CANCELLED = -3

    def __init__(self, error_num: int = 0, text: str | None = None, error_text: str | None = None, bool_result=False):
        """
        A generic 'result' incorporating error code and response text.
        Defaults to error=0 (= success).
        @param error_num: 0=success (default)
        @param text:
        @param error_text:
        @param bool_result:
        """
        self.error_num = error_num
        self.error_text = error_text

        self.lines = []  # Lines of text
        self.text = text  # Single line of text OR derived from lines
        self.format = Result.FORMAT_RAW  # The format of the text
        self.bool_result = bool_result  # This is NOT the 'success' of the call - it's the result (if it's a boolean type)

        # TODO: Consider lazy instantiation of a JSON response... review
        self.json_result = None  # This is the parsed JSON result (if applicable)
        # self.json_result = loads(result.get_text())
        # self.known_json_failure = False  # Used to flag failure, so we don't repeatedly re-parse

        # An 'inner result' can optionally be added with detail of a dependent result (used in process_command_neo
        # where the line_handler fn CAN force a command to return *BEFORE* the process has terminated)
        self.inner_result = None

    @staticmethod
    def from_bool(success: bool):
        error = success - 1  # success -> 0 (no error)... not success -> -1 (generic error)
        return Result(error_num=error)

    def is_success(self) -> bool:
        """
        Did the call succeed? Inferred by 0 error value.
        @return: True = success
        """
        return self.error_num == Result.ErrorNum.SUCCESS

    def is_error(self) -> bool:
        """
        Did the call error? (Inverse of succeed)
        @return: True = error
        """
        return self.is_success() is False

    def set_error(self, error_num: int = -1, text=None):
        """
        Assign an error number. 0=Non-error, -1=default (generic) error.
        @param error_num:
        @param text: Optional error text - ONLY updates if NOT None
        """
        self.error_num = error_num
        if text:
            self.error_text = text

    def get_error_num(self) -> int:
        """
        Get the number of the error. Note 0 = NOT an error
        @return:
        """
        return self.error_num

    def set_text(self, text: str):
        self.text = text

    def get_text(self) -> str:
        if self.text is None:
            if self.lines:
                self.text = "".join(self.lines)
            else:
                self.text = ""
        return self.text

    def get_json(self, force_parse=False, raise_on_error=False):
        """
        Returns the parsed JSON result if available, otherwise None.
        If the result is not JSON, this will return None.
        """
        if self.json_result is None or force_parse:
            try:
                from json import loads
                self.json_result = loads(self.get_text())
            except Exception as e:
                print(f"Error parsing JSON: {e}")
                self.json_result = None
                # Rethrow
                if raise_on_error:
                    raise ValueError("Result is not valid JSON") from e
        return self.json_result

    def get_friendly_result(self):
        result = "Ok"
        if self.is_error():
            result = "Failed [" + str(self.get_error_num()) + "] " + self.get_error_text()
        return result

    @staticmethod
    def safe_get_friendly_result(result):
        if not result:
            return "No result"
        return result.get_friendly_result()

    def get_error_text(self) -> str:
        if self.error_text is None:
            return ""
        return self.error_text

    def set_bool_result(self, bool_result: bool):
        self.bool_result = bool_result

    def get_bool_result(self) -> bool:
        return self.bool_result

    def is_json(self) -> bool:
        return self.format == Result.FORMAT_JSON

    def set_is_json(self):
        self.format = Result.FORMAT_JSON

    def get_format(self) -> str:
        return self.format

    def set_lines(self, text_array):
        self.lines = text_array
        self.text = None  # Force rebuild of text

    def add_line(self, line):
        self.lines.append(line)
        self.text = None  # Force rebuild of text

    def get_lines(self):
        return self.lines

    def __str__(self):
        return "Result: " + self.get_friendly_result() + self.get_text()

    def set_inner_result(self, result):
        self.inner_result = result

    def get_inner_result(self):
        return self.inner_result


def process_command_array_DEPRECATE(command_array, quiet=False, callback_ssh_timeout=None) -> [str]:
    """
    Creates a new process, runs commands (synchronously)
    returns array stdout + stderr

    *** DEPRECATED see: process_command_neo ***

    TODO: We MAY want a version of this which does NOT create a new process
    """
    output = subprocess.Popen(command_array, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True)

    result = output.stdout.readlines()
    if not result:
        error = output.stderr.readlines()
        if len(error) > 0:
            # print(sys.stderr, "ERROR: %s" % error)
            print("ERROR:")
            print("".join(error))
            result.extend(error)

            # Crude error handling for establishing ssh connection
            if error[0].find("timed out") != -1:
                if callback_ssh_timeout is not None:
                    callback_ssh_timeout()
    else:
        # print(result)
        if not quiet:
            print("".join(result))
        # ADB error, result = "failed to connect to '192.168.1.191:5555': Operation timed out"

    return result


def process_command_neo(cmd: [str], line_handler=None, quiet=False, callback_ssh_timeout=None):
    """
    Reads lines from both stdout and stderr (feeding them to an optional line handler) until the
    process completes, then returns a Result (containing all lines) and process error code.
    Derived from:
    http://blog.kagesenshi.org/2008/02/teeing-python-subprocesspopen-output.html

    *** Intended to replace ALL 'process' calls ***
    @param cmd: str - the text of the command to execute
    @param line_handler: Function of type: fn(line_text). IF the fn returns != None, we force return (without the process completing) the result is in result.inner_result.
    @param quiet: True to supress debug
    @param callback_ssh_timeout: optional fn() called if timeout is detected in output
    """
    result = Result()

    if not quiet:
        print(" ".join(cmd))
    try:
        with subprocess.Popen(cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              encoding='utf-8', errors="ignore") as p:
            stdout = []

            while True:
                p.stdout.flush()
                line = p.stdout.readline()
                stdout.append(line)

                if line_handler is not None:
                    inner_result = line_handler(line)
                    if inner_result is not None:
                        result.set_inner_result(inner_result)
                        # Without explicit 'terminate' of process we 'hang' even with break from loop.
                        # I suspect this is to do with the 'with' waiting for exit(?)
                        p.terminate()  # Graceful shutdown (vs kill = abrupt, no shutdown handlers)
                        if not quiet:
                            print("Process line handler forced exit with result: " + str(inner_result))
                        break

                if line == '':
                    poll = p.poll()  # Popen return code (if it has returned) - timeout seems to be 255
                    if poll is not None:  # Process terminated
                        if not quiet:
                            print("Process returned code: " + str(poll))
                        if poll != 0:  # Error return status
                            result.set_error(error_num=poll)
                            # Error - check for timeout
                            # if callback_ssh_timeout is not None:
                            # Callback is either callable, None or False(disabled)
                            if callback_ssh_timeout:
                                if find_in_array(stdout, "timed out", -3) != -1:
                                    callback_ssh_timeout()
                        break

        result.set_lines(stdout)
        if not quiet:
            print(result.get_text())
    except (KeyboardInterrupt, SystemExit) as e:  # Ctrl-C
        exception_text = str(e)
        print(exception_text)
        result.set_error(text=exception_text)
    except Exception as e:
        print('Exception while executing shell command : ' + str(cmd))
        exception_text = str(e)
        print(exception_text)
        import traceback
        traceback.print_exc()
        result.set_error(text=exception_text)

    return result


def find_in_array(array, find_str, start_idx=0, end_idx=None):
    """
    Find a string in any of the entries of a string array.
    Use -'ve indices for distance from end.
    Returns array index if found. -1 if not found.
    """
    if start_idx < 0:
        start_idx = len(array) + start_idx
    start_idx = max(start_idx, 0)
    if end_idx is None:
        end_idx = len(array) - 1
    else:
        if end_idx < 0:
            end_idx = len(array) + end_idx
        end_idx = max(end_idx, 0)

    span = range(start_idx, end_idx + 1)
    for i in span:
        print(array[i])
        if array[i].find(find_str) != -1:
            return i
    return -1
