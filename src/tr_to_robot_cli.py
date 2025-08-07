import argparse
import os
from pprint import pprint
from tkinter import *

import urllib3

import json_utils
from glassuisettings import populate_missing_testrails_params
from robot_testrails_utils import check_folder_exists_and_writeable
from testrail import *
import codecs

from testrail_utils import TestRailStatus, TestRailApis, find_project_by_name, find_run_by_name, \
    find_named_section_id_from_sections, find_child_sections_by_parent_id

# XXX: Add the case ingest
# FIXME: Check for existing cases and update them if they exist, otherwise create new ones.

# Config defaults
TESTRAIL_URL = 'https://testrail.slb.sky/'
PROJECT_NAME = 'Cherry'


class RobotTestCase:
    """
    Represents a Robot Framework test case.
    """

    PARSING_STEP = "Step"
    PARSING_DOC = "Doc"

    def __init__(self, name, tags=None, documentation=None, steps=None, expected=None):
        self.name = name
        self.tags = tags if tags else []
        self.documentation = documentation if documentation else ""
        self.steps = steps if steps else []
        self.expected = expected if expected else ""

    def __str__(self):
        return f"RobotTestCase(name={self.name}, tags={self.tags})"

    def to_robot_string(self):
        """
        Converts the test case to a Robot Framework string representation.

        :return: A string representing the Robot Framework test case.
        """
        result = []
        result.append(f"{self.name}")
        if self.tags:
            result.append(f"  [Tags]    {'    '.join(self.tags)}")
        if self.documentation:
            result.append(f"  [Documentation]  {self.documentation}")
        if self.steps:
            result.append("  ...  Steps:")
            for step in self.steps:
                result.append(f"  ...  {step}")
        if self.expected:
            result.append(f"  ...  Expected: {self.expected}")
        result.append("  No Operation")
        return '\n'.join(result)

    def line_handler(self, line):
        """
        Handles a line of text to extract test case information.

        :param line: A line of text from the Robot Framework file.
        """
        # This method can be extended to parse specific lines and extract information
        # For now, it just returns the line as is
        return line.strip()


class RobotSuiteFile:
    """
    Represents a Robot Framework file.
    """

    def __init__(self, header_lines, test_case_lines):
        self.header_lines = header_lines
        self.test_case_lines = test_case_lines

    def __str__(self):
        return f"RobotSuiteFile(header={len(self.header_lines)} lines, test_cases={len(self.test_case_lines)} lines)"

    def line_landler(self, line):
        """
        FIXME: Handles a line of text to extract information from the Robot Framework file.

        :param line: A line of text from the Robot Framework file.
        :return: The processed line.
        """
        # This method can be extended to parse specific lines and extract information
        # For now, it just returns the line as is
        return line.strip()

    @staticmethod
    def load_robot_file(file_path):
        """
        Loads a Robot Framework suite from a file.

        :param file_path: Path to the template file.
        :return: RobotSuiteFile object containing header and test case lines.
        """
        header_lines = []
        test_case_lines = []
        in_test_case = False

        with codecs.open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                if in_test_case:
                    test_case_lines.append(line)
                else:
                    header_lines.append(line)

                # Check for entering test case section
                if not in_test_case:
                    in_test_case = RobotSuiteFile.is_test_case_header(line)

        return RobotSuiteFile(header_lines, test_case_lines)

    @staticmethod
    def is_test_case_header(line):
        result = False
        if line.strip().lower().replace(" ", "").startswith('***testcases'):
            result = True
        return result


class RobotSection:
    """
    Represents a section in a Robot Framework test database.
    This is the JSON blob that was returned from the TestRail REST API for a section.
    """

    def __init__(self, name, section_id: int, json_data=None):
        self.name = name
        self.section_id = section_id
        self.json_data = json_data if json_data else {}
        self.cases = []  # List of cases in this section

    def __str__(self):
        return f"RobotSection(name={self.name}, id={self.section_id})"

    def add_case(self, case):
        """
        Adds a test case to this section.

        :param case: The test case to add.
        """
        self.cases.append(case)


def indent_text(text: str, indent: int = 2, prefix='') -> str:
    """
    Indents each line of the given text by a specified number of spaces.

    :param prefix:
    :param text: The text to indent.
    :param indent: The number of spaces to indent each line.
    :return: The indented text.
    """
    if not text:
        return ""
    return '\n'.join((' ' * indent) + prefix + line for line in text.splitlines())


def append_indented_text(result: list[str], text: str, indent: int = 2, prefix='') -> None:
    """
    Appends indented text to the result list.

    :param result: The list to append the indented text to.
    :param text: The text to indent and append.
    :param indent: The number of spaces to indent each line.
    :param prefix: A prefix to add before each line.
    """
    if not text:
        return
    indented_text = indent_text(text, indent, prefix)
    result.append(indented_text)


def case_to_robot_case(case):
    """
    Converts a TestRail case to a Robot Framework test case string.

    :param case: The TestRail case dictionary.
    :return: A string representing the Robot Framework test case.
    """
    result: list[str] = []
    if not case:
        return ""

    result.append(f"{case['title']}")
    result.append(f"  [Tags]    case:C{case.get('id', '')}    TODO    robot:skip")
    result.append(f"  [Documentation]  {case.get('custom_purpose', '')}")
    append_indented_text(result, case.get('custom_preconds', ''), 2, '...  ')
    result.append(f"  ...  Steps:")
    append_indented_text(result, case.get('custom_steps', ''), 2, '...  ')
    append_indented_text(result, case.get('custom_expected', ''), 2, '...  ')
    result.append(f"  No Operation")
    result.append(f"\n")
    return '\n'.join(result)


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
    if not os.path.isabs(template_path):
        # If the template path is not absolute, make it relative to the script directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        template_path = os.path.join(script_dir, template_path)
    template_path = os.path.expanduser(template_path)
    template_path = os.path.normpath(template_path)

    print(f"Loading Robot template from: {template_path}")

    if os.path.exists(template_path):
        template = RobotSuiteFile.load_robot_file(template_path)
        print(f"Loaded template: {template}")
        ...
    else:
        print(f"Template file not found: {template_path}")
        return

    # Create a dictionary of sections for easy access
    section_dictionary = {section['id']: RobotSection(section['name'], section['id'], section) for section in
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
                # TODO: Patch the existing file
                print("Updating existing file. [FIXME: Implement this feature]")
                continue

        with open(robot_file_path, 'w', encoding='utf-8') as f:
            # Write header lines from template
            if template:
                f.writelines(template.header_lines)

                for case in section.cases:
                    robot_case = case_to_robot_case(case)
                    f.write(robot_case + "\n")

        print(f"Created robot file: {robot_file_path}")

    ...


if __name__ == '__main__':
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)  # Disable SSL warnings for TestRail API
    main()
