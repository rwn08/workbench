"""
Robot and TestRails integration utility functions.
"""
import os

import string_utils
from robot_utils import match_result_to_run_case_id
from string_utils import indent_text
from testrail_utils import TestRailResult, TestRailStatus


def upload_robot_results_to_testrail(test_result_cases, project_cases, client, run_id, print_delegate=print,
                                     progress_delegate=None, dry_run=False):
    """
    Uploads the robot test results to TestRail.
    """
    from time import sleep

    count = 0
    total = len(test_result_cases)

    for case in test_result_cases:
        count += 1
        case_id = match_result_to_run_case_id(case, project_cases)

        elapsed_time_int = int(case.elapsed) if case.elapsed else None
        elapsed_time = f"{elapsed_time_int}" + "s" if case.elapsed else None
        if elapsed_time_int is None or elapsed_time_int <= 0:
            elapsed_time = None
        # elapsed_time = f"{case.elapsed:.2f}" + "s" if case.elapsed else None
        print(f"Time={elapsed_time}")

        # Format the case result
        case_text = case.to_testrails_comment()

        case_result = TestRailResult(status_id=TestRailStatus.Failed, comment=case_text, elapsed=elapsed_time)
        if dry_run:
            print_delegate(f"Dry run: skipping upload result for case {case_id}:\n{case_result}")
        else:
            upload_result = client.add_result_for_case(run_id=run_id, case_id=case_id, test_result=case_result)
        ...
        if progress_delegate:
            progress_delegate(count, total, f"Uploading results for case {case_id}")
            sleep(0.1)  # Simulate some delay for progress update

    if progress_delegate:
        progress_delegate(count, total, f"Done")


def rename_output_file(path, new_suffix="_uploaded", print_delegate=print):
    """
    Renames the output file by appending a suffix before the file extension.
    """
    base, ext = os.path.splitext(path)
    new_path = f"{base}{new_suffix}{ext}"
    os.rename(path, new_path)
    print_delegate(f"Output file renamed to: {new_path}")
    return new_path


def check_file_exists_and_readable(path, print_delegate=print):
    """
    Checks if the specified file exists and is readable.
    """
    if not os.path.exists(path):
        print_delegate(f"  Error: The specified file does not exist: {path}")
        return False
    if not os.path.isfile(path):
        print_delegate(f"  Error: The specified path is not a file: {path}")
        return False
    if not os.access(path, os.R_OK):
        print_delegate(f"  Error: The specified file is not readable: {path}")
        return False
    return True


def check_folder_exists_and_writeable(path, print_delegate=print):
    """
    Checks if the specified folder exists and is writeable.
    """
    if not os.path.exists(path):
        print_delegate(f"  Error: The specified folder does not exist: {path}")
        return False
    if os.path.isfile(path):
        print_delegate(f"  Error: The specified path is not a folder: {path}")
        return False
    if not os.access(path, os.W_OK):
        print_delegate(f"  Error: The specified file is not writeable: {path}")
        return False
    return True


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

    title = case.get('title')
    if not title:
        return ""

    # Ensure the title is single spaced
    title = string_utils.ensure_single_spacing(title)
    purpose = case.get('custom_purpose')
    preconditions = case.get('custom_preconds')
    steps = case.get('custom_steps')
    expected = case.get('custom_expected')

    result.append(f"{title}")
    result.append(f"  # TODO: Implement")
    result.append(f"  [Tags]    case:C{case.get('id', '')}    TODO    robot:skip")
    result.append(f"  [Documentation]  {case.get('custom_purpose', '')}")
    if purpose:
        result.append(f"  ...  Purpose:")
        append_indented_text(result, f"{purpose}", 2, '...  ')
    if preconditions:
        result.append(f"  ...  Preconditions:")
        append_indented_text(result, preconditions, 2, '...  ')
    if steps:
        result.append(f"  ...  Steps:")
        append_indented_text(result, steps, 2, '...  ')
    if expected:
        result.append(f"  ...  Expected:")
        append_indented_text(result, expected, 2, '...  ')
    result.append(f"  No Operation")
    result.append(f"\n")
    return '\n'.join(result)
