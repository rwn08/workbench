"""
Sky network specific tests.

VPN blocks the Llama SSH port, so we should be able to test for that.
"""
from process_utils import process_command_neo


def check_on_vpn():
    """
    Simple (crude) check to see if we're inside the Sky VPN.

    Assumes a successful ping response contains "bytes from"...
    Don't know if this is portable - ONLY tested on Mac.
    Mac example:
        64 bytes from 10.72.49.71: icmp_seq=0 ttl=60 time=33.482 ms
    All failures default to concluding NOT on VPN - could be a source of false negatives.
    """
    # FIXME: Changed to our.intranet.sky (but has expired cert) + now seems to timeout
    # today.at.sky AND wiki.at.sky are now accessible outside of VPN
    command_array = ['ping', '-c', '1', 'our.intranet.sky']
    response = process_command_neo(command_array, quiet=True)
    result = False
    for line in response.get_lines():
        if line.find("bytes from") > -1:
            result = True
            break

    return result
