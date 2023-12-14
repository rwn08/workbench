"""
Sky network specific tests.

VPN blocks
"""

def check_on_vpn():
    """
    Simple (crude) check to see if we're inside the Sky VPN.

    Assumes a successful ping response contains "bytes from"...
    Don't know if this is portable - ONLY tested on Mac.
    Mac example:
        64 bytes from 10.72.49.71: icmp_seq=0 ttl=60 time=33.482 ms
    All failures default to concluding NOT on VPN - could be a source of false negatives.
    """
    from llama_device import process_command_array

    # REVIEW: Changed to our.intranet.sky (but has expired cert)
    # today.at.sky AND wiki.at.sky are now accessible outside of VPN
    command_array = ['ping', '-c', '1', 'our.intranet.sky']
    response = process_command_array(command_array, quiet=True)
    result = False
    for line in response:
        if line.find("bytes from") > -1:
            result = True
            break

    return result
