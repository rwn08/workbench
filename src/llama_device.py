import os
import subprocess
import webbrowser

import requests

import file_utils
from glass_commands import Command, get_default_commands


def process_command_array(command_array, quiet=False, callback_ssh_timeout=None):
    """
    Creates a new process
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

    return result


def default_line_handler(line):
    print(line)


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


def process_command_async(cmd, line_handler=default_line_handler, quiet=False, callback_ssh_timeout=None):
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


def check_on_vpn():
    """
    Simple (crude) check to see if we're inside the Sky VPN.

    Assumes a successful ping response contains "bytes from"...
    Don't know if this is portable - ONLY tested on Mac.
    Mac example:
        64 bytes from 10.72.49.71: icmp_seq=0 ttl=60 time=33.482 ms
    All failures default to concluding NOT on VPN - could be a source of false negatives.
    """
    # REVIEW: Changed to our.intranet.sky (but has expired cert)
    # today.at.sky AND wiki.at.sky are now accessible outside of VPN
    command_array = ['ping', '-c', '1', 'our.intranet.sky']
    response = process_command_array(command_array, quiet=True)
    result = False
    for line in response:
        if line.find("bytes from") > -1:
            result = True
            break

    return result


class LlamaDevice:
    """
    Interfaces to the physical Llama.
    """

    def __init__(self, ip=None, vpn_check=True):
        env_llama_ip = os.environ.get('LLAMA_IP')
        self.callback_ssh_timeout = None

        if ip is None:
            ip = env_llama_ip

        if ip is None:
            print("No IP parameter and no LLAMA_IP environment variable")
            ip = "192.168.1.15"

        print("IP=" + ip)

        self.ip = ip

        if vpn_check:
            result = check_on_vpn()
            if result:
                print("*** WARNING: You appear to be on SKY VPN ***")

        print(os.environ.get('HOME'))

    """
    scp -P 10022 -r root@192.168.1.18:/opt/logs/ .

    LIST LOGS
    ssh -oHostKeyAlgorithms=+ssh-rsa -p 10022 root@192.168.1.18 "ls -l /opt/logs"
    
    Nuke logs
    ssh -p 10022 root@192.168.1.18 "rm -rf /opt/logs/*"
    Advise reboot afterwards as some files stop updating (I assume sw is retaining broken file handles)
    
    Shutdown
    ssh -p 10022 -f root@192.168.1.18 "/sbin/shutdown -r now"
    - for some reason needs the fully qualified path (prob due to lack of shell)
    - -f option to force background - otherwise ssh doesn't exit 
    
    Example of remote shell init
    ssh user@hostname ". ~/.bashrc;/cd path-to-file/;. filename.sh"
    
    Check partner ID
    ssh -p 10022 root@192.168.1.18 "curl http://127.0.0.1:50050/authService/getDeviceId"

    """

    def __str__(self):
        return "LlamaDevice: " + self.ip

    def ssh_address(self):
        return "root@" + self.ip

    def logs_list(self):
        return self.post_ssh_command("ls -Rl /opt/logs")

    def logs_delete(self):
        return self.post_ssh_command("rm -rf /opt/logs/*")

    # REVIEW: Create a Cherry class?
    def ensure_adb_connected(self):
        self.post_local_command("adb connect " + self.ip)

    def cherry_logs_list(self):
        self.ensure_adb_connected()
        return self.post_local_command("adb shell ls -Rl /opt/logs/")

    def cherry_logs_delete(self):
        self.ensure_adb_connected()
        return self.post_local_command("adb shell rm -rf /opt/logs/*")

    def cherry_logs_copy(self, remote_source="/opt/logs/", local_target=".", line_handler=None):
        """
        adb pull /opt/logs/ <target>
        """
        self.ensure_adb_connected()
        command_array = ['adb', 'pull', remote_source, local_target]
        return process_command_async(command_array, callback_ssh_timeout=self.callback_ssh_timeout,
                                     line_handler=line_handler)

    def cherry_restart(self):
        """
        Restart the Cherry
        """
        return self.run_glass_command_by_alias("RebootCherry")

    def restart(self):
        return self.post_ssh_command("/sbin/shutdown -r now")

    def get_partner_id(self):
        return self.post_ssh_command("curl http://127.0.0.1:50050/authService/getDeviceId")

    def get_ctl_help(self):
        return self.post_ssh_command("appsservicectl --help")

    def set_logging_debug(self):
        return self.post_ssh_command("appsservicectl set-log-level DEBUG")

    def set_logging_info(self):
        return self.post_ssh_command("appsservicectl set-log-level INFO")

    def set_video_bk(self, color="#000000"):
        return self.post_ssh_command('appsservicectl set-test-preference compositorbkgndcolor "' + color + '"')

    def set_video_bk_magenta(self):
        return self.set_video_bk("#800080")

    def set_video_bk_red(self):
        return self.set_video_bk("#800000")

    def set_video_debug_overlay(self):
        return self.post_ssh_command("appsservicectl set-test-preference compositordebugoverlay true")

    def set_video_debug_overlay_off(self):
        return self.post_ssh_command("appsservicectl set-test-preference compositordebugoverlay false")

    def set_video_debug_tiles(self):
        return self.post_ssh_command("appsservicectl set-test-preference compositordebugmode true")

    def set_video_debug_tiles_off(self):
        return self.post_ssh_command("appsservicectl set-test-preference compositordebugmode false")

    def capture_screenshot(self, folder_path=".", file_name=None, timeout_callback=None):
        """
        Pulls a screenshot from the Llama
        """
        url = "http://" + self.ip + ":5800/screenshot.png"
        download_path = None
        try:
            download_path = file_utils.download_file(url, folder_path, file_name)
        except requests.exceptions.Timeout as err:
            print(err)
            if not timeout_callback:
                timeout_callback = self.callback_ssh_timeout
            if timeout_callback:
                timeout_callback()

        return download_path

    def post_ssh_command(self, command):
        # Discussion here:
        # https://stackoverflow.com/questions/4936807/how-to-set-ssh-timeout
        # regarding accepting SSH keys
        # -o BatchMode=yes -o StrictHostKeyChecking=no

        # Was
        # command_array = ['ssh', '-o ConnectTimeout=3', '-o HostKeyAlgorithms=+ssh-rsa', '-p', '10022', self.ssh_address(), command]
        command_array = ['ssh', '-o ConnectTimeout=3', '-o HostKeyAlgorithms=+ssh-rsa',
                         '-o BatchMode=yes', '-o StrictHostKeyChecking=no',
                         '-p', '10022', self.ssh_address(), command]
        return process_command_array(command_array, callback_ssh_timeout=self.callback_ssh_timeout)

    def post_ssh_command_line_callback(self, command, line_handler=None, callback_ssh_timeout=None):
        """
        Slight variation allowing use of a callback for real-time line processing

        NOTE: -T option doesn't allocate pseudo terminal - option WAS '-t' which created an error
        "Pseudo-terminal will not be allocated because stdin is not a terminal"
        https://stackoverflow.com/questions/48648572/how-to-deal-with-pseudo-terminal-will-not-be-allocated-because-stdin-is-not-a-t
        """
        if not callback_ssh_timeout:
            callback_ssh_timeout = self.callback_ssh_timeout
        command_array = ['ssh', '-o ConnectTimeout=3', '-o HostKeyAlgorithms=+ssh-rsa',
                         '-o BatchMode=yes', '-o StrictHostKeyChecking=no',
                         '-T', '-p', '10022', self.ssh_address(), command]
        return process_command_async(command_array, callback_ssh_timeout=callback_ssh_timeout,
                                     line_handler=line_handler)

    def post_local_command(self, command):
        command_array = command.split(' ')
        return process_command_array(command_array, callback_ssh_timeout=self.callback_ssh_timeout)

    def logs_copy(self, remote_source="/opt/logs/", local_target=".", line_handler=None):
        """
        Copy the device logs.
        """
        return self.scp_download(remote_source, local_target, line_handler)

    def scp_download(self, remote_source="/opt/logs/", local_target=".", line_handler=None):
        """
        scp -P 10022 -r root@192.168.1.18:/opt/logs/ .

        After Mac OS update created
        See:
            https://www.iclarified.com/87910/how-to-fix-no-matching-host-key-type-found-on-mac
            scp -oHostKeyAlgorithms=+ssh-rsa -P 10022 -r root@192.168.1.6:/opt/logs/ .

        Add -v for verbose
        """
        command_array = ['scp', '-o ConnectTimeout=3', '-oHostKeyAlgorithms=+ssh-rsa',
                         '-o BatchMode=yes', '-o StrictHostKeyChecking=no',
                         '-P', '10022', '-r', '-v',
                         self.ssh_address() + ":" + remote_source, local_target]
        return process_command_async(command_array, callback_ssh_timeout=self.callback_ssh_timeout,
                                     line_handler=line_handler)

    def scp_upload(self, local_source=".", remote_target="/opt/logs/", line_handler=None):
        """

        scp -oHostKeyAlgorithms=+ssh-rsa -P 10022 $LLAMA_IMAGE root@$LLAMA_IP:/tmp
        Add -v for verbose
        """
        command_array = ['scp', '-o ConnectTimeout=3', '-o HostKeyAlgorithms=+ssh-rsa',
                         '-o BatchMode=yes', '-o StrictHostKeyChecking=no',
                         '-P', '10022', '-v',
                         local_source, self.ssh_address() + ":" + remote_target]
        return process_command_async(command_array, callback_ssh_timeout=self.callback_ssh_timeout,
                                     line_handler=line_handler)

    def run_glass_command_by_alias(self, glass_cmd_alias: str, line_handler=default_line_handler, quiet=False,
                                   callback_ssh_timeout=None) -> {list, bool}:
        """
        Wrapper to run a glass command from an alias.
        @param glass_cmd_alias:
        @param line_handler:
        @param quiet:
        @param callback_ssh_timeout:
        @return: list (output lines), bool (is json format)
        """
        commands = get_default_commands()
        cmd = commands.get_cmd_by_alias(glass_cmd_alias)
        if cmd:
            return self.run_glass_command(cmd, line_handler, quiet, callback_ssh_timeout)

        return None, False

    def process_glass_command_async_ORIGINAL_DEPRECATE(self, glass_cmd: Command, line_handler=default_line_handler,
                                                       quiet=False,
                                                       callback_ssh_timeout=None) -> {list, bool}:
        """
        Run a GlassCommand async with options for having a line handler.

        TODO: Run, Post, Process - need to unify a naming convention across the app.

        This is an "async" method - well it isn't - it has a 'line handler'
        """

        cmd_type = glass_cmd.get_target()
        cmd_line = glass_cmd.get_command()
        output_is_json = True
        if callback_ssh_timeout is None:
            callback_ssh_timeout = self.callback_ssh_timeout

        # Option for non-ssh commands (i.e. Cherry/ADB etc)
        if cmd_type == "adb":
            response_array_err = self.post_local_command("adb connect " + self.ip)
            response_array = self.post_local_command(cmd_line)
        else:
            if cmd_type == "raw":
                cmd_line = cmd_line.replace('\n', '')
                cmd_line = cmd_line.replace('$LLAMA_IP', self.ip)
                response_array = self.post_local_command(cmd_line)
            else:
                if cmd_type == "url":
                    response_array = ['See browser']
                    # We're getting \n at the end of our url - remove it
                    cmd_line = cmd_line.replace('\n', '')
                    cmd_line = cmd_line.replace('$LLAMA_IP', self.ip)
                    webbrowser.open_new_tab(cmd_line)
                    output_is_json = False
                else:
                    if cmd_type == "rdk":
                        cmd_line = glass_cmd.generate_full_command()

                    # RDK
                    response_array = self.post_ssh_command_line_callback(cmd_line, line_handler,
                                                                         callback_ssh_timeout=callback_ssh_timeout)

        return response_array, output_is_json

    def run_glass_command(self, glass_cmd: Command, line_handler=default_line_handler, quiet=False,
                          callback_ssh_timeout=None) -> {list, bool}:
        """
        Run a GlassCommand with options for having a line handler.
        """
        cmd_type = glass_cmd.get_target()
        cmd_line = glass_cmd.generate_full_command()
        output_is_json = glass_cmd.get_response_is_json()

        return self.run_command(cmd_line, cmd_type, output_is_json, line_handler,
                                quiet, callback_ssh_timeout)

    def run_command(self, cmd_line: str, cmd_type: str, output_is_json=True, line_handler=default_line_handler,
                    quiet=False, callback_ssh_timeout=None) -> {list, bool}:
        """
        Run a command (command line text) with options for having a line handler.

        NOTE:
        cmd_type = "rdk" - caller is expected to have called generate_full_command to get the expanded command.
        """
        if callback_ssh_timeout is None:
            callback_ssh_timeout = self.callback_ssh_timeout

        # Option for non-ssh commands (i.e. Cherry/ADB etc)
        if cmd_type == "adb":
            # TODO: Detect ADB errors
            response_array_err = self.post_local_command("adb connect " + self.ip)
            response_array = self.post_local_command(cmd_line)
        else:
            if cmd_type == "raw":
                cmd_line = cmd_line.replace('\n', '')
                cmd_line = cmd_line.replace('$LLAMA_IP', self.ip)
                response_array = self.post_local_command(cmd_line)
            else:
                if cmd_type == "url":
                    response_array = ['See browser']
                    # We're getting \n at the end of our url - remove it
                    cmd_line = cmd_line.replace('\n', '')
                    cmd_line = cmd_line.replace('$LLAMA_IP', self.ip)
                    webbrowser.open_new_tab(cmd_line)
                    output_is_json = False
                else:
                    # RDK
                    response_array = self.post_ssh_command_line_callback(cmd_line, line_handler,
                                                                         callback_ssh_timeout=callback_ssh_timeout)

        return response_array, output_is_json
