"""
Example output.xml file:

<?xml version="1.0" encoding="UTF-8"?>
<robot generator="Robot 7.3.1 (Python 3.11.13 on darwin)" generated="2025-07-08T14:40:09.604719" rpa="false" schemaversion="5">
  <suite id="s1" name="Workbench" source="/Users/rwn08/dev/robot_dev_qa/Tests/workbench.robot">
    <kw name="Setup before all tests" type="SETUP">
      <kw name="Log" owner="BuiltIn">
        <msg time="2025-07-08T14:40:09.630015" level="INFO">Workbench setup... /Users/rwn08/dev/python_logtools/src</msg>
        <arg>Workbench setup... ${WORKBENCH_PATH}</arg>
        <arg>console=yes</arg>
        <doc>Logs the given message with the given level.</doc>
        <status status="PASS" start="2025-07-08T14:40:09.629883" elapsed="0.000180"/>
      </kw>
      <kw name="Workbench Setup" owner="workbench">
        <arg>${WORKBENCH_PATH}</arg>
        <doc>Sets up the workbench library by adding the specified path to sys.path.</doc>
        <status status="PASS" start="2025-07-08T14:40:09.630122" elapsed="0.000088"/>
      </kw>
      <doc>This keyword sets up the environment before running any tests.</doc>
      <status status="PASS" start="2025-07-08T14:40:09.629618" elapsed="0.000621"/>
    </kw>
    <test id="s1-t1" name="ASInfo" line="34">
      <kw name="Log" owner="BuiltIn">
        <msg time="2025-07-08T14:40:09.630490" level="INFO">ASInfo test running 192.168.1.154</msg>
        <arg>ASInfo test running ${HOST}</arg>
        <arg>console=yes</arg>
        <doc>Logs the given message with the given level.</doc>
        <status status="PASS" start="2025-07-08T14:40:09.630413" elapsed="0.000103"/>
      </kw>
      <kw name="Log" owner="BuiltIn">
        <msg time="2025-07-08T14:40:09.630652" level="INFO">Workbench path: /Users/rwn08/dev/python_logtools/src</msg>
        <arg>Workbench path: ${WORKBENCH_PATH}</arg>
        <arg>console=yes</arg>
        <doc>Logs the given message with the given level.</doc>
        <status status="PASS" start="2025-07-08T14:40:09.630575" elapsed="0.000102"/>
      </kw>
      <kw name="Workbench" owner="workbench">
        <msg time="2025-07-08T14:40:21.307859" level="INFO">ssh -o ConnectTimeout=3 -o HostKeyAlgorithms=+ssh-rsa -o BatchMode=yes -o StrictHostKeyChecking=no -T -p 10022 root@192.168.1.154 curl -s http://127.0.0.1:9001/as/system/information
Process returned code: 0
{
    "ASVersion" : "RDK8.1.00.271.8",
    "IPAddress" : "192.168.1.154",
    "MACAddress" : "D4:52:EE:4A:2F:CF",
    "activeStandby" : false,
    "cable" : false,
    "deviceID" : "LT02SK02131000AFB",
    "deviceType" : "TV",
    "gateway" : true,
    "gatewayIPAddress" : "not MR",
    "hardwareModel" : "LS001-f0",
    "hardwareName" : "Llama",
    "hdrCapable" : true,
    "householdToken" : "",
    "localIRDatabase" : true,
    "manufacturer" : "Sky CP",
    "meshEnabled" : false,
    "modelNumber" : "QS036.023.00U",
    "mwVersion" : "8.0p44s1",
    "networkVersion" : "1.0",
    "numDTTTuners" : 1,
    "pipCapable" : false,
    "pmi" : "SKTL11AEI",
    "serialNumber" : "LT02SK02131000AFB",
    "systemUptime" : 3714,
    "uhdCapable" : true,
    "versionNumber" : "LT02SK",
    "viewingCardNumber" : "",
    "wakeReason" : "POWERON"
}</msg>
        <msg time="2025-07-08T14:40:21.308553" level="INFO">${output} = {
    "ASVersion" : "RDK8.1.00.271.8",
    "IPAddress" : "192.168.1.154",
    "MACAddress" : "D4:52:EE:4A:2F:CF",
    "activeStandby" : false,
    "cable" : false,
    "deviceID" : "LT02SK02131000AFB",
    "deviceType" : ...</msg>
        <var>${output}</var>
        <arg>ASInformation</arg>
        <status status="PASS" start="2025-07-08T14:40:09.630737" elapsed="11.677876"/>
      </kw>
      <kw name="Evaluate" owner="BuiltIn">
        <msg time="2025-07-08T14:40:21.310527" level="INFO">${json} = {'ASVersion': 'RDK8.1.00.271.8', 'IPAddress': '192.168.1.154', 'MACAddress': 'D4:52:EE:4A:2F:CF', 'activeStandby': False, 'cable': False, 'deviceID': 'LT02SK02131000AFB', 'deviceType': 'TV', 'gateway'...</msg>
        <var>${json}</var>
        <arg>json</arg>
        <doc>Evaluates the given expression in Python and returns the result.</doc>
        <status status="PASS" start="2025-07-08T14:40:21.309659" elapsed="0.000912"/>
      </kw>
      <kw name="Dictionary Should Contain Key" owner="Collections">
        <arg>${json}</arg>
        <arg>deviceType</arg>
        <doc>Fails if ``key`` is not found from ``dictionary``.</doc>
        <status status="PASS" start="2025-07-08T14:40:21.310889" elapsed="0.000794"/>
      </kw>
      <kw name="Should Be Equal" owner="BuiltIn">
        <arg>${json['deviceType']}</arg>
        <arg>TV</arg>
        <doc>Fails if the given objects are unequal.</doc>
        <status status="PASS" start="2025-07-08T14:40:21.312007" elapsed="0.001107"/>
      </kw>
      <tag>case:C123</tag>
      <tag>custom:ASInfo</tag>
      <status status="PASS" start="2025-07-08T14:40:09.630268" elapsed="11.683081"/>
    </test>
    <status status="PASS" start="2025-07-08T14:40:09.613146" elapsed="11.700811"/>
  </suite>
  <statistics>
    <total>
      <stat pass="1" fail="0" skip="0">All Tests</stat>
    </total>
    <tag>
      <stat pass="1" fail="0" skip="0">case:C123</stat>
      <stat pass="1" fail="0" skip="0">custom:ASInfo</stat>
    </tag>
    <suite>
      <stat name="Workbench" id="s1" pass="1" fail="0" skip="0">Workbench</stat>
    </suite>
  </statistics>
  <errors>
</errors>
</robot>


"""
import os.path

from string_utils import split_string_on_any, to_float
from testrail_utils import find_test_by_custom_automation_id, find_test_by_id
from xpath_utils import simple_xpath_get_value
import xml.etree.ElementTree as ET


class RobotTestBase:
    def __init__(self, name: str, status: str, message: str, parent=None):
        self.name = name
        self.status = status
        self.message = message
        self.elapsed = 0.0  # Placeholder for elapsed time, if needed
        self.parent = parent  # Parent suite or test, if any
        self.automation_id = None  # Placeholder for automation ID, if needed

    def __repr__(self):
        return f"RobotTestBase(name={self.name}, status={self.status}, message={self.message})"

    def did_i_pass(self) -> bool:
        """
        Check if the test result is passed.
        """
        return self.status.lower() == 'pass'

    def populate_from_xml_element(self, xml_element: ET.Element, parent=None):
        """
        Populate the RobotTestBase instance from an XML element.
        This is a placeholder function; implement the actual logic as needed.
        """
        self.status = simple_xpath_get_value(xml_element, "status/@status", "UNKNOWN")
        self.message = simple_xpath_get_value(xml_element, "status", "")
        elapsed = simple_xpath_get_value(xml_element, "status/@elapsed", "0.0")
        self.elapsed = to_float(elapsed)

        # Unnamed MUST be empty (as opposed to some placeholder) as it is used to create automation IDs.
        self.name = xml_element.get('name', '')
        self.parent = parent

    def create_child_list(self, xml_element: ET.Element, node_name, clz) -> list:
        """
        Return a list of child test cases or keywords.
        This is a placeholder function; implement the actual logic as needed.
        """
        children = []

        for node in xml_element.findall(node_name):
            # Create an instance of the specified class for each child node
            child_instance = clz()
            child_instance.populate_from_xml_element(node, self)
            # child_instance.parent = self
            children.append(child_instance)

        return children

    def get_automation_id(self) -> str:
        """
        Get the automation ID for the test case.
        This is a placeholder function; implement the actual logic as needed.
        """
        if self.automation_id:
            return self.automation_id

        # Has the form parent_id.name where parent_id is the ID of the parent suite(s) (potentially recursive)
        parent_id = self.parent.get_automation_id() if self.parent else ''
        if parent_id:
            self.automation_id = f"{parent_id}.{self.name}"
        else:
            self.automation_id = self.name
        return self.automation_id


class RobotSuiteContainer(RobotTestBase):
    """
    Base class for Robot Framework test suites, containing child test cases and (optionally nested) suites.
    """

    def __init__(self, name, status, message, parent=None):
        super().__init__(name, status=status, message=message, parent=parent)
        self.parent = parent  # Parent suite, if any
        self.child_suites = []

    def populate_from_xml_element(self, xml_element: ET.Element, parent=None):
        super().populate_from_xml_element(xml_element, parent)
        self.child_suites = self.create_child_list(xml_element, 'suite', RobotTestResultSuite)


class RobotTestOutputResults(RobotSuiteContainer):
    """
    Class to hold the results of Robot Framework tests e.g. output.xml.
    """

    def __init__(self):
        super().__init__(name='Robot Test Results', status='UNKNOWN', message='No results loaded')
        self.all_test_cases = []  # List to hold RobotTestCaseResult instances (flattened copy of all test cases)

    @classmethod
    def from_xml_file(cls, xml_file: str):
        """
        Create a RobotTestOutputResults instance from an XML file.
        """
        path = os.path.expanduser(xml_file)
        tree = ET.parse(path)
        root = tree.getroot()
        result = RobotTestOutputResults()
        result.populate_from_xml_element(root)

        return result

    def extract_child_test_suites(self, xml_root: ET.Element, parent=None) -> list:
        """
        Extract test suites from the robot output XML root.
        This is a placeholder function; implement the actual logic as needed.
        """
        # Example: Find all suites in the XML

        return self.create_child_list(xml_root, 'suite', RobotTestResultSuite)

    def get_all_test_cases(self) -> list:
        """
        Get all test cases from the RobotTestOutputResults instance.
        """
        if self.all_test_cases:
            return self.all_test_cases

        for suite in self.child_suites:
            self.all_test_cases.extend(suite.get_test_cases(deep=True))

        return self.all_test_cases


# ========================== RobotTestKw Class ===========================

class RobotTestKw(RobotTestBase):
    def __init__(self, name: str = "", owner: str = "", status: str = "", message: str = ""):
        super().__init__(name, status, message)
        self.owner = owner

    def __repr__(self):
        return f"RobotTestKw(name={self.name}, owner={self.owner}, status={self.status}, message={self.message})"

    def populate_from_xml_element(self, xml_element: ET.Element, parent=None):
        """
        Populate the RobotTestKw instance from an XML element.
        """
        super().populate_from_xml_element(xml_element, parent)
        owner = xml_element.get('owner', 'Unknown')  # Default to 'Unknown' if owner is not specified


# ========================== RobotTestCaseResult Class ===========================

class RobotTestCaseResult(RobotTestBase):
    """
    Class to hold the results of a Robot Framework test.

    This maps onto a TestRails test case, by either:
        tag, e.g.  case:C123456
        or by automation ID, e.g.  Workbench.ASInfo  (parent_suite.name "." test_case.name) as used by the tr_cli.
    """

    def __init__(self, name: str = "", status: str = "", message: str = ""):
        super().__init__(name, status, message)
        self.test_kws = []  # List to hold RobotTestKw instances
        self.tags = []  # List to hold tags associated with the test case
        self.case_id = 0  # Placeholder for case ID. 0 = not parsed, -1 = not set.

        self.llama_log_path = None  # Placeholder for the path to the llama log file, if applicable
        self.cherry_log_path = None  # Placeholder for the path to the cherry log file, if applicable

    def __repr__(self):
        result = f"Case(name={self.name}, status={self.status}, message={self.message})"
        if not self.did_i_pass():
            for kw in self.test_kws:
                result += f"\n  &#x274C; Keyword: {kw.name}, Owner: {kw.owner}, Status: {kw.status}, Message: {kw.message}"
        return result

    def to_testrails_comment(self):
        did_pass = self.did_i_pass()

        # Emphasize the test case name based on the pass status
        em = "" if did_pass else "**"

        result = f"Robot test: {em}{self.name}{em}, status={self.status}.\n>>> {self.message}"
        if not did_pass:
            for kw in self.test_kws:
                if kw.status == 'FAIL':
                    div = "\n___\n"  # Divider for failed keywords
                    em = "**"
                else:
                    div = "\n"
                    em = ""
                result += f"{div}>>>  Keyword: {kw.name}, Owner: {kw.owner}, Status: {em}{kw.status}{em}.\n>>>  {kw.message}{div}"
        return result

    def populate_from_xml_element(self, xml_element: ET.Element, parent=None):
        """
        Populate the RobotTestCaseResult instance from an XML element.
        """
        super().populate_from_xml_element(xml_element, parent)
        kws = extract_test_kws(xml_element)
        self.test_kws = kws
        self.tags = extract_test_tags(xml_element)

    def get_case_id(self):
        """
        Get the case ID for the test case.
        """
        if self.case_id != 0:
            return self.case_id

        self.case_id = find_case_id_from_tags(self.tags)

        if self.case_id == 0:
            # If no case ID found, set to -1 to indicate not set
            self.case_id = -1
        return self.case_id

    def get_llama_log_path(self) -> str:
        """
        Get the path to the llama log file, if applicable.
        """
        if self.llama_log_path:
            return self.llama_log_path
        for tag in self.tags:
            if tag.lower().startswith('llama_logs:'):
                # Extract the path from the tag
                parts = tag.split(':', 1)
                if len(parts) > 1:
                    self.llama_log_path = parts[1].strip()
                    return self.llama_log_path
        return ""

    def get_cherry_log_path(self) -> str:
        """
        Get the path to the cherry log file, if applicable.
        """
        if self.cherry_log_path:
            return self.cherry_log_path
        for tag in self.tags:
            if tag.lower().startswith('cherry_logs:'):
                # Extract the path from the tag
                parts = tag.split(':', 1)
                if len(parts) > 1:
                    self.cherry_log_path = parts[1].strip()
                    return self.cherry_log_path
        return ""


# ========================= RobotTestResultSuite Class ========================

class RobotTestResultSuite(RobotSuiteContainer):
    def __init__(self, name: str = "", status: str = "", message: str = "", parent=None):
        super().__init__(name, status, message, parent)
        self.test_cases = []

    def populate_from_xml_element(self, xml_element: ET.Element, parent=None):
        """
        Populate the RobotTestResultSuite instance from an XML element.
        """
        super().populate_from_xml_element(xml_element, parent)
        self.test_cases = self.create_child_list(xml_element, 'test', RobotTestCaseResult)

    def get_test_cases(self, deep=False) -> list:
        """
        Get all test cases from the RobotTestResultSuite instance.
        """
        if not deep:
            return self.test_cases

        # If deep is True, return all test cases from child suites as well
        result = self.test_cases.copy()
        if self.child_suites:
            for suite in self.child_suites:
                result.extend(suite.get_test_cases(deep=True))
        return result


# =============================================================================

def extract_test_cases(xml_element: ET.Element) -> list:
    """
    Extract test cases from the robot output XML element.
    This ONLY finds child test cases of the given element.
    """
    # Example: Find all test cases in the XML
    test_cases = []
    for test in xml_element.findall('test'):
        case = RobotTestCaseResult()
        case.populate_from_xml_element(test)
        test_cases.append(case)
    return test_cases


def extract_test_kws(xml_element: ET.Element) -> list:
    """
    Extract keywords from the robot output XML root.
    This is a placeholder function; implement the actual logic as needed.
    """
    # Example: Find all keywords in the XML
    keywords = []
    for kw in xml_element.findall('kw'):
        # Create a RobotTestKw instance for each keyword
        keyword = RobotTestKw()
        keyword.populate_from_xml_element(kw)
        keywords.append(keyword)
    return keywords


def extract_test_tags(xml_element: ET.Element) -> list:
    """
    Extract tags from the robot output XML root.
    """
    # Example: Find all tags in the XML
    tags = []
    for tag in xml_element.findall('tag'):
        tag_name = tag.text.strip() if tag.text else ''
        tags.append(tag_name)
    return tags


def extract_test_suites(xml_element: ET.Element) -> list:
    """
    Extract test suites from the robot output XML root.
    This is a placeholder function; implement the actual logic as needed.
    """
    # Example: Find all suites in the XML
    suites = []
    for suite in xml_element.findall('suite'):
        # Create a RobotTestResultSuite instance for each suite
        suite_result = RobotTestResultSuite()
        suite_result.populate_from_xml_element(suite)
        suites.append(suite_result)
    return suites


def match_result_to_run_case_id(case_result: RobotTestCaseResult, run_cases: dict) -> int:
    """
    Match a RobotTestCaseResult to a TestRail run case, returning:
        case ID
        0 == no case ID found nor automation ID
        <0 == case ID found but not in run cases

    Match is done by (in order):
        - Case ID tag, e.g. case:C123456
        - Automation ID, e.g. Workbench.ASInfo
    """
    case_id = case_result.get_case_id()
    if case_id <= 0:
        automation_id = case_result.get_automation_id()
        if automation_id:
            test_case = find_test_by_custom_automation_id(run_cases, automation_id)
            if test_case:
                case_id = test_case['id']
            else:
                case_id = 0
        else:
            case_id = 0
    else:
        verify_case = find_test_by_id(run_cases, case_id)
        if not verify_case:
            case_id = 0 - case_id
    return case_id


def tag_to_test_case_id(tag: str) -> int:
    """
    Convert a tag like 'case:C123456' to a case ID.
    Returns:
        - Case ID as an integer, or
        - 0 if no case ID found, or
        - -1 if the tag is not a valid case tag.
    """
    if tag.lower().startswith('case'):
        case_val_split = split_string_on_any(tag, [':', '='])  # Split on colon or equals sign
        if len(case_val_split) > 1:
            try:
                case_val = case_val_split[1].strip().lower()
                if case_val[0] == 'c':
                    # If the case ID starts with 'C', remove it
                    case_val = case_val[1:]
                return int(case_val)
            except ValueError:
                return -1
    return 0


def find_case_id_from_tags(tags: list) -> int:
    """
    Find the case ID from a list of tags.
    Returns:
        - Case ID as an integer, or
        - 0 if no case ID found, or
        - -1 if no valid case tag found.
    """
    for tag in tags:
        case_id = tag_to_test_case_id(tag)
        if case_id > 0:
            return case_id
    return 0  # No valid case ID found
