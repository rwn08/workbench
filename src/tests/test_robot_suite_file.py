import unittest
from unittest.mock import patch, MagicMock, mock_open

from robot_testrails_utils import append_indented_text, case_to_robot_case
from string_utils import indent_text
from robot_suite_file import RobotFileTestCase, RobotSuiteFile


class TestRobotSuiteFile(unittest.TestCase):
    def test_handles_test_case_header_correctly(self):
        self.assertTrue(RobotSuiteFile.is_test_case_header("*** Test Cases ***"))
        self.assertFalse(RobotSuiteFile.is_test_case_header("*** Settings ***"))
        self.assertFalse(RobotSuiteFile.is_test_case_header("Random text"))

    def test_loads_robot_file_successfully(self):
        with patch("codecs.open", mock_open(read_data="*** Test Cases ***\nTest Case 1\n")):
            robot_file = RobotSuiteFile.load_robot_file("dummy_path.robot")
            self.assertEqual(len(robot_file.test_cases), 1)
            self.assertEqual(robot_file.test_cases[0].name, "Test Case 1")

    def test_handles_missing_robot_file(self):
        with self.assertRaises(FileNotFoundError):
            RobotSuiteFile.load_robot_file("non_existent_file.robot")


class TestRobotTestCase(unittest.TestCase):
    def test_converts_to_robot_string_correctly(self):
        test_case = RobotFileTestCase("Test Case 1", tags=["tag1", "tag2"])
        test_case.lines = ["  Step 1", "  Step 2"]
        expected_output = "Test Case 1\n  [Tags]    tag1    tag2\n  Step 1\n  Step 2"
        actual_output = test_case.to_robot_string()
        self.assertEqual(actual_output, expected_output)

    def test_handles_empty_lines_correctly(self):
        test_case = RobotFileTestCase("Test Case 1")
        self.assertTrue(test_case.line_handler(""))
        self.assertTrue(test_case.line_handler(" Step 1"))
        self.assertEqual(test_case.lines, ["", " Step 1"])

    def test_extracts_tags_correctly(self):
        line = "  [Tags]    case:C4049287    TODO    robot:skip  abc def"
        expected_tags = ["case:C4049287", "TODO", "robot:skip", "abc def"]
        self.assertEqual(RobotFileTestCase.extract_tags(line), expected_tags)

    def test_handles_non_tags_line_gracefully(self):
        line = "Random text without tags"
        self.assertEqual(RobotFileTestCase.extract_tags(line), None)

    def test_handles_empty_tags_line(self):
        line = "  [Tags]    "
        self.assertEqual(RobotFileTestCase.extract_tags(line), [])

    def test_handles_multiple_whitespace_correctly(self):
        line = "  [Tags]      case:C123    TODO      robot:skip"
        expected_tags = ["case:C123", "TODO", "robot:skip"]
        self.assertEqual(RobotFileTestCase.extract_tags(line), expected_tags)


class TestUtilityFunctions(unittest.TestCase):
    def test_indents_text_correctly(self):
        text = "Line 1\nLine 2"
        expected_output = "  Line 1\n  Line 2"
        self.assertEqual(indent_text(text, indent=2), expected_output)

    def test_appends_indented_text_correctly(self):
        result = []
        append_indented_text(result, "Line 1\nLine 2", indent=2)
        expected_output = ["  Line 1\n  Line 2"]
        self.assertEqual(result, expected_output)

    def test_converts_case_to_robot_case_correctly(self):
        case = {
            "title": "Test Case 1",
            "id": 123,
            "custom_purpose": "Purpose",
            "custom_preconds": "Preconditions",
            "custom_steps": "Steps",
            "custom_expected": "Expected"
        }
        expected_output = (
            "Test Case 1\n"
            "  [Tags]    case:C123    TODO    robot:skip\n"
            "  [Documentation]  Purpose\n"
            "  ...  Preconditions\n"
            "  ...  Steps:\n"
            "  ...  Steps\n"
            "  ...  Expected\n"
            "  No Operation\n\n"
        )
        self.assertEqual(case_to_robot_case(case), expected_output)
