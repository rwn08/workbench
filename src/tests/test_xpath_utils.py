import tkinter
import unittest

from color_utils import luminance_from_rgb8, is_color_dark, color_string_to_rgb8

import unittest
from xml.etree.ElementTree import Element

from xpath_utils import simple_xpath_get_value

raw_xml = """<?xml version="1.0" encoding="UTF-8"?>
<robot generator="Robot 7.3 (Python 3.11.13 on darwin)" generated="2025-07-01T12:41:11.632774" rpa="false" schemaversion="5">
  <suite id="s1" name="Workbench" source="/Users/rwn08/dev/robot_dev_qa/Tests/workbench.robot">
    <test id="s1-t1" name="ASInfo" line="32">
      <kw name="Log" owner="BuiltIn">
        <msg time="2025-07-01T12:41:11.696240" level="INFO">ASInfo test running</msg>
        <arg>ASInfo test running</arg>
        <arg>console=yes</arg>
        <doc>Logs the given message with the given level.</doc>
        <status status="PASS" start="2025-07-01T12:41:11.696098" elapsed="0.000202"/>
      </kw>
      <kw name="Workbench" owner="workbench">
        <msg time="2025-07-01T12:41:11.698537" level="FAIL">ModuleNotFoundError: No module named 'llama_device'</msg>
        <var>${output}</var>
        <arg>ASInformation</arg>
        <status status="FAIL" start="2025-07-01T12:41:11.696390" elapsed="0.002586">ModuleNotFoundError: No module named 'llama_device'</status>
      </kw>
      <status status="FAIL" start="2025-07-01T12:41:11.694719" elapsed="0.004524">ModuleNotFoundError: No module named 'llama_device'</status>
    </test>
    <status status="FAIL" start="2025-07-01T12:41:11.635864" elapsed="0.063693"/>
  </suite>
  <statistics>
    <total>
      <stat pass="0" fail="1" skip="0">All Tests</stat>
    </total>
    <tag>
</tag>
    <suite>
      <stat name="Workbench" id="s1" pass="0" fail="1" skip="0">Workbench</stat>
    </suite>
  </statistics>
  <errors>
</errors>
</robot>
"""


class TestSimpleXpathGetValue(unittest.TestCase):
    def test_returns_value_for_direct_child_element(self):
        xml = Element("root")
        child = Element("child")
        child.text = "value"
        xml.append(child)
        self.assertEqual(simple_xpath_get_value(xml, "child"), "value")

    def test_returns_none_for_nonexistent_element(self):
        xml = Element("root")
        self.assertIsNone(simple_xpath_get_value(xml, "nonexistent"))

    def test_returns_attribute_value_when_xpath_points_to_attribute(self):
        xml = Element("root", attrib={"attr": "value"})
        self.assertEqual(simple_xpath_get_value(xml, "@attr"), "value")

    def test_returns_none_for_nonexistent_attribute(self):
        xml = Element("root")
        self.assertIsNone(simple_xpath_get_value(xml, "@nonexistent"))

    def test_handles_nested_elements_correctly(self):
        xml = Element("root")
        child = Element("child")
        grandchild = Element("grandchild")
        grandchild.text = "nested_value"
        child.append(grandchild)
        xml.append(child)
        self.assertEqual(simple_xpath_get_value(xml, "child/grandchild"), "nested_value")

    def test_returns_none_for_incorrect_nested_path(self):
        xml = Element("root")
        child = Element("child")
        xml.append(child)
        self.assertIsNone(simple_xpath_get_value(xml, "child/nonexistent"))

    def test_handles_empty_xpath(self):
        xml = Element("root")
        self.assertIsNone(simple_xpath_get_value(xml, ""))

    def test_complex_xpath_with_attributes(self):
        # Load xml from raw_xml string
        import xml.etree.ElementTree as ET
        xml = ET.fromstring(raw_xml)

        self.assertEqual(simple_xpath_get_value(xml, "suite/test/status/@status"), "FAIL")
        node = xml.find("suite/test/status")
        self.assertEqual(simple_xpath_get_value(node, "@status"), "FAIL")
        self.assertEqual(simple_xpath_get_value(node, "@not_here", "None"), "None")
        self.assertEqual(simple_xpath_get_value(node, "suite/not_a_test", "None"), "None")


if __name__ == '__main__':
    unittest.main()
