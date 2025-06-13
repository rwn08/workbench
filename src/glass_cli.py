"""
glass_cli.py
This script provides a command-line interface to run glass commands on a LlamaDevice and output the results in JSON format.

Param examples:
    -i 192.168.1.154 -a ASPreferences
    -l -v

Command line examples:
    python glass_cli.py -i 192.168.1.154 -a ASPreferences
    python glass_cli.py -l -v
"""

import argparse
import json
from llama_device import LlamaDevice
from glass_commands import get_default_commands, GlassCommands


def check_args_ip(args):
    # Check if an alias is provided - if not load the settings file from Workbench
    if not args.ip:
        # If no IP is provided, use the default from GlassUiSettings
        from glassuisettings import GlassUiSettings
        args.ip = GlassUiSettings.get_default().ip
        if args.verbose:
            print(f"Using default IP: {args.ip}")


def print_command(command, verbose=True):
    pad_x = 40

    # Print the command alias and description
    alias = command.alias + "  "

    # Pad the alias to a fixed width for better alignment
    if verbose:
        alias = alias.ljust(pad_x, '.')

    desc_lines = command.description.splitlines() if command.description else []

    line1 = ""

    if verbose:
        line1 = ": " + desc_lines[0] if desc_lines else "No description available"

    print(f"- {alias}{line1}")

    if verbose:
        tab = " " * (pad_x + 4)
        for line in desc_lines[1:]:
            print(f"{tab}{line}")


def list_command_aliases(verbose=True):
    # If the --list flag is set, print the available aliases

    default_commands = get_default_commands()

    # Create a dictionary of commands by group
    commands_by_group = {}
    total_commands = 0
    for command in default_commands.commands:
        if command.alias is not None:
            total_commands += 1
            group = command.group if command.group else "Ungrouped"
            if group not in commands_by_group:
                commands_by_group[group] = []
            commands_by_group[group].append(command)

    # Sort groups alphabetically and commands by alias within each group
    sorted_groups = sorted(commands_by_group.keys())
    for group in sorted_groups:
        print(f"\nGroup: {group}")
        print("=" * (len(group) + 7))  # Print a separator line
        commands = sorted(commands_by_group[group], key=lambda cmd: cmd.alias)

        for command in commands:
            print_command(command, verbose=verbose)

    print(f"\nTotal glass command aliases: {total_commands}")

    return


def verbose_print(message):
    print(message)


def main():
    example = """
Example usage:
    python glass_cli.py -l      # List all available glass command aliases
    python glass_cli.py -l -v   # List all available glass command aliases with verbose output
    python glass_cli.py -i 10.54.229.73 -a ASPreferences
    """

    parser = argparse.ArgumentParser(prog="glass_cli",
                                     epilog=example,
                                     description="Run glass command on LlamaDevice and output JSON result.",
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    # Add optional arguments for IP address and alias
    parser.add_argument("-i", "--ip", help="IP address of the Llama device", required=False)
    parser.add_argument("-a", "--alias", help="Glass command alias to run", required=False)
    parser.add_argument("-l", "--list", action="store_true", help="List available glass command aliases")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose output")
    parser.add_help = True  # Enable the default help option
    args = parser.parse_args()

    # If no arguments are provided, show the help message
    if not any(vars(args).values()):
        parser.print_help()
        return

    # If list flag is set, list the command aliases and exit
    if args.list:
        list_command_aliases(verbose=args.verbose)
        return

    # If no IP is provided, check the settings file for the default IP
    check_args_ip(args)

    line_handler = None
    quiet = not args.verbose

    if args.verbose:
        if args.alias:
            verbose_print(f"Running command alias: {args.alias}")
        line_handler = verbose_print

    device = LlamaDevice(ip=args.ip, quiet=quiet, vpn_check=False)
    result = device.run_glass_command_by_alias(args.alias, quiet=quiet, line_handler=line_handler)

    print(result.get_text(), flush=True)


if __name__ == "__main__":
    main()
