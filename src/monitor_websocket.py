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
from threading import Thread
from websockets import exceptions


async def monitor_ws(url, ws):
    if not ws.callback:
        ws.callback = print_response
    async with websockets.connect(url, ping_timeout=None) as websocket:
        while ws.running:
            try:
                # This can throw a ConnectionClosedError if the server closes the connection.
                response = await websocket.recv()
                # We could have been waiting, if we were stopped (not running) don't send the callback.
                if ws.running:
                    ws.callback(response)
                    # asyncio.sleep(0.1)
            except exceptions.ConnectionClosedError as err:
                print("ConnectionClosedError exception.\n" + str(err))
                ws.callback("ConnectionClosedError exception.\n" + str(err))
                break


def print_response(response):
    print(datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S.%f"))
    try:
        print(json.dumps(json.loads(response), indent=4))
    except (json.JSONDecodeError, ValueError):
        pprint.pprint(response)
    sys.stdout.flush()


class MonitorWebsocket(Thread):
    """

    A few solutions here:
    https://stackoverflow.com/questions/47895765/use-asyncio-and-tkinter-or-another-gui-lib-together-without-freezing-the-gui/47920128#47920128
    """

    def __init__(self, ip, port: int = 9005, api: str = None, callback=None, **kwargs):

        super().__init__(target=self.work, **kwargs)
        self.ip = ip
        self.api = api
        self.port = port
        self.callback = callback
        self.running = False

        url = f'ws://{ip}:{port}/{api}'
        self.url = url
        print(url)

    def work(self):
        """
        The Thread's main function.
        """
        print("Thread working")
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            self.running = True
            asyncio.run(monitor_ws(self.url, self))
        except KeyboardInterrupt:
            # Quash full stack trace when CTRL-C exiting in shell.
            print(" - Keyboard interrupt, exiting.")
        except asyncio.exceptions.CancelledError:
            print(" - Cancelled interrupt, exiting.")
        except websockets.exceptions.ConnectionClosedError as err:
            print(" - ConnectionClosed, exiting.")
            self.callback("Websocket ConnectionClosedError exception.\n" + str(err))
        except TimeoutError:
            print(" - Timeout, exiting.")
            self.callback("Websocket Timeout exception")
        except websockets.exceptions.InvalidMessage as err:
            print(" - Invalid, exiting.")
            self.callback("Websocket InvalidMessage exception.\n" + str(err))

    def kill(self):
        print("Thread killing")
        self.running = False
