import argparse
import os.path

import urllib3

from robot_testrails_utils import upload_robot_results_to_testrail, rename_output_file, check_file_exists_and_readable
from robot_utils import RobotTestOutputResults
from testrail_utils import TestRailApis, find_run_by_name

# Config defaults
TESTRAIL_URL = 'https://testrail.slb.sky/'
PROJECT_NAME = 'Cherry'


def main():
    example = """
    Example usage:
        python robot_to_trcli.py -u your.email@sky.uk -k your_testrails_api_key --project Cherry --run "Rich Robot Tests" -f ~/dev/robot_dev_qa/Tests/Resultsuite/output.xml
        """

    parser = argparse.ArgumentParser(prog="robot_to_trcli",
                                     epilog=example,
                                     description="Upload Robot results (output.xml) to TestRails.\nBy default, once uploaded the output file will be renamed output_uploaded.xml (see -n option to disable).\n",
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    # Add optional arguments for IP address and alias
    parser.add_argument("-l", "--url", help=f"The address of the TestRails instance. (default: {TESTRAIL_URL})",
                        required=False, default=TESTRAIL_URL)
    parser.add_argument("-u", "--user", help="TestRails user or email.", required=False)
    parser.add_argument("-k", "--key", help="TestRails API key.", required=False)
    parser.add_argument("-p", "--project", help="TestRails project name.", required=False,
                        default=PROJECT_NAME)
    parser.add_argument("-r", "--run", help="TestRails run name.", required=False)
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose output.", required=False)
    parser.add_argument("-n", "--norename", action="store_true", help="Suppress renaming processed output.xml file.",
                        required=False)
    parser.add_argument("-f", "--file", help="Path to the Robot output.xml file.", required=False,
                        default="./output.xml")
    parser.add_argument("-d", "--dryrun", action="store_true", help="Dryrun - don't upload.", required=False)
    parser.add_help = True  # Enable the default help option
    args = parser.parse_args()

    # If no arguments are provided, show the help message
    if len(os.sys.argv) == 1:
        print("No arguments provided. Use -h or --help for usage information.")
        parser.print_help()
        return

    print("Starting robot_to_trcli...")

    path = os.path.expanduser(args.file)
    print(f"Loading robot output file from: {path}")

    if not check_file_exists_and_readable(path):
        return

    if args.verbose:
        print(f"  Current working directory: {os.getcwd()}")
        print(f"  Script path: {os.path.abspath(__file__)}")
        print(f"  Script directory: {os.path.dirname(os.path.abspath(__file__))}")
        print(f"  Script name: {os.path.basename(__file__)}")
        print(f"  Args: {os.sys.argv}")
        print(f"  Parsed args: {args}\n")

    test_results = RobotTestOutputResults.from_xml_file(path)
    test_result_cases = test_results.get_all_test_cases()

    url = args.url
    user = args.user
    key = args.key

    project_name = args.project
    run_name = args.run
    if not user or not key:
        # Load config from environment variables or settings
        print("TestRails user or API key missing - using glass_ui_settings.json.")
        url, user, key = populate_missing_testrails_params(url, user, key)

        if not user or not key:
            print("Error: TestRails user and API key are required.")
            print("You can provide them via command line arguments or set them in glass_ui_settings")
            return
        print(f"Using TestRails URL: {url}, User: {user}")

    # Check TestRails
    client = TestRailApis(url, user, key)

    accessible = client.is_accessible()
    if not accessible:
        print(f"Error accessing TestRail: {client.access_error}")
        return

    # Fetch the project ID from the project name
    project_id = client.get_project_id_from_project_name(project_name)
    if project_id is None:
        print(f"Project '{project_name}' not found.")
        return

    runs = client.get_runs(project_id)
    automation_run = find_run_by_name(runs, run_name)

    suite_id = automation_run['suite_id']

    project_cases = client.get_cases(project_id, suite_id=suite_id)

    run_id = automation_run['id']
    upload_robot_results_to_testrail(test_result_cases, project_cases, client, run_id, dry_run=args.dryrun)

    if not args.norename:
        # Rename the output file to indicate it has been uploaded
        new_path = rename_output_file(path)
        print(f"Renamed output file: {new_path}")


def populate_missing_testrails_params(url, user, key) -> (str, str, str):
    """
    Populates missing TestRails parameters from glass_UI_settings.json.
    """
    from glassuisettings import GlassUiSettings
    from glassuisettings import get_testrail_config_from_settings
    settings = GlassUiSettings.get_default()
    if not settings:
        print("Error: GlassUiSettings not found. Please ensure the settings file exists.")
        return url, user, key
    url1, user1, key1 = get_testrail_config_from_settings(settings)
    if not url:
        url = url1
    if not user:
        user = user1
    if not key:
        key = key1
    return url, user, key


if __name__ == '__main__':
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)  # Disable SSL warnings for TestRail API
    main()
