import codecs
import os
from collections.abc import Callable

import string_utils
from robot_testrails_utils import case_to_robot_case
from robot_utils import tag_to_test_case_id


class RobotFileTestCase:
    """
    Represents a Robot Framework test case.
    """

    PARSING_STEP = "Step"
    PARSING_DOC = "Doc"

    def __init__(self, name, *, parent=None, tags=None):
        self.name = name
        self.parent = parent
        self.tags = tags
        self.documentation = []  # List of documentation lines for the test case (sub-set of lines)
        self.lines = []
        self.case_id = -1  # Optional: to store TestRail case ID if applicable

        self.extra_line_parse_fn: Callable[[str, bool], bool] | None = None

    def __str__(self):
        return f"RobotFileTestCase(name={self.name}, tags={self.tags})"

    def get_parent(self):
        return self.parent

    def to_robot_string(self):
        """
        Converts the test case to a Robot Framework string representation.

        :return: A string representing the Robot Framework test case.
        """
        result = [f"{self.name}"]
        if self.tags:
            result.append(f"  [Tags]    {'    '.join(self.tags)}")
        result.extend(self.lines)
        return '\n'.join(result)

    def extra_add_documentation_line(self, line: str, *, first_line: bool = False) -> bool:
        """
        An optional extra function to handle documentation lines.

        :param line: The line to process.
        :param first_line: True if this is the first documentation line.
        :return: True if the line was handled, otherwise False.
        """
        result = True

        if first_line:
            self.documentation.append(line)
        else:
            if line.startswith('...'):
                self.documentation.append("  " + line[3:])
            else:
                result = False
        return result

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
            simplified_line: str = line.strip()
            if self.extra_line_parse_fn is not None:
                if not self.extra_line_parse_fn(simplified_line):
                    self.extra_line_parse_fn = None
            else:
                if simplified_line.startswith('[Documentation]'):
                    doc_line = simplified_line[len('[Documentation]'):].strip()
                    self.extra_line_parse_fn = self.extra_add_documentation_line
                    self.extra_line_parse_fn(doc_line, first_line=True)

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

    def has_tag(self, tag: str) -> bool:
        """
        Checks if the test case has a specific tag.

        :param tag: The tag to check for.
        :return: True if the tag is present, otherwise False.
        """
        if self.tags:
            return tag in self.tags
        return False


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

        self.full_name = os.path.basename(path) if path else None
        self.name = self.full_name
        if self.name and self.name.endswith('.robot'):
            self.name = self.name[:-6]
        ...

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

    def get_test_cases(self):
        """
        Returns the list of test cases in the Robot suite file.
        :return: List of RobotFileTestCase objects.
        """
        return self.test_cases

    def get_case_by_id(self, case_id: int) -> RobotFileTestCase | None:
        """
        Retrieves a test case by its TestRail case ID.

        :param case_id: The TestRail case ID to search for.
        :return: The RobotFileTestCase object if found, otherwise None.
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
                test_case_name = line.strip()

                # Reject comments and _ prefixed names (e.g. __init__)
                if test_case_name.startswith('#') or test_case_name.startswith('_'):
                    # Comment or blank line - ignore
                    continue

                # New test case
                self.current_test_case = RobotFileTestCase(test_case_name, parent=self)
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

    def add_case_to_file(self, case):
        print(f"  Adding - Case ID: {case['id']}, Title: {case['title']}")
        robot_case_text = case_to_robot_case(case)
        robot_case = RobotFileTestCase(case['title'], parent=self)
        robot_case_lines = robot_case_text.split('\n')
        for line in robot_case_lines:
            robot_case.line_handler(line.rstrip())
        self.test_cases.append(robot_case)
        self.mark_as_soiled()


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
        if not os.path.exists(output_folder):
            print(f"Output folder does not exist: {output_folder}")
            return
        if not os.path.isdir(output_folder):
            print(f"Output folder is not a directory: {output_folder}")
            return

        for filename in os.listdir(output_folder):
            if filename.endswith('.robot'):
                section_name = filename[:-6]  # Remove the .robot extension
                # section_name = section_name.replace("_", " ")

                # Ignore special files starting with _ e.g. __init__.robot
                if section_name.startswith("_"):
                    continue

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
