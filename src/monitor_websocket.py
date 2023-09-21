#! /usr/bin/python3
#
# Example Usage:
#  Basic usage:
#    ./monitor-websocket.py 10.18.21.38 as/apps/status
#
#  Output to file and screen:
#    ./monitor-websocket.py 10.18.21.38 as/apps/status | tee as-apps-status.txt

import asyncio
import websockets
import json
import pprint
import datetime
import sys


async def monitor_ws(url, ws):
    if not ws.callback:
        ws.callback = print_response
    async with websockets.connect(url, ping_timeout=None) as websocket:
        while True:
            response = await websocket.recv()
            ws.callback(response)


def print_response(response):
    print(datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S.%f"))
    try:
        print(json.dumps(json.loads(response), indent=4))
    except:
        pprint.pprint(response)
    sys.stdout.flush()


class MonitorWebsocket():
    """

    A few solutions here:
    https://stackoverflow.com/questions/47895765/use-asyncio-and-tkinter-or-another-gui-lib-together-without-freezing-the-gui/47920128#47920128
    """

    def __init__(self, ip, port: int = 9005, api: str = None, callback=None):

        self.ip = ip
        self.api = api
        self.port = port
        self.callback = callback

        url = f'ws://{ip}:{port}/{api}'
        self.url = url
        print(url)

    def run(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            asyncio.run(monitor_ws(self.url, self))
        except KeyboardInterrupt:
            # Quash full stack trace when CTRL-C exiting in shell.
            print(" - Keyboard interrupt, exiting.")
        except asyncio.exceptions.CancelledError:
            print(" - Cancelled interrupt, exiting.")
        except websockets.exceptions.ConnectionClosedError:
            print(" - ConnectionClosed, exiting.")

    def kill(self):
        ...
