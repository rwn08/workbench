#!/user/bin/env python3

#  Sky Logtools 2020.
#
#  Richard Wakelin

import os

from logtools import LogFilePa, LogFileMw


def print_evaluate(evaluate, title=None, threshold=0):
    result = serialse_evaluate(evaluate, title, threshold)
    for line in result:
        print(line)

def serialse_evaluate(evaluate, title=None, threshold=0):
    result = []

    if title:
        result.append("========================")
        result.append(title)
        if threshold > 0:
            result.append(f"[*** Filter active >= {threshold} occurrences ***]")
        result.append(f"Items = {len(evaluate)}")
        result.append("------------------------")
    for name, value in evaluate.items():
        if value >= threshold:
            stripped = name.rstrip()
            result.append(f"{stripped} : {value}")
    if title:
        result.append("------------------------")

    return result

class Reports:

    @staticmethod
    def run():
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
        log_pa = LogFilePa("PA0.LOG")
        log_mw = LogFileMw()

        log_merged = log_mw.merge(log_pa)

        log_merged.export_as_mw(output_path_merged)

        # Test output formats
        output_path_html_merged = os.path.join(output_folder, "mw_log.html")
        log_merged.export_as_html(output_path_html_merged)

        consts_text = log_pa.consts_to_string()

        output_path_consts = os.path.join(output_folder, "mw_consts.txt")

        with open(output_path_consts, mode="w") as file:
            file.write(consts_text)

        # Test filter by items that have a trigger ID
        test_events = log_merged.subset("trigger_id")
        print("Test events trigger_id")
        print(test_events)

        test_types = log_merged.evaluate_values("type")
        print_evaluate(test_types, "Event types")

        # test_types = log_merged.evaluate_values("free")
        # print_evaluate(test_types, "Tag free", 6)

        test_types = log_merged.evaluate_values("module")
        print_evaluate(test_types, "Tag module", 0)

        # test_types = log_merged.evaluate_values("M")
        # print_evaluate(test_types, "Tag software modules (M)", 0)

        test_types = log_merged.evaluate_values("p")
        print_evaluate(test_types, "Tag PIDs (p)", 0)

        test_types = log_merged.evaluate_values("P")
        print_evaluate(test_types, "Tag Process names (P)", 0)

        test_types = log_merged.evaluate_values("T")
        print_evaluate(test_types, "Tag Threads (T)", 0)

        test_types = log_merged.evaluate_values("evt")
        print_evaluate(test_types, "PA0 events (evt)", 0)

        # lines = load_list("test_filter.txt")

        # Dump - process list
        # print("==== Non-canonical lines ====")
        # print(log_mw.poor_formatted_items)
        #

if __name__ == "__main__":
    Reports.run()
