"""
Utility functions for XML processing.

# Example usage:
# xml_string = '<root><child name="foo">bar</child></root>'
# root = ET.fromstring(xml_string)
# json_data = etree_to_dict(root)
# print(json.dumps(json_data, indent=2))
"""

import xml.etree.ElementTree as ET
import json


def etree_to_dict(elem):
    def internal_iter(e):
        d = {}
        # Add element attributes if any
        if e.attrib:
            d.update(('@' + k, v) for k, v in e.attrib.items())
        # Add element text if any
        if e.text and e.text.strip():
            d['#text'] = e.text.strip()
        # Recursively add child elements
        for child in e:
            child_dict = internal_iter(child)
            tag = child.tag
            if tag in d:
                if isinstance(d[tag], list):
                    d[tag].append(child_dict[tag])
                else:
                    d[tag] = [d[tag], child_dict[tag]]
            else:
                d.update(child_dict)
        return {e.tag: d}

    return internal_iter(elem)
