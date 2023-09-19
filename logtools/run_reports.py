#!/usr/bin/python

#  Sky Logtools 2020.
#
#  Richard Wakelin
"""
Reports
"""
import cProfile
import os

from log_file_pa import LogFilePa
from log_file_mw import LogFileMw
from log_file import EntryType
from log_entry_pa import LogEntryPa


def print_evaluate(evaluate, title=None, threshold=0):
    """
    Dumps via print the evaluation of an item (tag)
    """
    result = serialse_evaluate(evaluate, title, threshold)
    for line in result:
        print(line)


def serialse_evaluate(evaluate, title=None, threshold=0):
    """
    Create a printable evaluation of an item.
    """
    result = []

    if title:
        result.append("========================\n")
        result.append(title + "\n")
        if threshold > 0:
            result.append("[*** Filter active >= " + str(threshold) + " occurrences ***]\n")
        result.append("Items = " + str(len(evaluate)) + "\n")
        result.append("------------------------\n")
    for name, value in evaluate.items():
        if value >= threshold:
            stripped = name.rstrip()
            result.append(stripped + " : " + str(value) + "\n")
    if title:
        result.append("------------------------\n")

    return result


class Reports:
    """
    Container (namespace) for reports (logs) being created.
    """

    @staticmethod
    def run(full_parse=True, filter_keys=False):
        """
        Current implementation loads the MW and PA0 logs and merges them.
        """
        current_dir = os.getcwd()
        print("Run Reports..." + str(full_parse))
        print("Working Dir: " + current_dir)

        # Prepare the paths
        output_folder = "logtools_output"

        if not os.path.exists(output_folder):
            print("Creating output folder: " + output_folder)
            os.mkdir(output_folder)
        else:
            print("Output folder: " + output_folder + " exists")

        output_path_merged = os.path.join(current_dir, "LOGlastrun_pa0_merged.txt")

        # Import the logs
        log_pa = LogFilePa()
        log_mw = LogFileMw(full_parse=full_parse)

        log_merged = log_mw.merge(log_pa)

        # experimental filtering
        # log_merged.mask_items_key_value("action_id", "01400")
        # log_merged.mask_items_key_value("action_id", "01403")
        # log_merged.mask_items_key_value("trigger_id", "userInput")
        # log_merged.mask_items_by_type(EntryType.warning)

        LogEntryPa.filter_keys = filter_keys
        log_merged.export_as_mw(output_path_merged)

        Reports.write_consts(log_pa, output_folder)

        if full_parse:
            # HTML output formats
            output_path_html_merged = os.path.join(output_folder, "mw_log.html")
            log_merged.export_as_html(output_path_html_merged)


            # Test filter by items that have a trigger ID
            # test_events = log_merged.subset("trigger_id")
            # print("Test events trigger_id")
            # print(test_events)

            # Coverage report
            output_path_coverage = os.path.join(output_folder, "mw_coverage.txt")
            coverage = Reports.serialise_coverage_log(log_merged)
            with open(output_path_coverage, mode="w") as file:
                file.writelines(coverage)

    @staticmethod
    def write_consts(log_pa, output_folder):
        """
        Write out the consts identified in the PA0 log.
        :param log_pa:
        :param output_folder:
        """
        # Consts
        consts_text = log_pa.consts_to_string()
        output_path_consts = os.path.join(output_folder, "mw_consts.txt")
        with open(output_path_consts, mode="w") as file:
            file.write(consts_text)

    @staticmethod
    def serialise_coverage_log(log_merged):
        """
        Produce a human readable report of occurrences of various tags from MW logs
        """

        result = []

        test_types = log_merged.evaluate_values("type")
        result.extend(serialse_evaluate(test_types, "Event types"))

        test_types = log_merged.evaluate_values("evt")
        result.extend(serialse_evaluate(test_types, "PA0 events (evt)", 0))

        test_types = log_merged.evaluate_values("p")
        result.extend(serialse_evaluate(test_types, "Tag PIDs (p)", 0))

        test_types = log_merged.evaluate_values("P")
        result.extend(serialse_evaluate(test_types, "Tag Process names (P)", 0))

        test_types = log_merged.evaluate_values("module")
        result.extend(serialse_evaluate(test_types, "Tag module", 0))

        test_types = log_merged.evaluate_values("T")
        result.extend(serialse_evaluate(test_types, "Tag Threads (T)", 0))

        return result

    @staticmethod
    def coverage_log_DEPRECATE():
        """
        Older version of coverage log
        """

        # test_types = log_merged.evaluate_values("free")
        # print_evaluate(test_types, "Tag free", 6)

        # test_types = log_merged.evaluate_values("M")
        # print_evaluate(test_types, "Tag software modules (M)", 0)

        # lines = load_list("test_filter.txt")

        # Dump - process list
        # print("==== Non-canonical lines ====")
        # print(log_mw.poor_formatted_items)
        #


if __name__ == "__main__":
    print("Reports.run as __main__")
    Reports.run(full_parse=True, filter_keys=False)
    # cProfile.run("Reports.run(full_parse=True)")
