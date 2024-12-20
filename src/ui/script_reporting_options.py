import builtins

from ui.property_sheet import IDescribableProperties, PropertyDescriptorTable, PropertyDescriptor


class ReportingOptions(IDescribableProperties):
    """
    # Logs
    # ZIP
    # Screenshot
    # Write script
    # Merge script/logs
    # Write merged
    # Triage
    # Summary

    """

    # XXX: We may wish to add a refernce to any TESTRUN that is being reported on. It will affect the output folder.

    def __init__(self):
        self.capture_llama_screen = True
        self.capture_live_screen = True
        self.copy_llama_logs = True
        self.copy_live_logs = True
        self.tar_reports = True
        self.merge_script_with_logs = True

        self.report_path = ""
        self.dir_template = "%d_%n"

    @classmethod
    def describe_properties(cls, property_table: "PropertyDescriptorTable"):
        props = [
            PropertyDescriptor("copy_llama_logs", style="highlight", force_type=builtins.bool),
            PropertyDescriptor("copy_live_logs", style="highlight", force_type=builtins.bool)
        ]
        property_table.add(cls, props)
