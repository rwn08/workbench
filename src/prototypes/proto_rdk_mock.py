"""
A webserver to MOCK REST API responses (very simply). To allow testing of
    proto_rdk_relay.py
on MAC/PC.

This is a *GET* NOT yet supported
curl -s http://127.0.0.1:9001/as/system/information

POST - works
curl -X POST -s -d '{"jsonrpc":"2.0","id":"3","method": "org.rdk.System.getSerialNumber"}' http://127.0.0.1:9998/jsonrpc

WIP
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json

import argparse

request_count_get = 0
request_count_post = 0


class JSONPOSTHandler(BaseHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def do_GET(self):

        global request_count_get
        global request_count_post
        request_count_get += 1

        if self.path == '/favicon.ico':
            self.send_response(204)
            self.end_headers()
            return

        # Respond with a simple message
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()

        text = b"This is RDK mock to a GET request.\n\n"
        text += b"\nGET count: " + str(request_count_get).encode('utf-8') + b"\n"
        text += b"\nPOST count: " + str(request_count_post).encode('utf-8') + b"\n"

        self.wfile.write(text)

    def do_POST(self):
        global request_count_post
        request_count_post += 1

        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        print(f"{self.client_address} - Received POST request on path: {self.path}, count {request_count_post}")

        # Check for /command path
        # if self.path != '/command':
        #     self.send_response(404)
        #     self.send_header('Content-Type', 'application/json')
        #     self.end_headers()
        #     error_message = {
        #         "status": "error",
        #         "message": "Not Found"
        #     }
        #     self.wfile.write(json.dumps(error_message).encode('utf-8'))
        #     return

        # Try to parse JSON
        try:
            json_data = json.loads(post_data)
            # Log the received JSON data
            print(f"RDK Mock received JSON data: {json_data}")

            # Prepare a mock response
            response = {
                "jsonrpc": "2.0",
                "id": 3,
                "result": "FormatRgb444"
            }

            response_bytes = (json.dumps(response, indent=2) + "\n").encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(response_bytes)
        except json.JSONDecodeError:
            self.send_response(400)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            error_message = {
                "status": "error",
                "message": "Invalid JSON"
            }
            self.wfile.write(json.dumps(error_message).encode('utf-8'))


def run(server_class=HTTPServer, handler_class=JSONPOSTHandler, port=5000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Starting RDK Mock JSON server on port {port}...")
    httpd.serve_forever()


if __name__ == "__main__":
    # Check for args --rdk or --as
    arg_parser = argparse.ArgumentParser()
    arg_parser.add_argument('-p', '--port', type=int, help='Port to listen on')
    arg_parser.add_argument('-a', '--asr', action="store_true", help='Run as AS, port 9001')
    arg_parser.add_argument('-r', '--rdk', action="store_true", help='Run as RDK, port 9998')
    args = arg_parser.parse_args()

    port = 9998

    if args.port:
        port = args.port
    else:
        if args.rdk:
            port = 9998
        elif args.asr:
            port = 9001

    # 9001 == AS
    # 9998 == RDK
    print(f"Target port {port}")
    run(port=port)
