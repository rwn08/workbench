import argparse
import os
from pprint import pprint

import urllib3

from glassuisettings import populate_missing_testrails_params
from robot_suite_file import RobotSuiteFile
from robot_testrails_utils import check_folder_exists_and_writeable
from testrail_utils import TestRailApis, find_project_by_name, find_named_section_id_from_sections, \
    find_child_sections_by_parent_id, TestRailsSection

# FIXME: When creating new files - Check for existing cases.

# Config defaults
TESTRAIL_URL = 'https://testrail.slb.sky/'
PROJECT_NAME = 'Cherry'


class RobotSuiteFiles(dict):
    """
    A dictionary-like class to hold RobotSuiteFile objects.
    It allows easy access to RobotSuiteFile objects by their section names.
    """

    def __init__(self):
        super().__init__()

    def add(self, section_name, robot_suite_file):
        self[section_name] = robot_suite_file

    def __str__(self):
        return f"RobotSuiteFiles({len(self)})"

    def load_files(self, output_folder):
        for filename in os.listdir(output_folder):
            if filename.endswith('.robot'):
                section_name = filename[:-6]  # Remove the .robot extension
                # section_name = section_name.replace("_", " ")
                print(f"Section name: {section_name} from filename: {filename}")
                robot_file_path = os.path.join(output_folder, filename)
                self[section_name] = RobotSuiteFile.load_robot_file(robot_file_path)
                print(f"Found existing robot file for section '{section_name}'")

    def save_soiled_files(self):
        # Write any changed robot files back to disk
        for robot_suite_file in self.values():
            if robot_suite_file.is_soiled():
                print(f"  Saving soiled robot file: {robot_suite_file.path}")
                robot_suite_file.save_robot_file()

    def find_suite_and_case_by_id(self, case_id):
        """
        Find a case by its TestRail case ID across all RobotSuiteFiles.
        :param case_id: The TestRail case ID to search for.
        :return: The RobotFileTestCase object if found, otherwise None.
        """
        for robot_suite_file in self.values():
            test_case = robot_suite_file.get_case_by_id(case_id)
            if test_case:
                return robot_suite_file, test_case
        return None, None


def main():
    example = """
    Example usage:
        python tr_to_robot_cli.py -u your.email@sky.uk -k your_testrails_api_key --project Cherry --run "Rich Robot Tests" -f ~/dev/robot_dev_qa/Tests

    url, user and key can also be set in the glass_ui_settings.json file.
    If not provided, the script will attempt to load them from the settings file.
        """

    parser = argparse.ArgumentParser(prog="tr_to_robot_cli",
                                     epilog=example,
                                     description="Scrape TestRails Test Cases for a given Project and Run.\nBy default, once uploaded the output file will be renamed output_uploaded.xml (see -n option to disable).\n",
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    # Add optional arguments for IP address and alias
    parser.add_argument("-l", "--url", help=f"The address of the TestRails instance. (default: {TESTRAIL_URL})",
                        required=False)
    parser.add_argument("-u", "--user", help="TestRails user or email.", required=False)
    parser.add_argument("-k", "--key", help="TestRails API key.", required=False)
    parser.add_argument("-p", "--project", help=f"TestRails project name. (default: {PROJECT_NAME})", required=False,
                        default=PROJECT_NAME)
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose output.", required=False)
    parser.add_argument("-f", "--folder", help="Path to create any new Robot test files.", required=False,
                        default=".")
    parser.add_argument("-t", "--template", help="Path to Robot template files (to base new tests upon).",
                        required=False,
                        default="./_template.robot")
    parser.add_argument("-s", "--section",
                        help="The (top level) section name from the TestRails test tree to extract tests (e.g. 'Cherry sanity test plan').",
                        required=True)
    parser.add_argument("-d", "--dryrun", action="store_true", help="Dryrun - don't upload.", required=False)
    parser.add_help = True  # Enable the default help option
    args = parser.parse_args()

    # If no arguments are provided, show the help message
    if len(os.sys.argv) == 1:
        print("No arguments provided. Use -h or --help for usage information.")
        parser.print_help()
        return

    print("Starting tr_to_robot_cli...")

    output_folder = os.path.expanduser(args.folder)

    # Create output folder
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Created output folder: {output_folder}")

    if not check_folder_exists_and_writeable(output_folder):
        return

    print(f"Creating Robot test files in folder: {output_folder}")

    if args.verbose:
        print(f"  Current working directory: {os.getcwd()}")
        print(f"  Script path: {os.path.abspath(__file__)}")
        print(f"  Script directory: {os.path.dirname(os.path.abspath(__file__))}")
        print(f"  Script name: {os.path.basename(__file__)}")
        print(f"  Args: {os.sys.argv}")
        print(f"  Parsed args: {args}\n")

    url = args.url
    user = args.user
    key = args.key

    project_name = args.project
    section_name = args.section

    if not url or not user or not key:
        # Load config from environment variables or settings
        print("TestRails url, user or API key missing - using glass_ui_settings.json.")
        url, user, key = populate_missing_testrails_params(url, user, key)

        if not url:
            url = TESTRAIL_URL
            print(f"Using default TestRails URL: {url}")

        if not user or not key:
            print("Error: TestRails user and API key are required.")
            print("You can provide them via command line arguments or set them in glass_ui_settings")
            return
        print(f"Using TestRails URL: {url}, User: {user}")

    # Check TestRails
    client = TestRailApis(url, user, key)

    accessible = client.is_accessible()
    print(f"Accessible: {accessible}")
    if not accessible:
        print(f"Error accessing TestRail: {client.access_error}")
        print("Please check your TestRails URL, user, and API key. Also VPN connection may be required.")
        return
    access_error = client.access_error

    projects = client.get_projects()
    cherry_project = find_project_by_name(projects, project_name)
    cherry_project_id = cherry_project['id']

    sections = client.get_sections(cherry_project_id)
    if args.verbose:
        pprint(sections)

    target_top_level_section = section_name

    target_section_id = find_named_section_id_from_sections(sections, target_top_level_section)

    child_sections = find_child_sections_by_parent_id(sections, target_section_id)

    print(f"Child sections of '{target_top_level_section}':")
    for child in child_sections:
        print(f"  - {child['name']} (ID: {child['id']})")

    ...

    # Load robot template file
    template = None
    template_path = args.template
    template_path = os.path.expanduser(template_path)
    template_path = os.path.normpath(template_path)
    # if not os.path.isabs(template_path):
    #     # If the template path is not absolute, make it relative to the script directory
    #     script_dir = os.path.dirname(os.path.abspath(__file__))

    print(f"Loading Robot template from: {template_path}")

    if os.path.exists(template_path):
        template = RobotSuiteFile.load_robot_file(template_path)
        print(f"Loaded template: {template}")
        ...
    else:
        print(f"Template file not found: {template_path}")
        return

    # Create a dictionary of sections for easy access
    section_dictionary = {section['id']: TestRailsSection(section['name'], section['id'], section) for section in
                          child_sections}

    cases = client.get_cases(cherry_project_id)
    # pprint(cases)

    for case in cases:
        case_id = case['id']
        case_title = case['title']
        section_id = case['section_id']

        section = section_dictionary.get(section_id)
        if section:
            section.add_case(case)
            section_name = section.name

            print(f"Case ID: {case_id}, Title: {case_title}, Section: {section_name}")

    # Open the robot files found in the output folder
    if not os.path.exists(output_folder):
        print(f"Output folder does not exist: {output_folder}")
        return
    if not os.path.isdir(output_folder):
        print(f"Output folder is not a directory: {output_folder}")
        return

    print(f"Output folder exists and is a directory: {output_folder}")
    if args.verbose:
        print(f"Section dictionary: {section_dictionary}")

    robot_files = RobotSuiteFiles()
    robot_files.load_files(output_folder)

    # Create robot file for each child section
    for key, section in section_dictionary.items():
        section_id = section.json_data['id']
        section_name = section.json_data['name'].replace(" ", "_").replace("/", "_")
        robot_file_path = os.path.join(output_folder, f"{section_name}.robot")

        # Check if the file already exists
        if os.path.exists(robot_file_path):
            print(f"File already exists: {robot_file_path}")
            if args.dryrun:
                print("Dry run - skipping file creation.")
                continue
            else:
                print("Updating existing file.")

                if section_name in robot_files:
                    print(f"  Updating existing section '{section_name}'")
                    robot_suite_file = robot_files[section_name]
                    # Update the existing file with new cases
                    for case in section.cases:
                        case_id = case['id']
                        matched_case = robot_suite_file.get_case_by_id(case_id)
                        if matched_case:
                            print(f"  Case ID: {case_id} already exists in the robot file.")
                        else:
                            # Can the case be found in any file?
                            found_suite, found_case = robot_files.find_suite_and_case_by_id(case_id)
                            if found_suite:
                                print(f"  Case ID: {case_id} found in another file: {found_suite.path}")
                                continue
                            robot_suite_file.add_case_to_file(case)
                else:
                    print(f"  Section file missmatch: section_name'{section_name}', ")
        else:
            print(f"Creating robot file: {robot_file_path}")
            section.create_robot_suite_file_from_section(robot_file_path, template)

    robot_files.save_soiled_files()


if __name__ == '__main__':
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)  # Disable SSL warnings for TestRail API
    main()
