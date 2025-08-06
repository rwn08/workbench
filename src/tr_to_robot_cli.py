import os
from pprint import pprint
from tkinter import *

import urllib3

import json_utils
from testrail import *
import codecs

from testrail_utils import TestRailStatus, TestRailApis, find_project_by_name, find_run_by_name, \
    find_named_section_id_from_sections, find_child_sections_by_parent_id


class RobotFile:
    """
    Represents a Robot Framework test file.
    """

    def __init__(self, name, file_path):
        self.name = name
        self.file_path = file_path

    def __str__(self):
        return f"RobotFile(name={self.name}, path={self.file_path})"

    def load(self):
        """
        Loads the Robot Framework file content.

        :return: List of lines in the Robot Framework file.
        """
        with codecs.open(self.file_path, 'r', encoding='utf-8') as f:
            return f.readlines()


class RobotTemplate:
    """
    Represents a Robot Framework template file.
    """

    def __init__(self, header_lines, test_case_lines):
        self.header_lines = header_lines
        self.test_case_lines = test_case_lines

    def __str__(self):
        return f"RobotTemplate(header={len(self.header_lines)} lines, test_cases={len(self.test_case_lines)} lines)"

    @staticmethod
    def load_robot_template(template_path):
        """
        Loads a Robot Framework template from a file.

        :param template_path: Path to the template file.
        :return: RobotTemplate object containing header and test case lines.
        """
        header_lines = []
        test_case_lines = []
        in_test_case = False

        with codecs.open(template_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                if in_test_case:
                    test_case_lines.append(line)
                else:
                    header_lines.append(line)

                # Check for entering test case section
                if not in_test_case:
                    in_test_case = RobotTemplate.is_test_case_header(line)

        return RobotTemplate(header_lines, test_case_lines)

    @staticmethod
    def is_test_case_header(line):
        result = False
        if line.strip().lower().replace(" ", "").startswith('***testcases'):
            result = True
        return result


class RobotSection:
    """
    Represents a section in a Robot Framework test file.
    This is the JSON blob that was returned from the TestRail API for a section.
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
    from glassuisettings import GlassUiSettings, get_testrail_config_from_settings

    settings: GlassUiSettings = GlassUiSettings.get_default()
    url, user, p = get_testrail_config_from_settings(settings)

    client = TestRailApis('https://testrail.slb.sky/', user, p)

    accessible = client.is_accessible()
    print(f"Accessible: {accessible}")
    access_error = client.access_error

    projects = client.get_projects()
    cherry_project = find_project_by_name(projects, "Cherry")
    cherry_project_id = cherry_project['id']

    statuses = client.get_statuses()
    pprint(statuses)

    runs = client.get_runs(cherry_project_id)
    automation_run = find_run_by_name(runs, "Rich Robot Tests")
    pprint(automation_run)

    suite_id = automation_run['suite_id']

    suites = client.get_suites(cherry_project_id)

    sections = client.get_sections(cherry_project_id, suite_id=suite_id)
    pprint(sections)

    target_top_level_section = "Cherry sanity test plan"

    target_section_id = find_named_section_id_from_sections(sections, target_top_level_section)

    child_sections = find_child_sections_by_parent_id(sections, target_section_id)

    print(f"Child sections of '{target_top_level_section}':")
    for child in child_sections:
        print(f"  - {child['name']} (ID: {child['id']})")

    ...

    # Load robot template file
    template = None
    template_path = '/Users/rwn08/dev/robot_dev_qa/Tests/_template.robot'

    if os.path.exists(template_path):
        template = RobotTemplate.load_robot_template(template_path)
        print(f"Loaded template: {template}")
        ...

    # Create output folder
    output_folder = '/Users/rwn08/dev/robot_dev_qa/Tests/robot_auto_templates'
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Created output folder: {output_folder}")

    # Create a dictionary of sections for easy access
    section_dictionary = {section['id']: RobotSection(section['name'], section['id'], section) for section in
                          child_sections}

    cases = client.get_cases(cherry_project_id, suite_id=suite_id)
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
