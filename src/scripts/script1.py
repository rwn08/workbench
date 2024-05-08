"""
Test script
"""
from src import LlamaDevice
import sys


def hello():
    """
    """
    ...


if __name__ == '__main__':
    print("Test script")
    print('Set environment variable LLAMA_IP="192.168.1.x"')

    ip = None
    if len(sys.argv) > 1:
        ip = sys.argv[1]
        print("IP=" + ip)

    llama = LlamaDevice(ip)

    ip = llama.ip
    print("Using IP: " + ip)

    llama.logs_copy()
