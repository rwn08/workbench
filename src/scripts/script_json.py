"""
Run a Json script

To run:

python3 script_json.py 192.168.1.18 ../../test_scripts/simple.json
"""
import sys

sys.path.insert(0, '..')
sys.path.insert(0, '../..')
sys.path.insert(0, './scripts')

from scripts.script_framework import ScriptFramework
from scripts.script_utils import script_init_llama

if __name__ == '__main__':
    print("Runs a Json script")

    # The (Glass) ip used here is ONLY used if no arg1 is added on the command line and no LLAMA_IP="xx.xx.xx.xx" variable defined in the shell
    llama = script_init_llama(ip="10.54.229.73")
    print("Using IP: " + llama.ip)

    # Param 2 - script
    json_script = None
    if len(sys.argv) > 2:
        json_script = sys.argv[2]
        print("JSON script: " + json_script)
    else:
        json_script = "../../test_scripts/simple.json"

    script = ScriptFramework(llama, json_path=json_script)
    script.setup()

    script.run()
    script.monitor()
