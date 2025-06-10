"""
glass_cli.py
This script provides a command-line interface to run glass commands on a LlamaDevice and output the results in JSON format.

Param examples:
    -i 192.168.1.154 -a ASPreferences
    -l -v

Command line examples:
    python glass_cli.py -i 192.168.1.154 -a ASPreferences
"""

import argparse
import json
from llama_device import LlamaDevice
from glass_commands import get_default_commands


def main():
    parser = argparse.ArgumentParser(description="Run glass command on LlamaDevice and output JSON result.")
    # Add optional arguments for IP address and alias
    parser.add_argument("-i", "--ip", help="IP address of the Llama device", required=False)
    parser.add_argument("-a", "--alias", help="Glass command alias to run", required=False)
    parser.add_argument("-l", "--list", action="store_true", help="List available glass command aliases")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    device = LlamaDevice(ip=args.ip, quiet=True, vpn_check=False)
    result = device.run_glass_command_by_alias(args.alias, quiet=True, line_handler=None)

    if args.list:
        # If the --list flag is set, print the available aliases

        commands = get_default_commands()

        aliases = [cmd for cmd in commands.commands if cmd.alias is not None]

        print(f"Available glass command aliases [{len(aliases)}]:")

        for command in commands.commands:
            if command.alias is None:
                continue

            alias = command.alias

            # Pad the alias to a fixed width for better alignment
            if len(command.alias) < 20:
                alias = command.alias.ljust(20)

            desc_lines = command.description.splitlines() if command.description else []

            line1 = ""

            if args.verbose and len(desc_lines) > 1:
                line1 = desc_lines[0] if desc_lines else "No description available"

            print(f"- {alias} {line1}")

            if args.verbose:
                tab = " " * 20
                for line in desc_lines[1:]:
                    print(f"{tab}  {line}")
                # description = command.description or "No description available"
                # print(f"  Description: {description}")
        return

    # Print only the JSON component if available
    if result.is_json() and result.get_json() is not None:
        print(json.dumps(result.get_json(), indent=2))
    else:
        print("No JSON result found.", flush=True)
        print(result.get_text(), flush=True)


if __name__ == "__main__":
    main()
