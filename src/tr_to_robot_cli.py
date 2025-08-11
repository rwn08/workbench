import argparse
import codecs
import os
from pprint import pprint

import urllib3

import string_utils
from glassuisettings import populate_missing_testrails_params
from robot_testrails_utils import check_folder_exists_and_writeable, case_to_robot_case
from robot_utils import tag_to_test_case_id
from testrail_utils import TestRailApis, find_project_by_name, find_named_section_id_from_sections, \
    find_child_sections_by_parent_id, TestRailsSection

# FIXME: Check for existing cases and update them if they exist.

# Config defaults
TESTRAIL_URL = 'https://testrail.slb.sky/'
PROJECT_NAME = 'Cherry'


class RobotTestCase:
    """
    Represents a Robot Framework test case.
    """

    PARSING_STEP = "Step"
    PARSING_DOC = "Doc"

    def __init__(self, name, tags=None):
        self.name = name
        self.tags = tags
        self.lines = []
        self.case_id = -1  # Optional: to store TestRail case ID if applicable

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
        result.extend(self.lines)
        return '\n'.join(result)

    def line_handler(self, line) -> bool:
        """
        Handles a line of text to extract test case information.

        :param line: A line of text from the Robot Framework file.
        """
        # This method can be extended to parse specific lines and extract information
        # For now, it just returns the line as is
        is_tags = False

        # Special case for [Tags] line
        if self.tags is None:
            self.tags = self.extract_tags(line)
            if self.tags is not None:
                self.case_id = self.get_case_id_from_tags(self.tags)
                is_tags = True

        if not is_tags:
            self.lines.append(line)
        return True  # Indicate that the line was processed

    @staticmethod
    def get_case_id_from_tags(tags: list[str]) -> int:
        """
        Extracts the TestRail case ID from the tags.

        :param tags: List of tag strings.
        :return: The TestRail case ID if found, otherwise -1.
        """
        for tag in tags:
            case_id = tag_to_test_case_id(tag)
            if case_id > 0:
                return case_id
        return -1

    @staticmethod
    def extract_tags(line: str) -> list[str] | None:
        import re
        """
        Extracts tags from a Robot Framework [Tags] line.

        :param line: The line to parse.
        :return: List of tag strings, or None if not a [Tags] line.
        """
        match = re.match(r'^\s*\[Tags\](\s+.+)$', line)
        if not match:
            return None
        tags_str = match.group(1)
        return [tag for tag in re.split(r'\s{2,}', tags_str.strip()) if tag]


class RobotSuiteFile:
    """
    Represents a Robot Framework file.
    """

    def __init__(self, path):
        """
        Initializes a RobotSuiteFile object.
        :param path:
        """
        self.path = path
        self.header_lines = []
        self.test_cases = []
        self.current_test_case = None
        self.soiled = False  # Flag to indicate if the file has been modified

    def __str__(self):
        return f"RobotSuiteFile(header={len(self.header_lines)} lines, test_cases={len(self.test_cases)})"

    def line_handler(self, line) -> bool:
        """
        Adds a line from the Robot Framework file.
        :param line: A line of text from the Robot Framework file.
        :return: True if the line was added successfully - always True.
        """
        self.header_lines.append(line)
        return True

    def get_case_by_id(self, case_id: int) -> RobotTestCase | None:
        """
        Retrieves a test case by its TestRail case ID.

        :param case_id: The TestRail case ID to search for.
        :return: The RobotTestCase object if found, otherwise None.
        """
        for test_case in self.test_cases:
            if test_case.case_id == case_id:
                return test_case
        return None

    def import_from_lines(self, lines):
        """
        Imports lines into the RobotSuiteFile object.

        :param lines: A list of lines to import.
        """
        in_test_cases = False
        line_handler = self.line_handler
        self.current_test_case = None

        for line in lines:

            line_consumed = False

            if in_test_cases and string_utils.line_starts_with_printable_text(line):
                # New test case
                self.current_test_case = RobotTestCase(line.strip())
                line_consumed = True
                self.test_cases.append(self.current_test_case)
                line_handler = self.current_test_case.line_handler

            if not line_consumed:
                line_consumed = line_handler(line.rstrip())

            if not line_consumed:
                print(f"Warning: Line not consumed: {line}")

            # Check for entering test case section
            if not in_test_cases:
                in_test_cases = RobotSuiteFile.is_test_case_header(line)

    @staticmethod
    def load_robot_file(file_path):
        """
        Loads a Robot Framework suite from a file.

        :param file_path: Path to the template file.
        :return: RobotSuiteFile object containing header and test case lines.
        """
        result = RobotSuiteFile(file_path)

        with codecs.open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            result.import_from_lines(lines)

        return result

    def save_robot_file(self, file_path=None):
        """
        Saves the Robot Framework suite to a file.

        :param file_path: Optional path to save the file. If None, uses the original path.
        """
        if file_path is None:
            file_path = self.path

        with codecs.open(file_path, 'w', encoding='utf-8') as f:
            for line in self.header_lines:
                f.write(line + '\n')
            for test_case in self.test_cases:
                f.write(test_case.to_robot_string() + '\n')

        print(f"Robot suite saved to {file_path}")
        self.soiled = False

    def is_soiled(self):
        """
        Checks if the Robot suite file has been modified since it was loaded or last saved.

        :return: True if the file has been modified, otherwise False.
        """
        return self.soiled

    def mark_as_soiled(self):
        """
        Marks the Robot suite file as modified.

        This should be called whenever the file is changed, so it can be saved later.
        """
        self.soiled = True

    @staticmethod
    def is_test_case_header(line):
        result = False
        if line.strip().lower().replace(" ", "").startswith('***testcases'):
            result = True
        return result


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

    robot_files = {}
    for filename in os.listdir(output_folder):
        if filename.endswith('.robot'):
            section_name = filename[:-6]  # Remove the .robot extension
            # section_name = section_name.replace("_", " ")
            print(f"Section name: {section_name} from filename: {filename}")
            robot_file_path = os.path.join(output_folder, filename)
            robot_files[section_name] = RobotSuiteFile.load_robot_file(robot_file_path)
            print(f"Found existing robot file for section '{section_name}'")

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

                if section_name in robot_files:
                    print(f"  Updating existing section '{section_name}'")
                    robot_suite_file = robot_files[section_name]
                    # Update the existing file with new cases
                    for case in section.cases:
                        matched_case = robot_suite_file.get_case_by_id(case['id'])
                        if matched_case:
                            print(f"  Case ID: {case['id']} already exists in the robot file.")
                        else:
                            print(f"  Adding - Case ID: {case['id']}, Title: {case['title']}")
                            robot_case_text = case_to_robot_case(case)
                            robot_case = RobotTestCase(case['title'])
                            robot_case_lines = robot_case_text.split('\n')
                            for line in robot_case_lines:
                                robot_case.line_handler(line.rstrip())
                            robot_suite_file.test_cases.append(robot_case)
                            robot_suite_file.mark_as_soiled()
                else:
                    print(f"  Section file missmatch: section_name'{section_name}', ")
        else:
            section.create_robot_suite_file_from_section(robot_file_path, template)

        print(f"Created robot file: {robot_file_path}")

    # Write any changed robot files back to disk
    for robot_suite_file in robot_files.values():
        if robot_suite_file.is_soiled():
            print(f"  Saving soiled robot file: {robot_suite_file.path}")
            robot_suite_file.save_robot_file()
    ...


if __name__ == '__main__':
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)  # Disable SSL warnings for TestRail API
    main()
