import html


def obj_to_html_row_data(obj: object, fields: dict) -> list[str]:
    result: list[str] = []
    for key, value in fields.items():
        token = obj.get(key)
        if not token:
            token = "?"
        else:
            token = html.escape(token)
        result.append("      <td>" + token + "</td>")
    return result


def array_to_html_table(data: list, fields: dict) -> str:
    """
    The fields is a dict where:
        Key is the field to output
        Value (where NOT None) is the table column heading

    <table>
      <tbody>
        <tr>
          <th>Abc</th>
          <th>Def</th>
        </tr>
        <tr>
          <td> </td>
          <td> </td>
        </tr>
      </tbody>
    </table>

    @param data:
    @param fields:
    @return:
    """
    result = []
    result.append("<table>")
    result.append("  <tbody>")

    # Headers
    result.append("    <tr>")
    for key, value in fields.items():
        token = value
        if not token:
            token = key
        result.append("      <th>" + token + "</th>")

    result.append("    </tr>")

    # Data
    for item in data:
        result.append("    <tr>")
        for key, value in fields.items():
            token = item.get(key)
            if not token:
                token = "?"
            else:
                token = html.escape(token)
            result.append("      <td>" + token + "</td>")
        result.append("    </tr>")

    result.append("  </tbody>")
    result.append("</table>")

    return "\n".join(result)
