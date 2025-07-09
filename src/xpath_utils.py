from xml.etree import ElementTree as ET


def simple_xpath_get_value(xml_root: ET.Element, xpath: str, default=None) -> str or None:
    """
    Simple XPath-like node traversal to get the value of an element or attribute.
    e.g.
      "class/@name" will return the value of the 'name' attribute of the 'class' element.
      "class/child" will return the text of the 'child' element under 'class'.
    :param xml_root:
    :param xpath:
    :return:
    """
    result = default
    node = xml_root
    sections = xpath.split('@', 1)  # Split only on the first '@' to handle attributes correctly

    first = True

    for section in sections:
        if section:
            if not first:
                # Handle attributes
                result = node.get(section)
                if result is None:
                    result = default
                return result
            else:
                node = node.find(section.rstrip('/'))
            if node is None:
                break
        first = False

    if node is not None:
        # If we reached here, we are looking for the text of the node
        if node.text is not None:
            result = node.text

    return result


def simple_xpath_get_value_DEPRECATED(xml_root: ET.Element, xpath: str) -> str or None:
    """

    :param xml_root:
    :param xpath:
    :return:
    """
    result = None
    node = xml_root
    sections = xpath.split('/')
    for section in sections:
        if section.startswith('@'):
            # Handle attributes
            attr_name = section[1:]
            result = node.get(attr_name)
            return result
        else:
            node = node.find(section)
        if node is None:
            break

    result = node.text if node is not None else None

    return result
