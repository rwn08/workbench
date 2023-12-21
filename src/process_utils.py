"""
Utility functions for interacting with the OS shell/processes.
"""
import subprocess


class Result:
    """
    A generic 'fallible' result, containing success/error and the value of the (text or bool) result.
    Contains a error, parameter ANY != 0

    We could extend the payloads for this class, but it may be better to sub-class.
    """

    # If the 'text' field is of a known format, we can describe it. This could expand into an enum
    FORMAT_JSON = 'json'
    FORMAT_RAW = 'raw'

    def __init__(self, error_num: int = 0, text: str | None = None, error_text: str | None = None, bool_result=False):
        """

        @param error_num: 0=success (default)
        @param text:
        @param error_text:
        @param bool_result:
        """
        self.error_num = error_num
        self.error_text = error_text

        self.lines = []         # Lines of text
        self.text = text        # Single line of text OR derived from lines
        self.format = Result.FORMAT_RAW     # The format of the text
        self.bool_result = bool_result

    def is_success(self) -> bool:
        """
        Did the call succeed? Inferred by 0 error value.
        @return: True = success
        """
        return self.error_num == 0

    def is_error(self) -> bool:
        """
        Did the call error? (Inverse of succeed)
        @return: True = error
        """
        return self.is_success() is False

    def set_error(self, error_num: int = -1):
        """
        Assign an error number. 0=Non-error, -1=default (generic) error.
        @param error_num:
        """
        self.error_num = error_num

    def get_error(self) -> int:
        """
        Get the number of the error. Note 0 = NOT an error
        @return:
        """
        return self.error_num

    def set_text(self, text: str):
        self.text = text

    def get_text(self) -> str | None:
        if self.text is None:
            if self.lines:
                self.text = "".join(self.lines)
            else:
                self.text = ""
        return self.text

    def set_error_text(self, text: str):
        self.error_text = text

    def get_error_text(self) -> str | None:
        return self.error_text

    def set_bool_result(self, bool_result: bool):
        self.bool_result = bool_result

    def get_bool_result(self) -> bool:
        return self.bool_result

    def is_json(self) -> bool:
        return self.format == Result.FORMAT_JSON

    def set_json(self):
        self.format = Result.FORMAT_JSON

    def get_format(self) -> str:
        return self.format

    def set_lines(self, text_array):
        self.lines = text_array

    def add_line(self, line):
        self.lines.append(line)

    def get_lines(self):
        return self.lines


def process_command_array(command_array, quiet=False, callback_ssh_timeout=None) -> [str]:
    """
    Creates a new process, runs commands (synchronously)
    returns array stdout + stderr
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


def process_command_async(cmd, line_handler=None, quiet=False, callback_ssh_timeout=None) -> str:
    """
    Reads lines (feeding them to an optional line handler) until the process completes, then returns all lines.
    from
    http://blog.kagesenshi.org/2008/02/teeing-python-subprocesspopen-output.html
    """
    if not quiet:
        print(" ".join(cmd))

    p = subprocess.Popen(cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf-8')
    stdout = []
    poll = None  # Popen return code

    while True:
        line = p.stdout.readline()
        stdout.append(line)

        if line_handler is not None:
            line_handler(line)
        if line == '':
            poll = p.poll()
            if poll is not None:
                if not quiet:
                    print("Process returned code: " + str(p.poll()))
                if poll != 0:
                    # Error - check for timeout
                    if callback_ssh_timeout is not None:
                        if find_in_array(stdout, "timed out", -3) != -1:
                            callback_ssh_timeout()
                break
    if not quiet:
        print("".join(stdout))

    return ''.join(stdout)


def process_command_neo(cmd, line_handler=None, quiet=False, callback_ssh_timeout=None):
    """
    WIP - Re-write of process_command_async with Result return type.
    Intended to replace ALL 'process' calls

    Reads lines (feeding them to an optional line handler) until the process completes, then returns all lines.
    from
    http://blog.kagesenshi.org/2008/02/teeing-python-subprocesspopen-output.html
    """
    if not quiet:
        print(" ".join(cmd))

    with subprocess.Popen(cmd, shell=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf-8') as p:
        stdout = []

        result = Result()

        while True:
            line = p.stdout.readline()
            stdout.append(line)

            if line_handler is not None:
                line_handler(line)
            if line == '':
                poll = p.poll()         # Popen return code (if it has returned)
                if poll is not None:    # Process terminated
                    if not quiet:
                        print("Process returned code: " + str(p.poll()))
                    if poll != 0:       # Error return status
                        result.set_error()
                        # Error - check for timeout
                        if callback_ssh_timeout is not None:
                            if find_in_array(stdout, "timed out", -3) != -1:
                                callback_ssh_timeout()
                    break

    # result_text = ''.join(stdout)
    # result.set_text(result_text)
    result.set_lines(stdout)
    if not quiet:
        print(result.get_text())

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
