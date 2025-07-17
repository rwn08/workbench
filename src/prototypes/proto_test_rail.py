from pprint import pprint
from tkinter import *

import json_utils
from testrail import *
import codecs

from testrail_utils import TestRailStatus, TestRailApis, find_project_by_name, find_run_by_name

# -List projects
# -Project -> Runs (or create new one)
# Run -> Cases
# -Case -> Attachments (script)

# Script (with Case ID) -> Add/update to case ID (with Run ID)

if __name__ == '__main__':
    root = Tk()
    root.title("Testrail test")
    root.geometry("250x600")

    name = "richard.wakelin2@sky.uk"
    # This could be your password OR API key (recommended to set one up - remember to hit 'save').
    # NOTE: Do not check in this file with the password
    p = "add real password here"

    client = TestRailApis('https://testrail.slb.sky/', name, p)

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

    #
    """
    {'id': 4042073, 'title': 'Apps shall have access audio in the device', 'section_id': 407884, 'template_id': 1, 'type_id': 7, 'priority_id': 3, 'milestone_id': None, 'refs': 'Manual', 'created_by': 148, 'created_on': 1687432986, 'updated_by': 182, 'updated_on': 1722596087, 'estimate': None, 'estimate_forecast': None, 'suite_id': 3118, 'display_order': 1, 'is_deleted': 0, 'custom_test_status': 0, 'custom_last_reviewed': None, 'custom_review_assign': None, 'custom_sdk': None, 'custom_qa_testers': None, 'custom_automation_id': None, 'custom_purpose': 'Apps shall have access audio in the device', 'custom_preconds': '1. Cherry is connected with Llama and paired\r\n2. On-boarding is done', 'custom_steps': '3. All Cherry apps should be able to generate the audio.\r\nUser should be able to hear proper audio without the below issues :\r\n\r\na) Clear audio\r\nb) Echo\r\nc) Latency/Delay', 'custom_expected': 'All the mentioned functionalities should work fine.. Audio should be clear without the mentioned issues.', 'custom_steps_separated': None, 'custom_mission': None, 'custom_goals': None, 'custom_observed_issues': None, 'custom_hw_platform': [], 'custom_country_code': [1]}
    
    """
    cases = client.get_cases(cherry_project_id, suite_id=suite_id)
    pprint(cases)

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
