from enum import IntEnum

import requests.exceptions

import json_utils
import testrail
from testrail import APIClient


class TestRailStatus(IntEnum):
    """
    TestRail status codes
    NOTE: Untested is not a valid status code for updates
    """
    Passed = 1
    Blocked = 2
    Untested = 3
    Retest = 4
    Failed = 5


def find_project_by_name(projects, name):
    """
    Search the raw projects list for a project with the given name.
    @param projects:
    @param name: Case insensitive match
    @return:
    """
    if not projects:
        return None

    lower_name = name.lower()
    for project in projects:
        proj_name = project.get('name')
        if proj_name.lower() == lower_name:
            return project
    return None


def find_project_by_id(projects, id: int):
    """
    Search the raw projects list for a project with the given id.
    @param projects:
    @param id:
    @return:
    """
    if not projects:
        return None

    for project in projects:
        if project.get('id') == id:
            return project
    return None


def find_run_by_name(runs, name, exact=False):
    """
    @param runs:
    @param name:
    @param exact: if false, will return the first run that contains the name
    @return:
    """
    if not runs:
        return None

    for run in runs:
        if exact:
            if run['name'] == name:
                return run
        else:
            if name in run['name']:
                return run
    return None


def find_run_by_id(runs, id: str | int):
    """
    Search the raw runs list for a run with the given id.
    @param runs:
    @param id:
    @return:
    """
    if not runs:
        return None

    # Stored as an int, but can be passed as a string.
    if not isinstance(id, int):
        id = int(id)

    for run in runs:
        if run.get('id') == id:
            return run
    return None


def get_project_and_suite_id_from_run(run):
    """
    Get the project and suite ID from a run object.
    @param run: The run object
    @return: tuple of (project_id, suite_id) or (None, None) if not found
    """
    if not run:
        return None, None

    project_id = run.get('id')
    suite_id = run.get('suite_id')

    return project_id, suite_id


def find_test_by_field(cases_list, field, value):
    """
    Find a test case in the list by a specific field and value.
    @param cases_list: List of cases to search
    @param field: The field to match (e.g., 'custom_automation_id')
    @param value: The value to match
    @return: The first matching case or None if not found
    """
    for case in cases_list:
        if case.get(field) == value:
            return case
    return None


def find_test_by_custom_automation_id(cases_list, custom_automation_id):
    """
    Find a test case by its custom automation ID.
    @param cases_list: List of cases to search
    @param custom_automation_id: The custom automation ID to match
    @return: The first matching case or None if not found
    """
    return find_test_by_field(cases_list, 'custom_automation_id', custom_automation_id)


def find_test_by_id(cases_list, case_id):
    """
    Find a test case by its ID.
    @param cases_list: List of cases to search
    @param case_id: The ID of the case to match
    @return: The first matching case or None if not found
    """
    return find_test_by_field(cases_list, 'id', case_id)


def get_case_id(case):
    """
    Get the case ID from a case object (cases dict JSON response).
    :param case:
    :return: id: int or None
    """
    return case.get('id', None) if isinstance(case, dict) else None


def find_named_section_id_from_sections(sections, section_name, depth=None):
    """
    Find the ID of a section by its name.
    @param sections: List of sections
    @param section_name: The name of the section to find
    @return: The ID of the section or None if not found
    """
    for section in sections:
        if depth is not None and section.get('depth') != depth:
            continue

        # Check if the section name matches
        if section.get('name') == section_name:
            return section.get('id')
    return None


def find_child_sections_by_parent_id(sections, parent_id):
    """
    Find all child sections of a given parent section ID.
    @param sections: List of sections
    @param parent_id: The ID of the parent section
    @return: List of child sections
    """
    return [section for section in sections if section.get('parent_id') == parent_id]


class TestRailResult:
    """
    TestRail result payload data structure to add a result to TestRails.
    """

    def __init__(self, status_id, comment=None, version=None, elapsed=None):
        self.data = {}
        self.data['status_id'] = status_id
        if comment:
            self.data['comment'] = comment
        if version:
            self.data['version'] = version
        if elapsed:
            self.data['elapsed'] = elapsed

    def __str__(self):
        return self.data.__str__()

    def __repr__(self):
        return self.__str__()

    def set_comment(self, comment):
        self.data['comment'] = comment

    def set_version(self, version):
        self.data['version'] = version

    def set_elapsed(self, elapsed):
        self.data['elapsed'] = elapsed

    def set_defects(self, defects):
        self.data['defects'] = defects

    def set_assignedto_id(self, assignedto_id):
        self.data['assignedto_id'] = assignedto_id

    def set_custom_step_results(self, custom_step_results):
        self.data['custom_step_results'] = custom_step_results

    @staticmethod
    def create_success():
        return TestRailResult(TestRailStatus.Passed)

    @staticmethod
    def create_failure():
        return TestRailResult(TestRailStatus.Failed)


class TestRailApis(APIClient):
    def __init__(self, url, user, password, ssl_verify=False):
        super().__init__(url, ssl_verify=ssl_verify)
        self.user = user
        self.password = password

        self.access_error = None

    def get_projects(self):
        """
        [{'id': 5, 'name': 'Home Comms_RDKB', 'announcement': 'This project is for tracking all RDKB development', 'show_announcement': False, 'is_completed': False, 'completed_on': None, 'suite_mode': 1, 'url': 'https://testrail.slb.sky/index.php?/projects/overview/5'},
        {'id': 12, 'name': 'Cherry', 'announcement': 'To be be used for Cherry v1 and later Chuck ', 'show_announcement': True, 'is_completed': False, 'completed_on': None, 'suite_mode': 1, 'url': 'https://testrail.slb.sky/index.php?/projects/overview/12'},
        {'id': 14, 'name': 'Bootloader', 'announcement': None, 'show_announcement': False, 'is_completed': False, 'completed_on': None, 'suite_mode': 1, 'url': 'https://testrail.slb.sky/index.php?/projects/overview/14'}]
        @return:
        """
        return self.send_get('get_projects')

    def get_runs(self, project_id):
        """
        [{'id': 18720, 'suite_id': 3118, 'name': 'Rich automation experiments 09/12/2024', 'description': None, 'milestone_id': None, 'assignedto_id': None, 'include_all': False, 'is_completed': False, 'completed_on': None, 'config': None, 'config_ids': [], 'passed_count': 2, 'blocked_count': 1, 'untested_count': 1, 'retest_count': 0, 'failed_count': 1, 'custom_status1_count': 0, 'custom_status2_count': 0, 'custom_status3_count': 0, 'custom_status4_count': 0, 'custom_status5_count': 0, 'custom_status6_count': 0, 'custom_status7_count': 0, 'project_id': 12, 'plan_id': None, 'created_on': 1733744294, 'updated_on': 1733821843, 'refs': None, 'created_by': 182, 'url': 'https://testrail.slb.sky/index.php?/runs/view/18720'}]

        @param project_id:
        @return:
        """
        # get_runs/{project_id}
        return self.send_get('get_runs/' + str(project_id))

    def get_run(self, run_id):
        """
        {'id': 18720, 'suite_id': 3118, 'name': 'Rich automation experiments 09/12/2024', 'description': None, 'milestone_id': None, 'assignedto_id': None, 'include_all': False, 'is_completed': False, 'completed_on': None, 'config': None, 'config_ids': [], 'passed_count': 2, 'blocked_count': 1, 'untested_count': 1, 'retest_count': 0, 'failed_count': 1, 'custom_status1_count': 0, 'custom_status2_count': 0, 'custom_status3_count': 0, 'custom_status4_count': 0, 'custom_status5_count': 0, 'custom_status6_count': 0, 'custom_status7_count': 0, 'project_id': 12, 'plan_id': None, 'created_on': 1733744294, 'updated_on': 1733821843, 'refs': None, 'created_by': 182, 'url': 'https://testrail.slb.sky/index.php?/runs/view/18720'}
        @param run_id:
        @return:
        """
        return self.send_get('get_run/' + str(run_id))

    def get_variables(self, project_id):
        """
        WARNING: Not working - I think it may be a user permission or TestRails configuration issue.
        @param project_id:
        @return:
        """
        return self.send_get('get_variables/' + str(project_id))

    def get_cases(self, project_id, suite_id=None):
        """
        [{'id': 4042073, 'title': 'Apps shall have access audio in the device', 'section_id': 407884, 'template_id': 1, 'type_id': 7, 'priority_id': 3, 'milestone_id': None, 'refs': 'Manual', 'created_by': 148, 'created_on': 1687432986, 'updated_by': 182, 'updated_on': 1722596087, 'estimate': None, 'estimate_forecast': None, 'suite_id': 3118, 'display_order': 1, 'is_deleted': 0, 'custom_test_status': 0, 'custom_last_reviewed': None, 'custom_review_assign': None, 'custom_sdk': None, 'custom_qa_testers': None, 'custom_automation_id': None, 'custom_purpose': 'Apps shall have access audio in the device', 'custom_preconds': '1. Cherry is connected with Llama and paired\r\n2. On-boarding is done', 'custom_steps': '3. All Cherry apps should be able to generate the audio.\r\nUser should be able to hear proper audio without the below issues :\r\n\r\na) Clear audio\r\nb) Echo\r\nc) Latency/Delay', 'custom_expected': 'All the mentioned functionalities should work fine.. Audio should be clear without the mentioned issues.', 'custom_steps_separated': None, 'custom_mission': None, 'custom_goals': None, 'custom_observed_issues': None, 'custom_hw_platform': [], 'custom_country_code': [1]}
        @param project_id:
        @param suite_id:
        @return:
        """
        if suite_id is None:
            return self.send_get('get_cases/' + str(project_id))

        return self.send_get('get_cases/' + str(project_id) + '&suite_id=' + str(suite_id))

    def get_tests(self, run_id):
        """
        [{'id': 4061796, 'case_id': 4042073, 'status_id': 5, 'assignedto_id': None, 'run_id': 18720, 'title': 'Apps shall have access audio in the device', 'type_id': 7, 'priority_id': 3, 'estimate': None, 'estimate_forecast': None, 'refs': 'Manual', 'milestone_id': None, 'custom_test_status': 0, 'custom_last_reviewed': None, 'custom_review_assign': None, 'custom_sdk': None, 'custom_qa_testers': None, 'custom_automation_id': None, 'custom_purpose': 'Apps shall have access audio in the device', 'custom_preconds': '1. Cherry is connected with Llama and paired\r\n2. On-boarding is done', 'custom_steps': '3. All Cherry apps should be able to generate the audio.\r\nUser should be able to hear proper audio without the below issues :\r\n\r\na) Clear audio\r\nb) Echo\r\nc) Latency/Delay', 'custom_expected': 'All the mentioned functionalities should work fine.. Audio should be clear without the mentioned issues.', 'custom_steps_separated': None, 'custom_mission': None, 'custom_goals': None, 'custom_observed_issues': None, 'custom_hw_platform': [], 'custom_country_code': [1]}]
        @param run_id:
        @return:
        """
        return self.send_get('get_tests/' + str(run_id))

    def get_statuses(self):
        """
        [{'id': 1, 'name': 'Passed', 'label': 'Passed', 'color_dark': 30, 'color_medium': 60, 'color_bright': 120, 'is_system': True, 'is_untested': False, 'is_final': True, 'is_complete': True, 'is_active': False},
        {'id': 2, 'name': 'Blocked', 'label': 'Blocked', 'color_dark': 0, 'color_medium': 0, 'color_bright': 0, 'is_system': True, 'is_untested': False, 'is_final': True, 'is_complete': True, 'is_active': False},
        {'id': 3, 'name': 'Untested', 'label': 'Untested', 'color_dark': 120, 'color_medium': 180, 'color_bright': 240, 'is_system': True, 'is_untested': True, 'is_final': False, 'is_complete': False, 'is_active': False},
        {'id': 4, 'name': 'Retest', 'label': 'Retest', 'color_dark': 255, 'color_medium': 255, 'color_bright': 255, 'is_system': True, 'is_untested': False, 'is_final': False, 'is_complete': False, 'is_active': False},
        {'id': 5, 'name': 'Failed', 'label': 'Failed', 'color_dark': 255, 'color_medium': 0, 'color_bright': 0, 'is_system': True, 'is_untested': False, 'is_final': True, 'is_complete': True, 'is_active': False}]
        @return:
        """
        return self.send_get('get_statuses')

    def is_accessible(self):
        """
        Make a minimal call to see if we can access the server.
        @return:
        """
        result = False
        self.access_error = None
        try:
            result = self.send_get('get_statuses') is not None
        except (requests.exceptions.ConnectionError, testrail.APIError) as e:
            #  Side effect - store the error in the object in case we want to provide helpful UI about the error.
            self.access_error = e
        return result

    def get_access_error(self):
        return self.access_error

    def get_attachments_for_case(self, case_id):
        """
        [{'case_id': 4061796, 'created_on': 1733831139, 'id': 1536343, 'name': 'as_mute_state.json', 'project_id': 12, 'result_id': None, 'size': 689, 'user_id': 182}]
        @param case_id:
        @return:
        """
        return self.send_get('get_attachments_for_case/' + str(case_id))

    def get_attachment(self, attachment_id, file_path):
        """
        @param attachment_id:
        @return: str: file_path
        """
        return self.send_get('get_attachment/' + str(attachment_id), file_path)

    def add_attachment_for_case(self, case_id, file_path):
        """
        @param case_id:
        @param file_path:
        @return:
        """
        return self.send_post('add_attachment_to_case/' + str(case_id), file_path)

    def add_attachment_for_result(self, result_id, file_path):
        """
        POST index.php?/api/v2/add_attachment_to_result/{result_id}

        Can raise testrail.APIError - if attachment too big or other server error.

        @param result_id:
        @param file_path:
        @return:
        """
        return self.send_post('add_attachment_to_result/' + str(result_id), file_path)

    def delete_attachment(self, attachment_id):
        """
        @param attachment_id:
        @return:
        """
        return self.send_post('delete_attachment/' + str(attachment_id), None)

    def delete_run(self, run_id, soft=1):
        """
        *** CAUTION ***
        Delete a run. If soft = 1, the run is not deleted.
        Deleting a run will delete all results and attachments associated with the run.
        @param soft: 1 = Mock (report the changes, but don't delete), 0 = Delete
        @param run_id:
        @return:
        """
        return self.send_post('delete_run/' + str(run_id), {"soft": soft})

    def get_case(self, case_id):
        """
        {'id': 4042073, 'title': 'Apps shall have access audio in the device', 'section_id': 407884, 'template_id': 1, 'type_id': 7, 'priority_id': 3, 'milestone_id': None, 'refs': 'Manual', 'created_by': 148, 'created_on': 1687432986, 'updated_by': 182, 'updated_on': 1722596087, 'estimate': None, 'estimate_forecast': None, 'suite_id': 3118, 'display_order': 1, 'is_deleted': 0, 'custom_test_status': 0, 'custom_last_reviewed': None, 'custom_review_assign': None, 'custom_sdk': None, 'custom_qa_testers': None, 'custom_automation_id': None, 'custom_purpose': 'Apps shall have access audio in the device', 'custom_preconds': '1. Cherry is connected with Llama and paired\r\n2. On-boarding is done', 'custom_steps': '3. All Cherry apps should be able to generate the audio.\r\nUser should be able to hear proper audio without the below issues :\r\n\r\na) Clear audio\r\nb) Echo\r\nc) Latency/Delay', 'custom_expected': 'All the mentioned functionalities should work fine.. Audio should be clear without the mentioned issues.', 'custom_steps_separated': None, 'custom_mission': None, 'custom_goals': None, 'custom_observed_issues': None, 'custom_hw_platform': [], 'custom_country_code': [1]}
        @param case_id:
        @return:
        """
        return self.send_get('get_case/' + str(case_id))

    def add_result_for_case(self, run_id, case_id, test_result: TestRailResult):
        """
        The data needs populating.
        e.g.
        {'status_id': TestRailStatus.Blocked, 'comment': 'Workbench test - blocked', 'version': '1.0.0',
         'elapsed': '1m 2s'}

        @param test_result:
        @param run_id:
        @param case_id:
        @return:
        """
        print(f"Adding result for case {case_id} in run {run_id}\n{test_result}")
        return self.send_post(
            'add_result_for_case/' + str(run_id) + '/' + str(case_id),
            test_result.data
        )

    # index.php?/api/v2/get_case_fields
    def get_case_fields(self):
        return self.send_get('get_case_fields')

    def update_case(self, case_id, data):
        """

        @param case_id:
        @param data: e.g. {'custom_automation_id': "Automation updated"}
        @return:
        """
        return self.send_post('update_case/' + str(case_id), data)

    def get_project_id_from_project_name(self, project_name):
        """
        Get the project ID from the project name.
        @param project_name: The name of the project
        @return: The project ID or None if not found
        """
        projects = self.get_projects()
        project = find_project_by_name(projects, project_name)
        return project['id'] if project else None

    def get_suites(self, project_id):
        """
        Get the suites for a project.
        *** NOTE: It seems that the Brentwood TestRail instance is running in single suite mode. ***
        @param project_id: The ID of the project
        @return: List of suites for the project
        """
        return self.send_get('get_suites/' + str(project_id))

    def get_plans(self, project_id):
        """
        Get the plans for a project.
        @param project_id: The ID of the project
        @return: List of plans for the project
        """
        return self.send_get('get_plans/' + str(project_id))

    def get_sections(self, project_id, suite_id=None):
        """
        Get the sections for a project or suite.
        @param project_id: The ID of the project
        @param suite_id: The ID of the suite (optional)
        @return: List of sections for the project or suite
        """
        if suite_id:
            return self.send_get(f'get_sections/{project_id}&suite_id={suite_id}')
        else:
            return self.send_get(f'get_sections/{project_id}')


class TestRailsSection:
    """
    Represents a section in a TestRails test database.
    This is the JSON blob that was returned from the TestRail REST API for a section.
    """

    def __init__(self, name, section_id: int, json_data=None):
        self.name = name
        self.section_id = section_id
        self.json_data = json_data if json_data else {}
        self.cases = []  # List of cases in this section

    def __str__(self):
        return f"TestRailSection(name={self.name}, id={self.section_id})"

    def add_case(self, case):
        """
        Adds a test case to this section.

        :param case: The test case to add.
        """
        self.cases.append(case)

    def create_robot_suite_file_from_section(self, robot_file_path, template, dedup_files=None):
        with open(robot_file_path, 'w', encoding='utf-8') as f:
            # Write header lines from template
            if template:
                from robot_testrails_utils import case_to_robot_case
                from robot_suite_file import RobotSuiteFiles

                dedup_files: RobotSuiteFiles = dedup_files if dedup_files else None

                f.writelines("\n".join(template.header_lines) + "\n")

                for case in self.cases:
                    case_id = case.get('id', '')
                    if dedup_files:
                        section, test = dedup_files.find_suite_and_case_by_id(case_id)
                        if section and test:
                            # If the case is already in the dedup files, skip it
                            print(f"Skipping case {case_id} as it is already in the {section}.robot file.")
                            continue

                    robot_case = case_to_robot_case(case)
                    f.write(robot_case + "\n")
