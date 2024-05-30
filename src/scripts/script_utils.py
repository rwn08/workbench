import sys

from src import LlamaDevice


def script_init_llama():
    ip = "192.168.1.5"
    if len(sys.argv) > 1:
        ip = sys.argv[1]
        print("IP=" + ip)
    llama = LlamaDevice(ip, vpn_check=False)
    return llama
