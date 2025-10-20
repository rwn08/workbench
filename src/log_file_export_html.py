"""

"""
from log_entry import EntryType, EntrySource, LogEntry
import html


class HtmlLink:
    """
    An item that needs putting in the doc 'contents' - a key event in the log
    """

    def __init__(self, link_id, text, item_class=""):
        self.id = link_id
        self.text = text
        self.item_class = item_class


class LogFileExportHtml:
    """
    Export a Log in HTML format
    """

    def __init__(self):
        pass

    @staticmethod
    def html_doc_template():
        """
        The fixed HTML header when serializing as HTML.
        """
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LogFile</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono&display=swap" rel="stylesheet">
    <style>
        body {
            font-family: "JetBrains Mono", "Monaco", monospace;
            background-color: white;
            display: flex;
            height: 100vh;
            margin: 0;
            overflow: hidden;
        }

        h1   {color: blue;}
    p    {color: black;}
    p {
      margin: 0em;
    }
    p.red     {color: red;}
    p.orange     {color: DarkOrange;}
    p.gold     {color: gold;}

    .nds     {background-color:White;}
    .drv     {background-color:WhiteSmoke;}
    .pa     {background-color:LightGoldenrodYellow;}
    .lla     {background-color:#e6f3ff;
      border-left: 6px solid blue;
    }
    .che     {background-color:#ffe6ea;
      border-left: 6px solid red;
    }

    .hi     {background-color: gold;}

    p.hi1      {background-color: gold;}
    p.gap      {background-color: DarkGrey;}
    p.gap2      {background-color: Grey;}
    p.gap3      {background-color: DimGrey;}

    p.black     {color: black;}
    p.dark     {color: DarkGrey;}
    p.magenta     {color: magenta;}

    p.green     {color: green;}
    p.blue     {color: blue;}
    p.grey     {color: grey;}

    p.step {
      -webkit-border-radius: 13;
      -moz-border-radius: 13;
      border-radius: 13px;
      font-family: Arial;
      color: #ffffff;
      font-size: 20px;
      background: #3498db;
      padding: 8px 16px 8px 16px;
      text-decoration: none;
    }

    p.step:hover {
      background: #3cb0fd;
      text-decoration: none;
    }


    .index {

    }

    li a {
      color: #b36a2e;
      display: list-item;
    }

    li a.step {
      -webkit-border-radius: 5;
      -moz-border-radius: 5;
      border-radius: 5px;
      font-family: Arial;
      color: #ffffff;
      font-size: 16px;
      background: #3498db;
      padding: 8px 10px 8px 10px;
      text-decoration: none;
    }

    ul {
      list-style-type: none;
      margin: 0;
      height: 100%; /* Full height */
      top: 0;
      right: 0;
      padding: 0;
      display: inline-block;
    }




        .panel {
            overflow-y: auto;
            padding: 20px;
            box-sizing: border-box;
            transition: flex 0.1s ease;
            white-space: nowrap;
            overflow-x: auto;
            text-overflow: ellipsis;
        }
        .panel:nth-child(1) {
            flex: 1;
            background-color: #f0f0f0;
        }
        .panel:nth-child(3) {
            flex: 1;
            background-color: #e0e0e0;
            position: relative;
        }
        .separator {
            width: 5px;
            background-color: #ccc;
            cursor: col-resize;
        }
        .collapse-button {
            position: fixed; /* Change to fixed to keep it visible at the top */
            top: 10px;
            right: 10px;
            padding: 5px 10px;
            background-color: #007bff;
            color: white;
            border: none;
            cursor: pointer;
            border-radius: 3px;
            z-index: 1000; /* Ensure it stays above other elements */
        }
    </style>
</head>
<body>
<div class="panel" id="leftPanel">
    <!--BODY-LINES-->
</div>
<div class="separator" id="separator"></div>
<div class="panel" id="rightPanel">
    <button class="collapse-button" id="collapseButton">&#x003e;&#x003e;</button>

    <!--BODY-LINKS-->
</div>

<script>
    const separator = document.getElementById('separator');
    const leftPanel = document.getElementById('leftPanel');
    const rightPanel = document.getElementById('rightPanel');
    const collapseButton = document.getElementById('collapseButton');

    let isDragging = false;
    let isCollapsed = false;

    // Dragging logic for resizing
    separator.addEventListener('mousedown', (e) => {
        isDragging = true;
        document.body.style.cursor = 'col-resize';
    });

    document.addEventListener('mousemove', (e) => {
        if (!isDragging) return;

        const totalWidth = document.body.clientWidth; // Use the total width of the body
        const newLeftWidth = e.clientX;

        if (newLeftWidth > 100 && newLeftWidth < totalWidth - 100) {
            leftPanel.style.flex = `0 0 ${newLeftWidth}px`;
            rightPanel.style.flex = `0 0 ${totalWidth - newLeftWidth - separator.offsetWidth}px`;
        }
    });

    document.addEventListener('mouseup', () => {
        isDragging = false;
        document.body.style.cursor = 'default';
    });

    // Collapse/Expand logic
    collapseButton.addEventListener('click', () => {
        if (isCollapsed) {
            // Expand the right panel
            rightPanel.style.flex = '1';
            leftPanel.style.flex = '1'; // Reset left panel to share space equally
            collapseButton.textContent = ">>" // Right-pointing triangle
        } else {
            // Collapse the right panel
            rightPanel.style.flex = '0 0 0';
            leftPanel.style.flex = '1'; // Make the left panel fill the available space
            collapseButton.textContent = "<<" // Left-pointing triangle
        }
        isCollapsed = !isCollapsed;
    });

    // Optional: Add touch support for mobile devices
    separator.addEventListener('touchstart', (e) => {
        isDragging = true;
        document.body.style.cursor = 'col-resize';
    });

    document.addEventListener('touchmove', (e) => {
        if (!isDragging) return;

        const totalWidth = document.body.clientWidth; // Use the total width of the body
        const newLeftWidth = e.touches[0].clientX;

        if (newLeftWidth > 100 && newLeftWidth < totalWidth - 100) {
            leftPanel.style.flex = `0 0 ${newLeftWidth}px`;
            rightPanel.style.flex = `0 0 ${totalWidth - newLeftWidth - separator.offsetWidth}px`;
        }
    });

    document.addEventListener('touchend', () => {
        isDragging = false;
        document.body.style.cursor = 'default';
    });
</script>
</body>
</html>
    """

    @staticmethod
    def html_item_head():
        """
        Unused
        """
        return None

    def serialize_as_html(self, log_file, gap_interval=None):
        """
        Serialize as HTML
        """

        template = self.html_doc_template()

        html_lines = []

        last_time = None
        link_num = 1
        links: list[HtmlLink] = []

        gap_interval2 = None
        gap_interval3 = None

        if gap_interval:
            gap_interval2 = gap_interval * 10
            gap_interval3 = gap_interval * 20

        for item in log_file.items:  # type: LogEntry

            if item.masked:
                continue

            if gap_interval is not None:
                if last_time is not None:
                    interval = item.datetime - last_time
                    if interval > gap_interval3:
                        html_lines.append("<p class='gap3'><br/></p>")
                    elif interval > gap_interval2:
                        html_lines.append("<p class='gap2'><br/></p>")
                    elif interval > gap_interval:
                        html_lines.append("<p class='gap'><br/></p>")

            last_time = item.datetime

            item_class = ""

            if item.source == EntrySource.user:
                item_class = "pa"
            if item.source == EntrySource.driver:
                item_class = "drv"
            if item.source == EntrySource.middleware:
                item_class = "nds"
            if item.source == EntrySource.llama:
                item_class = "lla"
            if item.source == EntrySource.cherry:
                item_class = "che"

            if item.entry_type == EntryType.mil:
                item_class += " blue"
            elif item.entry_type == EntryType.error:
                item_class += " red"
            elif item.entry_type == EntryType.warning:
                item_class += " orange"
            elif item.entry_type == EntryType.fatal:
                item_class = "hi red"
            elif item.entry_type == EntryType.info:
                item_class += " blue"
            elif item.entry_type == EntryType.debug:
                item_class += " black"
            elif item.entry_type == EntryType.trace:
                item_class += " dark"
            elif item.entry_type == EntryType.priority:
                item_class += " magenta"
            elif item.entry_type == EntryType.kern_error:
                item_class += " red"
            elif item.entry_type == EntryType.kern_alert:
                item_class += " red"
            elif item.entry_type == EntryType.kern_warning:
                item_class += " orange"
            elif item.entry_type == EntryType.kern_info:
                item_class += " orange"
            elif item.entry_type == EntryType.kern_emerg:
                item_class += " orange"
            elif item.entry_type == EntryType.kern_notice:
                item_class += " orange"
            elif item.entry_type == EntryType.step:
                item_class += " step"

            if item.highlight > 0:
                item_class += " hi1"

            item_id = ''  # The id declaration (default to empty) 'id="xyz"'
            item_id_val = None  # The id value "xyz"

            # XXX: If error or highlighted, add to the link list
            if item.entry_type == EntryType.error or item.highlight > 0 or item.entry_type == EntryType.step:
                item_id_val = 'e' + str(link_num)
                link_num += 1
                link_text = item.get_summary()
                link = HtmlLink(item_id_val, link_text, item_class)
                links.append(link)

            # Expand the text string
            if len(item_class) > 0:
                item_class = ' class="' + item_class + '"'

            if item_id_val:
                item_id = ' id="' + item_id_val + '"'

            html_lines.append("<p" + item_class + item_id + ">")
            html_lines.append(html.escape(item.as_mw().rstrip()))

            file = item.items.get("M")
            if file:
                # href = "http://opengrok-uk-1.cisco.com:8080/source/s?refs=" + file + "&project=STB_SW"
                # http://opengrok-uk-1.cisco.com:8080/source/search?q=&defs = & refs = & path = spm_client.c & hist = & type = & project = STB_SW

                # href = "http://opengrok-uk-1.cisco.com:8080/source/search?path=" + file + "&project=STB_SW"
                # http://opengrok-uk-1.synamedialabs.com:8080/source/
                href = "http://opengrok-uk-1.synamedialabs.com:8080/source/search?path=" + file + "&project=STB_SW"
                html_lines.append('<a href="' + href + '">GROK</a>')

                # Deep link (doesn't work - sub-paths vary)
                # line_ref = ""
                # line = item.items.get("L")
                # if line:
                #     line_ref = "#" + line
                # # http://opengrok-uk-1.synamedialabs.com:8080/source/xref/STB_SW/DARWIN_PLATFORM/DARWIN_OFS/src/ofs.c#174
                # href = "http://opengrok-uk-1.synamedialabs.com:8080/xref/STB_SW/DARWIN_PLATFORM/DARWIN_OFS/src/" + file + line_ref
                # result.append(' <a href="' + href + '">source</a>')

            html_lines.append("</p>\n")

            # End line loop

        text_lines = ''.join(html_lines)

        output = template.replace("<!--BODY-LINES-->", text_lines)

        output = output.replace("<!--BODY-LINKS-->", self.add_links(links))

        return output

    def export_as_html(self, log_file, file_path, gap_interval=None):
        """
        Serialize and save
        """
        text = self.serialize_as_html(log_file, gap_interval)

        with open(file_path, mode="w", encoding="latin-1") as file:
            file.write(text)

    def add_links(self, links: list[HtmlLink]):
        result = """
       <ul>
        """

        for link in links:  # type: HtmlLink

            # result += '<li><a href="#' + link.id + '">⚠️' + link.text + '</a></li>\n'
            result += f'<li><a class="{link.item_class}" href="#{link.id}">&#x26a0;{link.text}</a></li>\n'

        result += "</ul>"
        return result
