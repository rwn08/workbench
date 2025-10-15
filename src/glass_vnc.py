import select
import socket
import sys


def read_socket(user_socket=None, length=0, debug=False):
    """
    Read bytes from the socket
    @param user_socket:
    @param length:
    @param debug:
    @return: bytes
    """
    chunks = bytearray()
    bytes_recd = 0
    user_socket.setblocking(0)
    ready = select.select([user_socket], [], [])

    if ready[0]:
        while bytes_recd < length:
            chunk = user_socket.recv(length)
            if chunk == b'':  # Empty bytes object
                raise RuntimeError("socket connection broken")
            chunks = chunks + chunk
            bytes_recd = bytes_recd + len(chunk)

    return_bytes = bytes(chunks)
    if debug:
        sys.stdout.write(f"read_socket(): num={bytes_recd} data={return_bytes}\n")
    return return_bytes


def write_socket(user_socket=None, data: bytes = None, debug=False):
    """
    Write bytes to the socket
    @param user_socket:
    @param data:
    @param debug:
    """
    if not isinstance(data, bytes):
        raise TypeError

    total_sent = 0
    msg_len = len(data)
    while total_sent < msg_len:
        sent = user_socket.send(data[total_sent:])
        if debug:
            sys.stdout.write(f"write_socket(): num={sent} data={data[total_sent:]}\n")
        if sent == 0:
            raise RuntimeError("socket connection broken")
        total_sent = total_sent + sent


def generate_key_bytes(down=False, key_code: str | None = None):
    """
    Generate the bytes sequence for the given keycode
    @param down:
    @param key_code:
    @return: bytes
    """
    if not key_code:
        key_code = ''

    template = '04010000' if down else '04000000'
    key_str = template + key_code

    bytes_to_send = bytes.fromhex(key_str)
    return bytes_to_send


def send_key_on_socket(user_socket: socket, key_name=None):
    """
    Send the key (down and up) to the socket
    @param key_name:
    @param user_socket:
    """
    key_code = GlassVnc.key_map.get(key_name)
    if not key_code:
        print('Unknown key: ' + str(key_name))
        return
    print(key_name + ':' + key_code)
    write_socket(user_socket, generate_key_bytes(True, key_code))
    write_socket(user_socket, generate_key_bytes(False, key_code))


class GlassVnc:
    """
    A VNC connection to Glass
    """
    port = 49160  # This the Q-DTH legacy port, but it still works on Glass
    # port = 5900  # This is the official IANA port for RFB server (aka VNC)

    '''
    These have been removed as when they were in the map (3 quote commented) this caused
    Python to fail to pick the later "BACK" definition up. 
    "MIC": "",
    "REMOTERAISED": "",
    '''

    # PC/Mac keyboard inputs to remote 'map' entries
    keyboard_to_remote = {
        "O": "STANDBY",
        "P": "POWER",
        "SPACE": "PLAY",

        "GRAVE": "RGYB",
        "BLACKSLASH": "RGYB",

        "RETURN": "SELECT",

        "BRACKETRIGHT": "FF",
        "BRACKETLEFT": "REW",
        "EQUAL": "CHANNEL_UP",
        "MINUS": "CHANNEL_DOWN",

        "PERIOD": "VOLPLUS",
        "COMMA": "VOLMINUS",
        "M": "MUTE",

        "Q": "QAM",
        "L": "MYLIST",
        "BACKSPACE": "BACK",
        "SLASH": "HELP",
        "G": "GUIDE",
        "ESCAPE": "HOME",
        "EQUAL": "SETTINGS",

        # Keys from the special remote sent to customers who unsubscribe
        "Y": "YOUTUBE",
        "N": "NETFLIX",

        # Keys which are no longer on the remote, but may still have their old effects
        "I": "INTERACTIVE",  # Key_apps 0x01000034
        "INFO": "INFO",  # Key_info 0x01000038
        "S": "SEARCH",
        "R": "RECORD",
        "Z": "RED",
        "X": "GREEN",
        "C": "YELLOW",
        "V": "BLUE",

        # Pseudo keys
        "B": "RCUBATTERYLOW",
    }

    @staticmethod
    def keyboard_to_remote_key(key_sym):
        result = key_sym
        remote_key = GlassVnc.keyboard_to_remote.get(key_sym.upper())
        if remote_key:
            result = remote_key
        return result

    # These are the keycode for the Q-DTH legacy port.
    key_map = {
        "STANDBY": "0000E000",
        "POWER": "0000E000",
        "PLAY": "0000E400",

        "RGYB": "0000E00C",
        "MULTICOLOUR": "0000E00C",
        "MULTICOLOR": "0000E00C",

        "UP": "0000E100",
        "LEFT": "0000E102",
        "SELECT": "0000E001",
        "ENTER": "0000E001",
        "OK": "0000E001",
        "RIGHT": "0000E103",
        "DOWN": "0000E101",

        "FF": "0000E405",
        "REW": "0000E407",
        "CHANNEL_UP": "0000E006",
        "CHANNEL_DOWN": "0000E007",

        "VOLPLUS": "0000E003",
        "VOLMINUS": "0000E004",
        "MUTE": "0000E005",

        "QAM": "0000EF0E",
        "MYLIST": "0000EF10",
        "BACK": "0000E002",
        "HELP": "0000E009",
        "GUIDE": "0000E00B",
        "HOME": "0000E00B",

        "1": "0000E301",
        "2": "0000E302",
        "3": "0000E303",
        "4": "0000E304",
        "5": "0000E305",
        "6": "0000E306",
        "7": "0000E307",
        "8": "0000E308",
        "9": "0000E309",
        "0": "0000E300",

        # Keys from the special remote sent to customers who unsubscribe
        "YOUTUBE": "0000EF12",
        "NETFLIX": "0000EF13",

        # Keys which are no longer on the remote, but may still have their old effects
        "INTERACTIVE": "0000E008",  # Key_apps 0x01000034
        "INFO": "0000E00E",  # Key_info 0x01000038
        "SEARCH": "0000E00A",
        "RECORD": "0000E403",
        "RED": "0000E200",
        "GREEN": "0000E201",
        "YELLOW": "0000E202",
        "BLUE": "0000E203",

        # Pseudo keys
        "RCUBATTERYLOW": "0000E012",
        "SETTINGS": "0000F753",
    }

    """
    XXX: Settings is currently not working, we're looking to trigger this:
    2025-10-10T10:59:33.382Z com.sky.as.system[16096]:  W InputSource.cpp:sendKeyWithFilterByte:247 T:5ec98ef2 unknown key code 83 (0x0053) received
    2025-10-10T10:59:33.384Z com.sky.as.system[16096]:  W InputSource.cpp:sendKeyWithFilterByte:247 T:5ec98ef2 unknown key code 83 (0x0053) received
    2025-10-10T10:59:33.386Z com.sky.as.apps_com.bskyb.epgui[8827]:  MainView.log: keyEvent from Hamiltron - keycode: Ethan::Key_Settings "0x0100011c (Key_Settings)" - autorepeat: false
    247 = 0xF7
    83 = 0x53
    """

    def __init__(self, ip, port=None, debug=False, timeout=3.0):
        if not port:
            port = GlassVnc.port
        # Connect to the VNC server in Glass (we MAY want to refactor this into a 'connect' method - in case we have
        # to reconnect)
        if debug:
            print("Connecting to ip=%s port=%d" % (ip, port))
        self.ip = ip
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock = self.socket
        self.connected = False
        server_address = (ip, port)

        try:
            sock.settimeout(timeout)
            if debug:
                print('Socket connecting with Timeout: ' + str(sock.gettimeout()))
            sock.connect(server_address)
        except Exception as a:
            print(a)
            raise

        # Handshake with STB
        # Read the server's protocol version announcement
        chunks = read_socket(sock, 12)

        # Send the protocol that we want to use
        server_protocol_acknowledge = bytes('SKY 000.001\n', 'utf-8')
        write_socket(sock, server_protocol_acknowledge)

        # Read the server's negotiation sequence
        chunks = read_socket(sock, 1)
        data_length = len(chunks)
        if data_length == 1:
            chunks = read_socket(sock, 1)
            second_data = len(chunks)
            if second_data == data_length:
                security_type_request = b'\x01'
                write_socket(sock, security_type_request)
                chunks = read_socket(sock, 4)
                expected = b'\x00\x00\x00\x00'
                if expected == chunks:
                    allow_other_connections = b'\x01'
                    write_socket(sock, allow_other_connections)
                    # Read the Serverinit message
                    server_init_part1 = read_socket(sock, 24)
                    name_length = int.from_bytes(server_init_part1[20:], 'big')
                    server_init_part2 = read_socket(sock, name_length)
                    if debug:
                        self.display_server_init(server_init_part1, server_init_part2, debug)
                        print("Handshake Success\n")
                    self.connected = True
                else:
                    if debug:
                        print("4 : handshake error")
            else:
                if debug:
                    print("3: Handshake error")
        else:
            if debug:
                print("Error data received")

    def __del__(self):
        self.socket.close()

    def send_key(self, key_name=None) -> None:
        """
        Send the key to the Glass
        @param key_name:
        """
        send_key_on_socket(self.socket, key_name)

    def is_connected(self) -> bool:
        """
        Is the VNC socket connected?
        @return: bool, True == connected
        """
        return self.connected

    def display_server_init(self, sp1, sp2, debug=False):
        """
        Print server init data
        @param sp1:
        @param sp2:
        @param debug:
        """
        print(f"Connected to screen name:     {str(sp2, 'UTF-8')}")
        if debug:
            print(f"   Framebuffer-width pixels:  {int.from_bytes(sp1[:2], 'big')}")
            print(f"   Framebuffer-height pixels: {int.from_bytes(sp1[2:4], 'big')}")
            print(f"   Bits per pixel:            {int.from_bytes(sp1[4:5], 'big')}")
            print(f"   Depth:                     {int.from_bytes(sp1[5:6], 'big')}")
            print(f"   BigEndian:                 {int.from_bytes(sp1[6:7], 'big')}")
            print(f"   True Color:                {int.from_bytes(sp1[7:8], 'big')}")
            print(f"   Red-max:                   {int.from_bytes(sp1[8:10], 'big')}")
            print(f"   Green-max:                 {int.from_bytes(sp1[10:12], 'big')}")
            print(f"   Blue-max:                  {int.from_bytes(sp1[12:14], 'big')}")
            print(f"   Red-shift:                 {int.from_bytes(sp1[14:15], 'big')}")
            print(f"   Green-shift:               {int.from_bytes(sp1[15:16], 'big')}")
            print(f"   Blue-shift:                {int.from_bytes(sp1[16:17], 'big')}")
            print(f"   Padding:                   {int.from_bytes(sp1[17:20], 'big')}")
            print(f"   Screen Name Length:        {int.from_bytes(sp1[20:], 'big')}")
