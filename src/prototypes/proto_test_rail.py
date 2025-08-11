import os
from pprint import pprint
from tkinter import *

import json_utils
from testrail import *
import codecs

from testrail_utils import TestRailStatus, TestRailApis, find_project_by_name, find_run_by_name, \
    find_named_section_id_from_sections, find_child_sections_by_parent_id


# -List projects
# -Project -> Runs (or create new one)
# Run -> Cases
# -Case -> Attachments (script)

# Script (with Case ID) -> Add/update to case ID (with Run ID)

class RobotTemplate:
    """
    Represents a Robot Framework template file.
    """

    def __init__(self, header_lines, test_case_lines):
        self.header_lines = header_lines
        self.test_case_lines = test_case_lines

    def __str__(self):
        return f"RobotSuiteFile(header={len(self.header_lines)} lines, test_cases={len(self.test_case_lines)} lines)"

    @staticmethod
    def load_robot_template(template_path):
        """
        Loads a Robot Framework template from a file.

        :param template_path: Path to the template file.
        :return: RobotSuiteFile object containing header and test case lines.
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
                if not in_test_case and line.strip().lower().replace(" ", "").startswith('***testcases'):
                    in_test_case = True

        return RobotTemplate(header_lines, test_case_lines)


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


def case_to_robot_case(case):
    """
    Converts a TestRail case to a Robot Framework test case string.

    :param case: The TestRail case dictionary.
    :return: A string representing the Robot Framework test case.
    """
    result = []

    result.append(f"{case['title']}\n" \
                  f"  [Documentation]  {case.get('custom_preconds', '')}\n" \
                  f"  [Tags]  {case.get('custom_purpose', '')}\n" \
                  f"  # Steps: {case.get('custom_steps', '')}\n" \
                  f"  # Expected: {case.get('custom_expected', '')}\n")
    return result.join('')


if __name__ == '__main__':
    root = Tk()
    root.title("Testrail test")
    root.geometry("250x600")

    # name = "richard.wakelin2@sky.uk"
    # This could be your password OR API key (recommended to set one up - remember to hit 'save').
    # NOTE: Do not check in this file with the password
    # p = "your_password_or_api_key_here"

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

    # case = client.send_get('get_case/4022258')
    # pprint(case)

    statuses = client.get_statuses()
    pprint(statuses)

    # ****** Delete a run - DISABLE after testing! ******
    # result = client.delete_run(18840)
    # print(f"Deleted run 19102: {result}")
    # exit()

    # Very verbose
    # case_fields = client.get_case_fields()
    # print("Case fields\n")
    # pprint(case_fields)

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

    # if target_section_id is not None:
    #     # Find child sections
    #     child_sections = []
    #     for section in sections:
    #         if section['parent_id'] == target_section_id:
    #             child_sections.append(section)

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

    # Create robot file for each child section
    for section in child_sections:
        section_id = section['id']
        section_name = section['name'].replace(" ", "_").replace("/", "_")
        robot_file_path = os.path.join(output_folder, f"{section_name}.robot")

        with open(robot_file_path, 'w', encoding='utf-8') as f:
            # Write header lines from template
            if template:
                f.writelines(template.header_lines)

            # Write test cases for the section
            f.write(f"Section: {section_name}\n")
            f.write(f"    [Documentation]  Tests for section {section_name}\n")
            f.write(f"    [Tags]  {section_name}\n")
            f.write(f"    # Add your test steps here\n")

        print(f"Created robot file: {robot_file_path}")

    ...

    """
    {'id': 4042073, 'title': 'Apps shall have access audio in the device', 'section_id': 407884, 'template_id': 1, 'type_id': 7, 'priority_id': 3, 'milestone_id': None, 'refs': 'Manual', 'created_by': 148, 'created_on': 1687432986, 'updated_by': 182, 'updated_on': 1722596087, 'estimate': None, 'estimate_forecast': None, 'suite_id': 3118, 'display_order': 1, 'is_deleted': 0, 'custom_test_status': 0, 'custom_last_reviewed': None, 'custom_review_assign': None, 'custom_sdk': None, 'custom_qa_testers': None, 'custom_automation_id': None, 'custom_purpose': 'Apps shall have access audio in the device', 'custom_preconds': '1. Cherry is connected with Llama and paired\r\n2. On-boarding is done', 'custom_steps': '3. All Cherry apps should be able to generate the audio.\r\nUser should be able to hear proper audio without the below issues :\r\n\r\na) Clear audio\r\nb) Echo\r\nc) Latency/Delay', 'custom_expected': 'All the mentioned functionalities should work fine.. Audio should be clear without the mentioned issues.', 'custom_steps_separated': None, 'custom_mission': None, 'custom_goals': None, 'custom_observed_issues': None, 'custom_hw_platform': [], 'custom_country_code': [1]}
    
    """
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

    ...

    # Rich automation experiments 09/12/2024 (R18720)
    # C4061791 AutomationTest1
    # C4061792	AutomationTest2
    # C4061793 AutomationTest3

    # add_result_for_case/{run_id}/{case_id}
    result = client.send_post(
        'add_result_for_case/18720/4061796',
        {'status_id': TestRailStatus.Blocked, 'comment': 'Workbench test - blocked', 'version': '1.0.0',
         'elapsed': '1m 2s'}
    )
    pprint(result)

    # id = json_utils.get_json_node(result, 'id')
    # result = client.send_post(
    #     'add_attachment_to_result/' + str(id),
    #     '/Users/rwn08/Downloads/glass_workbench_demoxxx/screenshot_20241204_15-25-50.png'
    # )

    # get_attachments_for_case/{case_id}&limit={limit}&offset={offset}
    """
    [{'case_id': 4061796, 'created_on': 1733831139, 'id': 1536343, 'name': 'as_mute_state.json', 'project_id': 12, 'result_id': None, 'size': 689, 'user_id': 182}]
    """
    result3 = client.send_get(
        'get_attachments_for_case/4061796'
    )
    print(result3)

    result4 = client.send_get(
        'get_attachment/1536343',
        filepath="/Users/rwn08/dev/python_logtools/example_scripts/downloaded___as_mute_state.json"
    )

    # NOT working - 404
    # vars = client.get_variables(12)
    # print(f"Vars: {vars}")

    l = Label(root, text="Hello: ")
    l.pack()

    root.mainloop()
