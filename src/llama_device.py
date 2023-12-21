import os
import webbrowser

import requests

import file_utils
from glass_commands import Command, get_default_commands
from sky_network import check_on_vpn
from process_utils import process_command_array, process_command_async, Result, find_in_array, process_command_neo


def default_line_handler(line):
    print(line)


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
    # def ensure_adb_connected_DEPRECATE(self):
    #     result = self.post_local_command("adb connect " + self.ip)
    #     # ['connected to 192.168.1.19:5555\n']
    #     # ["failed to connect to '192.168.0.11:5555': Operation timed out\n"]
    #     return result

    def ensure_adb_connected(self) -> Result:
        result = self.post_local_command("adb connect " + self.ip)

        # ['connected to 192.168.1.19:5555\n']
        # ["failed to connect to '192.168.0.11:5555': Operation timed out\n"]
        if find_in_array(result.get_lines(), "failed to connect", -1) != -1:
            result.set_error()

        return result

    def cherry_logs_list(self) -> Result:
        result = self.ensure_adb_connected()
        if result.is_success():
            result = self.post_local_command("adb shell ls -Rl /opt/logs/")
        return result

    def cherry_logs_delete(self) -> Result:
        result = self.ensure_adb_connected()
        if result.is_success():
            result = self.post_local_command("adb shell rm -rf /opt/logs/*")
        return result

    def cherry_logs_copy(self, remote_source="/opt/logs/", local_target=".", line_handler=None) -> Result:
        """
        adb pull /opt/logs/ <target>
        """
        result = self.ensure_adb_connected()
        if result.is_success():
            command_array = ['adb', 'pull', remote_source, local_target]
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

    def get_partner_id(self) -> Result:
        return self.post_ssh_command("curl http://127.0.0.1:50050/authService/getDeviceId")

    def get_ctl_help(self) -> Result:
        return self.post_ssh_command("appsservicectl --help")

    def set_logging_debug(self) -> Result:
        return self.post_ssh_command("appsservicectl set-log-level DEBUG")

    def set_logging_info(self) -> Result:
        return self.post_ssh_command("appsservicectl set-log-level INFO")

    def set_video_bk(self, color="#000000") -> Result:
        return self.post_ssh_command('appsservicectl set-test-preference compositorbkgndcolor "' + color + '"')

    def set_video_bk_magenta(self) -> Result:
        return self.set_video_bk("#800080")

    def set_video_bk_red(self) -> Result:
        return self.set_video_bk("#800000")

    def set_video_debug_overlay(self) -> Result:
        return self.post_ssh_command("appsservicectl set-test-preference compositordebugoverlay true")

    def set_video_debug_overlay_off(self) -> Result:
        return self.post_ssh_command("appsservicectl set-test-preference compositordebugoverlay false")

    def set_video_debug_tiles(self) -> Result:
        return self.post_ssh_command("appsservicectl set-test-preference compositordebugmode true")

    def set_video_debug_tiles_off(self) -> Result:
        return self.post_ssh_command("appsservicectl set-test-preference compositordebugmode false")

    def capture_screenshot(self, folder_path=".", file_name=None, timeout_callback=None):
        """
        Pulls a screenshot from the Llama

        FIXME: Return errors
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

    def post_ssh_command(self, command) -> Result:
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

    def post_ssh_command_line_callback_DEPRECATE(self, command, line_handler=None, callback_ssh_timeout=None,
                                                 switches=None) -> str:
        """
        FIXME: DEPRECATE ME (in favour of below)

        Slight variation allowing use of a callback for real-time line processing

        NOTE: -T option doesn't allocate pseudo terminal - option WAS '-t' which created an error
        "Pseudo-terminal will not be allocated because stdin is not a terminal"
        https://stackoverflow.com/questions/48648572/how-to-deal-with-pseudo-terminal-will-not-be-allocated-because-stdin-is-not-a-t
        """
        if not callback_ssh_timeout:
            callback_ssh_timeout = self.callback_ssh_timeout
        command_array = ['ssh', '-o ConnectTimeout=3', '-o HostKeyAlgorithms=+ssh-rsa',
                         '-o BatchMode=yes', '-o StrictHostKeyChecking=no',
                         '-T', '-p', '10022']
        if switches:
            command_array.append(switches)
        command_array.append(self.ssh_address())
        command_array.append(command)
        return process_command_async(command_array, callback_ssh_timeout=callback_ssh_timeout,
                                     line_handler=line_handler)

    def post_ssh_command_line_callback(self, command, line_handler=None, callback_ssh_timeout=None,
                                       switches=None) -> Result:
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
                         '-T', '-p', '10022']
        if switches:
            command_array.append(switches)
        command_array.append(self.ssh_address())
        command_array.append(command)
        return process_command_neo(command_array, callback_ssh_timeout=callback_ssh_timeout,
                                   line_handler=line_handler)

    def post_local_command_DEPRECATE(self, command) -> [str]:
        """
        FIXME: DEPRECATE ME (in favour of below)
        """
        command_array = command.split(' ')
        return process_command_array(command_array, callback_ssh_timeout=self.callback_ssh_timeout)

    def post_local_command(self, command) -> Result:
        command_array = command.split(' ')
        result = process_command_neo(command_array, callback_ssh_timeout=self.callback_ssh_timeout)
        return result

    def logs_copy(self, remote_source="/opt/logs/", local_target=".", line_handler=None):
        """
        Copy the device logs.
        """
        return self.scp_download_DEPRECATE(remote_source, local_target, line_handler)

    def scp_download_DEPRECATE(self, remote_source="/opt/logs/", local_target=".", line_handler=None):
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

    def scp_upload_DEPRECATE(self, local_source=".", remote_target="/opt/logs/", line_handler=None):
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

    def run_glass_command_by_alias_DEPRECATE(self, glass_cmd_alias: str, line_handler=default_line_handler, quiet=False,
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
            return self.run_glass_command_DEPRECATE(cmd, line_handler, quiet, callback_ssh_timeout)

        return None, False

    def run_glass_command_DEPRECATE(self, glass_cmd: Command, line_handler=default_line_handler, quiet=False,
                                    callback_ssh_timeout=None) -> {list, bool}:
        """
        Run a GlassCommand with options for having a line handler.
        """
        cmd_type = glass_cmd.get_target()
        cmd_line = glass_cmd.generate_full_command()
        output_is_json = glass_cmd.get_response_is_json()
        switches = glass_cmd.get_switches()

        return self.run_command_DEPRECATE(cmd_line, cmd_type, output_is_json, line_handler,
                                          quiet, callback_ssh_timeout, switches)

    def run_command_DEPRECATE(self, cmd_line: str, cmd_type: str, output_is_json=True,
                              line_handler=default_line_handler,
                              quiet=False, callback_ssh_timeout=None, switches=None) -> {list, bool}:
        """
        Run a command (command line text) with options for having a line handler.

        NOTE:
        cmd_type = "rdk" - caller is expected to have called generate_full_command to get the expanded command.
        """
        if callback_ssh_timeout is None:
            callback_ssh_timeout = self.callback_ssh_timeout

        # Option for non-ssh commands (i.e. Cherry/ADB etc)
        if cmd_type == "adb":
            result = self.ensure_adb_connected()
            if result.is_success():
                response_array = self.post_local_command_DEPRECATE(cmd_line)
            else:
                response_array = ["Error\n", result.get_text()]
        else:
            if cmd_type == "raw":
                cmd_line = cmd_line.replace('\n', '')
                cmd_line = cmd_line.replace('$LLAMA_IP', self.ip)
                response_array = self.post_local_command_DEPRECATE(cmd_line)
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
                    response_array = self.post_ssh_command_line_callback_DEPRECATE(cmd_line, line_handler,
                                                                                   callback_ssh_timeout=callback_ssh_timeout,
                                                                                   switches=switches)

        return response_array, output_is_json

    # NEW !!!!!! =======================================================

    def run_glass_command_by_alias(self, glass_cmd_alias: str, line_handler=default_line_handler, quiet=False,
                                   callback_ssh_timeout=None) -> Result:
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

        return Result(error_num=-1, error_text="Command not found")

    def run_glass_command(self, glass_cmd: Command, line_handler=default_line_handler, quiet=False,
                          callback_ssh_timeout=None) -> Result:
        """
        Run a GlassCommand with options for having a line handler.
        """
        cmd_type = glass_cmd.get_target()
        cmd_line = glass_cmd.generate_full_command()
        output_is_json = glass_cmd.get_response_is_json()
        switches = glass_cmd.get_switches()

        return self.run_command(cmd_line, cmd_type, output_is_json, line_handler,
                                quiet, callback_ssh_timeout, switches)

    def run_command(self, cmd_line: str, cmd_type: str, output_is_json=True, line_handler=default_line_handler,
                    quiet=False, callback_ssh_timeout=None, switches=None) -> Result:
        """
        FIXME: neo
        Run a command (command line text) with options for having a line handler.

        NOTE:
        cmd_type = "rdk" - caller is expected to have called generate_full_command to get the expanded command.
        """
        if callback_ssh_timeout is None:
            callback_ssh_timeout = self.callback_ssh_timeout

        # Option for non-ssh commands (i.e. Cherry/ADB etc)
        if cmd_type == "adb":
            result = self.ensure_adb_connected()
            if result.is_success():
                result = self.post_local_command(cmd_line)
        else:
            if cmd_type == "raw":
                cmd_line = cmd_line.replace('\n', '')
                cmd_line = cmd_line.replace('$LLAMA_IP', self.ip)
                result = self.post_local_command(cmd_line)
            else:
                if cmd_type == "url":
                    result = Result(text='See browser')
                    # We're getting \n at the end of our url - remove it
                    cmd_line = cmd_line.replace('\n', '')
                    cmd_line = cmd_line.replace('$LLAMA_IP', self.ip)
                    webbrowser.open_new_tab(cmd_line)
                else:
                    # RDK
                    result = self.post_ssh_command_line_callback(cmd_line, line_handler,
                                                                 callback_ssh_timeout=callback_ssh_timeout,
                                                                 switches=switches)
        if output_is_json:
            result.set_json()

        return result
