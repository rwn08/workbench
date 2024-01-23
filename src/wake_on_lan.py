"""
Wake on LAN

From:
https://en.wikipedia.org/wiki/Wake-on-LAN
"""
import socket


def wake_on_lan(lunaMacAddress: bytes):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    magic = b'\xff' * 6 + lunaMacAddress * 16
    s.sendto(magic, ('<broadcast>', 7))


def wake_on_lan_from_string(addr: str):
    """

    @param addr: D4:52:EE:84:49:3C
    """
    import binascii
    if len(addr) == 17:
        addr = addr.replace(':', '')
    macbytes = binascii.unhexlify(addr)
    # return wake_on_lan(b'\xD4\x52\xEE\x4A\x2F\xCF')
    return wake_on_lan(macbytes)


if __name__ == '__main__':
    # pass to wol the mac address of the Ethernet port of the appliance to wakeup
    wake_on_lan(b'\xD0\x58\xFC\xFF\xE9\x05')
