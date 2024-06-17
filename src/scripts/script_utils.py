import sys

from llama_device import LlamaDevice


def script_init_llama(ip=None):
    """
    Creates LlamaDevice with IP evaluated in the following order:
    1. Command line argument
    2. Parameter to this call
    3. LLAMA_IP environment variable
    4. Hard coded

    """
    if len(sys.argv) > 1:
        ip = sys.argv[1]
        print("IP=" + ip)
    llama = LlamaDevice(ip, vpn_check=False)

    # Fallback
    if not llama.ip:
        llama.ip = "192.168.1.9"

    return llama
