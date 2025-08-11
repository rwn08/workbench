import os.path
from pprint import pprint
from tkinter import *

import urllib3

from robot_utils import RobotTestOutputResults, match_result_to_run_case_id
from testrail_utils import TestRailApis, find_project_by_name, find_run_by_name, TestRailResult, TestRailStatus

# Config
TESTRAIL_URL = 'https://testrail.slb.sky/'
USERNAME = 'richard.wakelin2@sky.uk'
API_KEY = 'real_password_here'  # Replace with your actual API key or password

PROJECT_NAME = 'Cherry'
PROJECT_ID = -1
RUN_NAME = "Rich Robot Tests"

OUTPUT_PATH = os.path.expanduser("~/dev/robot_dev_qa/Tests/Resultsuite/output.xml")


# Create a form to accept username, password, testrails url, project, run and the path to a robot output.xml file.
class TestRailForm(Frame):
    def __init__(self, master):
        self.master = master
        self.label = Label(master, text="Hello: ")
        self.label.pack()

        # Add more UI elements as needed for username, password, etc.
        # For example:
        self.username_entry = Entry(master)
        self.username_entry.pack()
        self.password_entry = Entry(master, show='*')
        self.password_entry.pack()
        self.url_entry = Entry(master)
        self.url_entry.pack()
        self.project_entry = Entry(master)
        self.project_entry.pack()
        self.run_entry = Entry(master)
        self.run_entry.pack()

        path = OUTPUT_PATH

        print(f"Loading robot output file from: {path}")

        test_results = RobotTestOutputResults.from_xml_file(path)
        test_result_cases = test_results.get_all_test_cases()
        print(f"==== Dumping test cases2 ==== ({len(test_result_cases)} found)")

        client = TestRailApis(TESTRAIL_URL, USERNAME, API_KEY)

        accessible = client.is_accessible()
        print(f"Accessible: {accessible}")
        access_error = client.access_error

        projects = client.get_projects()
        project = find_project_by_name(projects, PROJECT_NAME)
        PROJECT_ID = project['id']

        statuses = client.get_statuses()
        # pprint(statuses)

        runs = client.get_runs(PROJECT_ID)
        automation_run = find_run_by_name(runs, RUN_NAME)
        # pprint(automation_run)

        suite_id = automation_run['suite_id']

        #
        """
        {'id': 4042073, 'title': 'Apps shall have access audio in the device', 'section_id': 407884, 'template_id': 1, 'type_id': 7, 'priority_id': 3, 'milestone_id': None, 'refs': 'Manual', 'created_by': 148, 'created_on': 1687432986, 'updated_by': 182, 'updated_on': 1722596087, 'estimate': None, 'estimate_forecast': None, 'suite_id': 3118, 'display_order': 1, 'is_deleted': 0, 'custom_test_status': 0, 'custom_last_reviewed': None, 'custom_review_assign': None, 'custom_sdk': None, 'custom_qa_testers': None, 'custom_automation_id': None, 'custom_purpose': 'Apps shall have access audio in the device', 'custom_preconds': '1. Cherry is connected with Llama and paired\r\n2. On-boarding is done', 'custom_steps': '3. All Cherry apps should be able to generate the audio.\r\nUser should be able to hear proper audio without the below issues :\r\n\r\na) Clear audio\r\nb) Echo\r\nc) Latency/Delay', 'custom_expected': 'All the mentioned functionalities should work fine.. Audio should be clear without the mentioned issues.', 'custom_steps_separated': None, 'custom_mission': None, 'custom_goals': None, 'custom_observed_issues': None, 'custom_hw_platform': [], 'custom_country_code': [1]}
    
        """
        # Get all cases in the project
        # project_cases = client.get_cases(PROJECT_ID, suite_id=suite_id)
        # pprint(project_cases)

        print("==== PLANS ====")
        plans = client.get_plans(PROJECT_ID)
        pprint(plans)

        # Upload results to TestRail
        # for case in test_result_cases:
        #     case_id = match_result_to_run_case_id(case, project_cases)
        #
        #     case_result = TestRailResult(status_id=TestRailStatus.Failed, comment=f">>> {case}")
        #     client.add_result_for_case(
        #         run_id=automation_run['id'],
        #         case_id=case_id, test_result=case_result
        #     )


if __name__ == '__main__':
    root = Tk()
    root.title("Testrail test")
    root.geometry("250x600")

    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)  # Disable SSL warnings for TestRail API

    frm = TestRailForm(root)
    # show the form

    l = Label(root, text="Hello: ")
    l.pack()

    root.mainloop()
