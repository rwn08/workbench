"""

"""
from log_entry import EntryType, EntrySource, LogEntry
import html


class HtmlLink:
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
    def html_doc_head():
        """
        The fixed HTML header when serializing as HTML.
        """
        return """
            <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
    body {font-family: monospace; background-color: white;}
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
      display:block;
      color: #b36a2e;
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
      padding: 10px;
      width: 25%;
      background-color: rgb(35, 35, 35);
      height: 100%; /* Full height */
      top: 0;
      right: 0;
      position:fixed; /* Make it stick, even on scroll */
      white-space: nowrap;
      overflow: scroll; /* Enable scrolling if the sidenav has too much content */
    }

    
    
    </style>
    </head>
    <body>
    <!--BODY-TOP-->
    """

    @staticmethod
    def html_doc_tail():
        """
        The fixed HTML footer when serializing as HTML.
        """
        return """
    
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
        result = [self.html_doc_head()]

        last_time = None
        link_num = 1
        links: [HtmlLink] = []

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
                        result.append("<p class='gap3'><br/></p>")
                    elif interval > gap_interval2:
                        result.append("<p class='gap2'><br/></p>")
                    elif interval > gap_interval:
                        result.append("<p class='gap'><br/></p>")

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

            item_id = ''        # The id declaration (default to empty) 'id="xyz"'
            item_id_val = None  # The id value "xyz"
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

            result.append("<p" + item_class + item_id + ">")
            result.append(html.escape(item.as_mw().rstrip()))

            file = item.items.get("M")
            if file:
                # href = "http://opengrok-uk-1.cisco.com:8080/source/s?refs=" + file + "&project=STB_SW"
                # http://opengrok-uk-1.cisco.com:8080/source/search?q=&defs = & refs = & path = spm_client.c & hist = & type = & project = STB_SW

                # href = "http://opengrok-uk-1.cisco.com:8080/source/search?path=" + file + "&project=STB_SW"
                # http://opengrok-uk-1.synamedialabs.com:8080/source/
                href = "http://opengrok-uk-1.synamedialabs.com:8080/source/search?path=" + file + "&project=STB_SW"
                result.append('<a href="' + href + '">GROK</a>')

                # Deep link (doesn't work - sub-paths vary)
                # line_ref = ""
                # line = item.items.get("L")
                # if line:
                #     line_ref = "#" + line
                # # http://opengrok-uk-1.synamedialabs.com:8080/source/xref/STB_SW/DARWIN_PLATFORM/DARWIN_OFS/src/ofs.c#174
                # href = "http://opengrok-uk-1.synamedialabs.com:8080/xref/STB_SW/DARWIN_PLATFORM/DARWIN_OFS/src/" + file + line_ref
                # result.append(' <a href="' + href + '">source</a>')

            result.append("</p>\n")

        result.append(self.html_doc_tail())

        output = ''.join(result)


        output = output.replace("<!--BODY-TOP-->", self.add_links(links))

        return output

    def export_as_html(self, log_file, file_path, gap_interval=None):
        """
        Serialize and save
        """
        text = self.serialize_as_html(log_file, gap_interval)

        with open(file_path, mode="w") as file:
            file.write(text)

    def add_links(self, links: [HtmlLink]):
        result = """
    <div class="index">
       <ul>
        """

        for link in links:  # type: HtmlLink

            # result += '<li><a href="#' + link.id + '">⚠️' + link.text + '</a></li>\n'
            result += f'<li><a class="{link.item_class}" href="#{link.id}">⚠️{link.text}</a></li>\n'

        result += "</ul></div>"
        return result
