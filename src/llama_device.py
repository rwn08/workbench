import os
import webbrowser

import requests

from glass_commands import Command, get_default_commands
from sky_network import check_on_vpn
from process_utils import process_command_array_DEPRECATE, Result, find_in_array, process_command_neo
from file_utils import ensure_folder_exists, download_file
from mock_device import is_mock_ip, load_mock
from wake_on_lan import wake_on_lan_from_string


def default_line_handler(line):
    print(line)


class LlamaDevice:
    """
    Interfaces to the physical Llama.
    """

    _default_instance = None

    @classmethod
    def default(cls):
        result = cls._default_instance
        if not result:
            raise RuntimeError("No Llama instance created!")
        return cls._default_instance

    def __init__(self, ip=None, vpn_check=True, quiet=True, use_relay=False):
        env_llama_ip = os.environ.get('LLAMA_IP')
        self.callback_ssh_timeout = None

        if ip is None:
            ip = env_llama_ip

        if ip is None:
            print("No IP parameter and no LLAMA_IP environment variable")
            ip = "192.168.1.15"

        if not quiet:
            print("IP=" + ip)

        self.ip = ip
        self.relay = use_relay

        if vpn_check:
            result = check_on_vpn()
            if result:
                print("*** WARNING: You appear to be on SKY VPN ***")

        if not quiet:
            print(os.environ.get('HOME'))

        if not LlamaDevice._default_instance:
            LlamaDevice._default_instance = self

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

    def ssh_address(self) -> str:
        return "root@" + self.ip

    def logs_list(self) -> Result:
        return self.post_ssh_command_line_callback("ls -Rl /opt/logs")

    def logs_delete(self) -> Result:
        # We may wish to use journalctl to flush/clear logs. Do a check first to see if the files are repopulating.
        # sudo journalctl --flush
        # sudo journalctl --rotate
        # sudo journalctl --vacuum-time=1s
        # https://unix.stackexchange.com/questions/139513/how-to-clear-journalctl
        return self.post_ssh_command_line_callback("rm -rf /opt/logs/*")

    def patch_adb_shell_command(self, command: str) -> str:
        """
        Apply a 'global' patch to 'adb shell' command.
        :param command:
        :return:
        """
        if command.find("adb shell") != -1:
            replace = f"adb -s {self.ip} shell"
            command = command.replace("adb shell", replace, 1)

        return command

    def ensure_adb_connected(self, quiet=False, line_handler=default_line_handler) -> Result:
        result = self.post_local_command("adb connect " + self.ip, quiet=quiet, line_handler=line_handler)

        # ['connected to 192.168.1.19:5555\n']
        # ["failed to connect to '192.168.0.11:5555': Operation timed out\n"]
        result_text = result.get_lines()

        print(f"ADB connect:\n  {result_text}")
        ...

        if find_in_array(result_text, "failed to connect", -1) != -1:
            result.set_error(text="adb failed to connect")

        return result

    # With CH-41 the log path is due to change to use the encrypted region of the file system under /data
    LEGACY_LOG_PATH = "/opt/logs/"
    LATEST_LOG_PATH = "/data/logs/"

    def ls_log_path_missing(self, result):
        """
        Utility method to check if a path is missing (by parsing the result of 'ls')
        @param result:
        @return:
        """
        # CH-41 moves logs to /data/logs
        #  ls: /opt/logs/: No such file or directory
        return result.get_text().find("No such file or directory") != -1

    def _get_cherry_logs_list(self, log_path):
        """
        Assumes adb connected
        @param log_path:
        @return:
        """
        command = self.patch_adb_shell_command(f"adb shell ls -Rl {log_path}")
        result = self.post_local_command(command)
        return result

    def cherry_logs_list(self) -> Result:
        result = self.ensure_adb_connected()
        if result.is_success():
            result = self._get_cherry_logs_list(LlamaDevice.LATEST_LOG_PATH)
            if self.ls_log_path_missing(result):
                result = self._get_cherry_logs_list(LlamaDevice.LEGACY_LOG_PATH)
        return result

    def _resolve_log_path(self):
        """
        Assumes ADB connected
        @return: the log file path on the Cherry (either LEGACY or LATEST)
        """
        log_path = LlamaDevice.LATEST_LOG_PATH
        # Get the file list to confirm we're on the new log path
        result = self._get_cherry_logs_list(log_path)
        if self.ls_log_path_missing(result):
            print("/data/logs/ not found, using legacy log path")
            log_path = LlamaDevice.LEGACY_LOG_PATH
        return log_path

    def cherry_logs_delete(self) -> Result:
        result = self.ensure_adb_connected()
        if result.is_success():
            log_path = self._resolve_log_path()
            command = self.patch_adb_shell_command(f"adb shell rm -rf {log_path}*")

            result = self.post_local_command(command)
        return result

    def cherry_logs_copy(self, local_target=".", file=None, line_handler=None, clean_folder=False) -> Result:
        """
        adb pull /opt/logs/ <target>
        File is optional, if not provided all logs are copied.
        """

        result = self.ensure_adb_connected()
        if result.is_success():
            ensure_folder_exists(local_target, clean_folder)

            log_path = self._resolve_log_path()

            if file:
                # If a specific file is requested, use it
                log_path = os.path.join(log_path, file)
                # local_target = os.path.join(local_target, file)

            command_array = ['adb', 'pull', log_path, local_target]
            result = process_command_neo(command_array, callback_ssh_timeout=self.callback_ssh_timeout,
                                         line_handler=line_handler)
        return result

    def cherry_restart(self) -> Result:
        """
        Restart the Cherry
        """
        return self.run_glass_command_by_alias("RebootCherry")

    def restart(self) -> Result:
        """
        Restart Llama.
        The command uses the -f switch to 'force' background (fix to ssh not returning)
        """
        return self.run_glass_command_by_alias("LlamaRestart")

    def wake_on_lan(self):
        # Athena left
        wake_on_lan_from_string("D4:52:EE:84:49:3C")
        # wake_on_lan_from_string("D4:52:EE:4A:2F:CF")

    def get_partner_id(self) -> Result:
        return self.post_ssh_command_line_callback("curl http://127.0.0.1:50050/authService/getDeviceId")

    def get_ctl_help(self) -> Result:
        return self.post_ssh_command_line_callback("appsservicectl --help")

    def set_logging_debug(self) -> Result:
        return self.post_ssh_command_line_callback("appsservicectl set-log-level DEBUG")

    def set_logging_info(self) -> Result:
        return self.post_ssh_command_line_callback("appsservicectl set-log-level INFO")

    def set_video_bk(self, color="#000000") -> Result:
        return self.post_ssh_command_line_callback(
            'appsservicectl set-test-preference compositorbkgndcolor "' + color + '"')

    def set_video_bk_magenta(self) -> Result:
        return self.set_video_bk("#800080")

    def set_video_bk_red(self) -> Result:
        return self.set_video_bk("#800000")

    def set_video_debug_overlay(self) -> Result:
        return self.post_ssh_command_line_callback("appsservicectl set-test-preference compositordebugoverlay true")

    def set_video_debug_overlay_off(self) -> Result:
        return self.post_ssh_command_line_callback("appsservicectl set-test-preference compositordebugoverlay false")

    def set_video_debug_tiles(self) -> Result:
        return self.post_ssh_command_line_callback("appsservicectl set-test-preference compositordebugmode true")

    def set_video_debug_tiles_off(self) -> Result:
        """ Turn off video debug tiles """
        return self.post_ssh_command_line_callback("appsservicectl set-test-preference compositordebugmode false")

    def set_video_debug_layers(self) -> Result:
        return self.post_ssh_command_line_callback("appsservicectl set-test-preference compositordebuglayers true")

    def set_video_debug_layers_off(self) -> Result:
        return self.post_ssh_command_line_callback("appsservicectl set-test-preference compositordebuglayers false")

    def capture_screenshot(self, folder_path=".", file_name=None, timeout_callback=None) -> Result:
        """
        Pulls a screenshot from the Llama
        @param folder_path: local path
        @param file_name: the saved filename - if None the filename from the source url is used.
        @param timeout_callback: seconds
        @return: Result
        """
        result = Result()
        url = "http://" + self.ip + ":5800/screenshot.png"
        download_path = None
        try:
            download_path = download_file(url, folder_path, file_name)
        except requests.exceptions.Timeout as err:
            print(err)
            result.set_error(text="Timeout")
            if not timeout_callback:
                timeout_callback = self.callback_ssh_timeout
            if timeout_callback:
                timeout_callback()
        except BaseException as err:
            print(err)
            result.set_error(text=str(err))

        result.set_text(download_path)
        return result

    def capture_live(self, folder_path=".", file_name="screen.png", timeout_callback=None) -> Result:
        """
        Pulls a screenshot from the Cherry
        @param folder_path: local path
        @param file_name: the saved filename
        @param timeout_callback: seconds
        @return: Result
        """
        result = Result()

        download_path = None
        try:
            download_path = os.path.join(folder_path, file_name)
            result = self.post_local_command("adb exec-out screencap -p /opt/screen.png")
            if result.is_success():
                result = self.post_local_command("adb pull /opt/screen.png " + download_path)
        except requests.exceptions.Timeout as err:
            print(err)
            result.set_error(text="Timeout")
            if not timeout_callback:
                timeout_callback = self.callback_ssh_timeout
            if timeout_callback:
                timeout_callback()
        except BaseException as err:
            print(err)
            result.set_error(text=str(err))

        result.set_text(download_path)
        return result

    def post_ssh_command_DEPRECATE(self, command) -> list[str]:
        # Discussion here:
        # https://stackoverflow.com/questions/4936807/how-to-set-ssh-timeout
        # regarding accepting SSH keys
        # -o BatchMode=yes -o StrictHostKeyChecking=no

        # Was
        # command_array = ['ssh', '-o ConnectTimeout=3', '-o HostKeyAlgorithms=+ssh-rsa', '-p',
        # '10022', self.ssh_address(), command]
        command_array = ['ssh', '-o ConnectTimeout=3', '-o HostKeyAlgorithms=+ssh-rsa',
                         '-o BatchMode=yes', '-o StrictHostKeyChecking=no',
                         '-p', '10022', self.ssh_address(), command]
        return process_command_array_DEPRECATE(command_array, callback_ssh_timeout=self.callback_ssh_timeout)

    def post_ssh_command_line_callback(self, command, line_handler=None, callback_ssh_timeout=None,
                                       switches=None, quiet=False) -> Result:
        """
        Slight variation allowing use of a callback for real-time line processing

        NOTE: -T option doesn't allocate pseudo terminal - option WAS '-t' which created an error
        "Pseudo-terminal will not be allocated because stdin is not a terminal"
        https://stackoverflow.com/questions/48648572/how-to-deal-with-pseudo-terminal-will-not-be-allocated-because-stdin-is-not-a-t
        """
        if callback_ssh_timeout is None:
            callback_ssh_timeout = self.callback_ssh_timeout
        command_array = ['ssh', '-o ConnectTimeout=3', '-o HostKeyAlgorithms=+ssh-rsa',
                         '-o BatchMode=yes', '-o StrictHostKeyChecking=no',
                         '-T', '-p', '10022']
        if switches:
            command_array.append(switches)
        command_array.append(self.ssh_address())
        command_array.append(command)
        return process_command_neo(command_array, callback_ssh_timeout=callback_ssh_timeout,
                                   line_handler=line_handler, quiet=quiet)

    def post_local_command(self, command: list[str] | str, line_handler=None, callback_ssh_timeout=None,
                           quiet=False, cwd=None) -> Result:
        command_array = command
        if type(command) is str:
            command_array = command.split(' ')
        if not callback_ssh_timeout:
            callback_ssh_timeout = self.callback_ssh_timeout
        result = process_command_neo(command_array, callback_ssh_timeout=callback_ssh_timeout,
                                     line_handler=line_handler, quiet=quiet, cwd=cwd)
        return result

    def logs_copy(self, remote_source="/opt/logs/", local_target=".", line_handler=None, clean_folder=False) -> Result:
        """
        Copy the device logs to local folder.
        """
        ensure_folder_exists(local_target, clean_folder)

        return self.scp_download(remote_source, local_target, line_handler)

    def scp_download(self, remote_source="/opt/logs/", local_target=".", line_handler=None) -> Result:
        """
        Download Llama file(s) to the local filesystem.
        scp -P 10022 -r root@192.168.1.18:/opt/logs/ .
        ... this will copy /opt/logs/ to a local folder named 'logs' in the current directory.

        To eliminate the 'logs' folder, use:
        scp -P 10022 -r root@192.168.1.18:/opt/logs/* .
        ... note the use of '*' at the end of the remote source path.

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

        # optionally remove in the '-r' (recursive) switch if the remote source is not a directory
        if not remote_source.endswith('/') and not remote_source.endswith('*'):
            command_array.remove('-r')

        return process_command_neo(command_array, callback_ssh_timeout=self.callback_ssh_timeout,
                                   line_handler=line_handler)

    def scp_upload(self, local_source=".", remote_target="/opt/logs/", line_handler=None) -> Result:
        """
        Upload local files to the Llama
        scp -oHostKeyAlgorithms=+ssh-rsa -P 10022 $LLAMA_IMAGE root@$LLAMA_IP:/tmp
        Add -v for verbose
        """
        command_array = ['scp', '-o ConnectTimeout=3', '-o HostKeyAlgorithms=+ssh-rsa',
                         '-o BatchMode=yes', '-o StrictHostKeyChecking=no',
                         '-P', '10022', '-v',
                         local_source, self.ssh_address() + ":" + remote_target]
        return process_command_neo(command_array, callback_ssh_timeout=self.callback_ssh_timeout,
                                   line_handler=line_handler)

    def run_glass_command_by_alias(self, glass_cmd_alias: str, *args, line_handler=default_line_handler, quiet=False,
                                   callback_ssh_timeout=None) -> Result:
        """
        Wrapper to run a glass command from an alias.
        @param glass_cmd_alias:
        @param line_handler:
        @param quiet:
        @param callback_ssh_timeout: callback() OR None=Use default OR False=disable
        @return: list (output lines), bool (is json format)
        """
        commands = get_default_commands()
        cmd = commands.get_cmd_by_alias(glass_cmd_alias)
        if cmd:
            print(f"Running GlassCommand: {cmd.get_alias()} - {args}")
            return self.run_glass_command(cmd, *args, line_handler=line_handler, quiet=quiet,
                                          callback_ssh_timeout=callback_ssh_timeout)

        return Result(error_num=-1, error_text="Command not found")

    def run_glass_command(self, glass_cmd: Command, *args, line_handler=default_line_handler, quiet=False,
                          callback_ssh_timeout=None) -> Result:
        """
        Run a GlassCommand with options for having a line handler.
        """
        cmd_type = glass_cmd.get_target()
        cmd_line = glass_cmd.generate_full_command()
        output_is_json = glass_cmd.get_response_is_json()
        switches = glass_cmd.get_switches()

        return self.run_command(cmd_line, *args, cmd_type=cmd_type, output_is_json=output_is_json,
                                line_handler=line_handler, quiet=quiet, callback_ssh_timeout=callback_ssh_timeout,
                                switches=switches, alias=glass_cmd.get_alias())

    def is_mock(self) -> bool:
        """
        True if this is the 'mock' device (magic IP) - commands return captured output instead of being sent.
        """
        return is_mock_ip(self.ip)

    def run_command(self, cmd_line: str, *args, cmd_type: str = "", output_is_json=True,
                    line_handler=default_line_handler,
                    quiet=False, callback_ssh_timeout=None, switches=None, alias: str | None = None) -> Result:
        """
        Run a command (command line text) with options for having a line handler.

        NOTE:
        cmd_type = "rdk" - caller is expected to have called generate_full_command to get the expanded command.
        alias - the command's alias, if known. Only used by the mock device to find the captured response (so an
        edited command line still returns the mock for the alias).
        """
        if self.is_mock():
            if cmd_type == "url":
                return Result(text='See browser')
            return load_mock(alias)

        # If None - use the default, you can also use False to disable.
        if callback_ssh_timeout is None:
            callback_ssh_timeout = self.callback_ssh_timeout

        # Experimental... Expand any args in the command line $1, $2 etc.
        if cmd_line and cmd_type != "builtin":
            cmd_line = cmd_line.replace('$1', str(args[0]) if len(args) > 0 else '')
            cmd_line = cmd_line.replace('$2', str(args[1]) if len(args) > 1 else '')
            cmd_line = cmd_line.replace('$3', str(args[2]) if len(args) > 2 else '')
            cmd_line = cmd_line.replace('$4', str(args[3]) if len(args) > 3 else '')
            cmd_line = cmd_line.replace('$LLAMA_IP', self.ip)

        # Option for non-ssh commands (i.e. Cherry/ADB etc)
        if cmd_type == "adb":
            result = self.ensure_adb_connected(quiet=quiet, line_handler=line_handler)
            if result.is_success():
                # Tweak the command to explicitly add the IP
                if cmd_line.startswith("adb shell"):
                    cmd_line = self.patch_adb_shell_command(cmd_line)
                result = self.post_local_command(cmd_line, line_handler=line_handler, quiet=quiet,
                                                 callback_ssh_timeout=callback_ssh_timeout)
        else:
            if cmd_type == "raw":
                cmd_line = cmd_line.replace('\n', '')
                cmd_line = cmd_line.replace('$LLAMA_IP', self.ip)
                result = self.post_local_command(cmd_line, line_handler=line_handler, quiet=quiet,
                                                 callback_ssh_timeout=callback_ssh_timeout)
            else:
                if cmd_type == "url":
                    result = Result(text='See browser')
                    # We're getting \n at the end of our url - remove it
                    cmd_line = cmd_line.replace('\n', '')
                    cmd_line = cmd_line.replace('$LLAMA_IP', self.ip)
                    if not quiet:
                        print("Opening URL: " + cmd_line)
                    webbrowser.open_new_tab(cmd_line)
                else:
                    if cmd_type == "builtin":
                        # Test
                        result = self.run_builtin(cmd_line, *args)
                    else:
                        # rdk/ssh
                        result = self.post_ssh_command_line_callback(cmd_line, line_handler, quiet=quiet,
                                                                     callback_ssh_timeout=callback_ssh_timeout,
                                                                     switches=switches)
        if output_is_json:
            result.set_is_json()

        return result

    def test_command(self, cmd, *args):
        """
        Test command to run a custom command.
        """
        result = Result()
        result.set_text(f"Test command {cmd} executed successfully with args: {args}")
        return result

    def run_builtin(self, cmd_text: str, *args) -> Result:
        """
        Run a builtin command by its command text.
        """
        from builtin_commands import capture_telemetry, capture_first_telemetry, capture_last_telemetry, \
            telemetry_frequency, pull_log_and_search, pull_cherry_log_and_search

        commands = {
            "Test command": self.test_command,
            "All telemetry": capture_telemetry,
            "First telemetry": capture_first_telemetry,
            "Last telemetry": capture_last_telemetry,
            "Telemetry frequency": telemetry_frequency,
            "Pull log and search": pull_log_and_search,
            "Pull cherry log and search": pull_cherry_log_and_search,
        }

        funct = commands.get(cmd_text.strip())

        if funct:
            print(f"Running builtin command: {cmd_text} with args: {args}")
            result = funct(self, *args)
        else:
            print(f"Builtin command '{cmd_text}' not found.")
            result = Result(error_num=-1, error_text=f"Builtin command '{cmd_text}' not found.")

        return result
