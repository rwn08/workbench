"""
A web server to pass on HTTP requests to Glass REST APIs.
To be run on Glass device (default port 5000).

This is part of Autumn 2025 LabWeek "Event Horizon" project to explore possibilities presented by putting
"RDK on the outside".

E.g.
Soft remotes on iOS/Android devices
Home automation
'Hand-off' (bounce) playback on Monarch to Glass device (or visa-versa)

WIP
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json

slogans = [
    b"We control the vertical...",
    b"All your base... are belong to us.",
    b"Now we have a web server, ho, ho, ho..."
]
request_count_get = 0
request_count_post = 0

last_post = ""


class JSONPOSTHandler(BaseHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def do_GET(self):

        global request_count_get
        global request_count_post
        global slogans
        request_count_get += 1

        if self.path == '/favicon.ico':
            self.send_response(204)
            self.end_headers()
            return

        # Respond with a simple message
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()

        text = b"Hello RDK relay!\n\nThis is a response to a GET request.\n\n"
        text += slogans[request_count_get % len(slogans)]
        text += b"\nGET count: " + str(request_count_get).encode('utf-8') + b"\n"
        text += b"\nPOST count: " + str(request_count_post).encode('utf-8') + b"\n"
        text += b"\nLast POST body: " + str(last_post).encode('utf-8') + b"\n"

        self.wfile.write(text)

    def send_post(self, url, data, headers=None):
        if headers is None:
            headers = {
                "Content-Type": "application/json"
            }

        import requests
        try:
            print(f'Relaying>>> POST request to: {url}, with data: {data}')
            response = requests.post(url, json=data, headers=headers)
            return response
        except Exception as e:
            print(f"Error sending POST request: {e}")
            return None

    def curl_comand_extract_d_term(self, command: str) -> str:
        d_term = ""
        i_d = command.find(" -d '")
        if i_d > -1:
            command = command[i_d + 5:]
            i_end = command.find("' ")
            if i_end > -1:
                d_term = command[0:i_end]
        return d_term

    def curl_command_extract_url(self, command: str) -> str:
        url = ""
        i_url = command.find("http://")
        if i_url > -1:
            command = command[i_url:]
            i_space = command.find(" ")
            if i_space > -1:
                command = command[0:i_space].rstrip()
            url = f"{command}"  # Example URL for the relay server
        return url

    def do_POST(self):
        global request_count_post
        request_count_post += 1

        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        print(f"{self.client_address} - Received POST request on path: {self.path}, count {request_count_post}")
        global last_post
        last_post = post_data.decode('utf-8')

        # Check for /command path
        if self.path != '/command':
            self.send_response(404)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            error_message = {
                "status": "error",
                "message": "Not Found"
            }
            self.wfile.write(json.dumps(error_message).encode('utf-8'))
            return

        # Try to parse JSON
        try:
            json_data = json.loads(post_data)
            # Log the received JSON data
            print(f"Received JSON data: {json_data}")

            command: str = json_data['command']

            url = self.curl_command_extract_url(command)
            print(f"Extracted URL: {url}")
            d_term = self.curl_comand_extract_d_term(command)
            print(f"Extracted -d term: {d_term}")
            json_data = {}
            if d_term:
                json_data = json.loads(d_term)

            response = self.send_post(url, json_data)

            # print(f"Command result: {result}")

            # response = {
            #     "status": "success",
            #     "received": json_data
            # }
            response_bytes = json.dumps(response, indent=2).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(response_bytes)
        except json.JSONDecodeError as e:
            print(f"RDK Relay JSON decode error: {post_data}, {e.msg}, col: {e.colno}, line {e.lineno}")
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
    print(f"Starting JSON server on port {port}...")
    httpd.serve_forever()


if __name__ == "__main__":
    run(port=5000)
