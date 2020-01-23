# Returns node at end of path
# e.g. ["eventLog", 0, "action", "id"]
# Returns node value if the terminal node is a leaf (string)
# Returns None if node not found
def get_json_node(json_node, path):
    cur_node = json_node
    result = None

    for p_element in path:
        if isinstance(p_element, int):
            if isinstance(cur_node, list):
                if len(cur_node) > p_element:
                    cur_node = cur_node[p_element]
                else:
                    break
            else:
                break
        elif isinstance(p_element, str):
            cur_node = cur_node.get(p_element)
            if cur_node is None:
                break

    else:
        result = cur_node
    return result
