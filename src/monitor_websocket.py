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
        """
        Creates a new MonitorWebsocket thread. You need to call start() to begin the thread.
        @param ip: str
        @param port: int
        @param api: str
        @param callback: fn(text)
        @param kwargs:
        """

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
        This is called by the Thread's start() method. Client code should call start() to begin the thread.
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


class SniffWebsocket(MonitorWebsocket):
    """
    Grabs a single ws response, feeding the output to the callback fn.
    Does not need to be explicitly started, as it is a single-shot and shuts down after the response.
    It IS asynchronous, so it will not block the main thread.
    """

    def callback_wrapper(self, response):
        try:
            print(json.dumps(json.loads(response), indent=4))
        except (json.JSONDecodeError, ValueError):
            pprint.pprint(response)
        if self._callback:
            self._callback(response)
        self.running = False
        print("SniffWebsocket callback_wrapper done")

    def __init__(self, ip, port: int = 9005, api: str = None, callback=None, **kwargs):
        self._callback = callback
        super().__init__(ip, port, api, self.callback_wrapper, **kwargs)
        self.start()
