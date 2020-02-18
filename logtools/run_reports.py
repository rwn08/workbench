#!/user/bin/env python3

#  Sky Logtools 2020.
#
#  Richard Wakelin
"""
Reports
"""
import cProfile
import os

from logtools import LogFilePa, LogFileMw, EntryType, LogEntryPa


def print_evaluate(evaluate, title=None, threshold=0):
    """
    TODO: Doc
    """
    result = serialse_evaluate(evaluate, title, threshold)
    for line in result:
        print(line)

def serialse_evaluate(evaluate, title=None, threshold=0):
    """
    TODO: Doc
    """
    result = []

    if title:
        result.append("========================\n")
        result.append(title + "\n")
        if threshold > 0:
            result.append(f"[*** Filter active >= {threshold} occurrences ***]\n")
        result.append(f"Items = {len(evaluate)}\n")
        result.append("------------------------\n")
    for name, value in evaluate.items():
        if value >= threshold:
            stripped = name.rstrip()
            result.append(f"{stripped} : {value}\n")
    if title:
        result.append("------------------------\n")

    return result

class Reports:
    """
    TODO: Doc
    """

    @staticmethod
    def run(full_parse=True, filter_keys=False):
        """
        TODO: Doc
        """
        print("Run Reports...")
        print(f"Working Dir: {os.getcwd()}")

        # Prepare the paths
        output_folder = "logtools_output"

        if not os.path.exists(output_folder):
            print(f"Creating output folder: {output_folder}")
            os.mkdir(output_folder)
        else:
            print(f"Output folder: {output_folder} exists")

        output_path_merged = os.path.join(output_folder, "mw_log.txt")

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

        if full_parse:
            # HTML output formats
            output_path_html_merged = os.path.join(output_folder, "mw_log.html")
            log_merged.export_as_html(output_path_html_merged)

        # Consts
        consts_text = log_pa.consts_to_string()

        output_path_consts = os.path.join(output_folder, "mw_consts.txt")

        with open(output_path_consts, mode="w") as file:
            file.write(consts_text)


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
        test_types = log_merged.evaluate_values("type")
        print_evaluate(test_types, "Event types")

        test_types = log_merged.evaluate_values("evt")
        print_evaluate(test_types, "PA0 events (evt)", 0)

        test_types = log_merged.evaluate_values("p")
        print_evaluate(test_types, "Tag PIDs (p)", 0)

        test_types = log_merged.evaluate_values("P")
        print_evaluate(test_types, "Tag Process names (P)", 0)

        # test_types = log_merged.evaluate_values("free")
        # print_evaluate(test_types, "Tag free", 6)

        test_types = log_merged.evaluate_values("module")
        print_evaluate(test_types, "Tag module", 0)

        # test_types = log_merged.evaluate_values("M")
        # print_evaluate(test_types, "Tag software modules (M)", 0)

        test_types = log_merged.evaluate_values("T")
        print_evaluate(test_types, "Tag Threads (T)", 0)

        # lines = load_list("test_filter.txt")

        # Dump - process list
        # print("==== Non-canonical lines ====")
        # print(log_mw.poor_formatted_items)
        #


if __name__ == "__main__":
    Reports.run(full_parse=True, filter_keys=True)
    # cProfile.run("Reports.run(full_parse=True)")

