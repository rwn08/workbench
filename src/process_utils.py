"""
Utility functions for interacting with the OS shell/processes.
"""
import subprocess


def process_command_array(command_array, quiet=False, callback_ssh_timeout=None):
    """
    Creates a new process, runs commands (synchronously)
    returns stdout + stderr
    TODO: We MAY want a version of this which does NOT create a new process
    """
    output = subprocess.Popen(command_array, shell=False, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=True)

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


def process_command_async(cmd, line_handler=None, quiet=False, callback_ssh_timeout=None):
    """
    from
    http://blog.kagesenshi.org/2008/02/teeing-python-subprocesspopen-output.html
    """
    if not quiet:
        print(" ".join(cmd))

    p = subprocess.Popen(cmd, shell=False, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, encoding='utf-8')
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
                print(str(p.poll()))
                if poll != 0:
                    # Error - check for timeout
                    if callback_ssh_timeout is not None:
                        if find_in_array(stdout, "timed out", -3) != -1:
                            callback_ssh_timeout()
                break
    if not quiet:
        print("".join(stdout))

    return ''.join(stdout)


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

    span = range(start_idx, end_idx)
    for i in span:
        print(array[i])
        if array[i].find(find_str) != -1:
            return i
    return -1
