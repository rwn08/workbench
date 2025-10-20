from http.server import BaseHTTPRequestHandler, HTTPServer
import json

slogans = [
    b"We control the vertical...",
    b"All your base... are belong to us.",
    b"Now we have a web server, ho, ho, ho..."
]
request_count_get = 0


class JSONPOSTHandler(BaseHTTPRequestHandler):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def do_GET(self):

        global request_count_get
        global slogans

        if self.path == '/favicon.ico':
            self.send_response(204)
            self.end_headers()
            return

        # Respond with a simple message
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()

        text = b"Hello Rich!\n\nThis is a response to a GET request.\n\n"
        text += slogans[request_count % len(slogans)]
        text += b"\nCount: " + str(request_count).encode('utf-8') + b"\n"
        request_count += 1

        self.wfile.write(text)

    def send_post(self, url, data, headers=None):
        if headers is None:
            headers = {
                "Content-Type": "application/json"
            }

        import requests
        try:
            response = requests.post(url, json=data, headers=headers)
            return response
        except Exception as e:
            print(f"Error sending POST request: {e}")
            return None

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        print(f"{self.client_address} - Received POST request on path: {self.path}")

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

            command = json_data['command']

            url = "http://localhost:9001/execute"  # Example URL for the relay server
            self.send_post(url, json_data)

            # print(f"Command result: {result}")

            response = {
                "status": "success",
                "received": json_data
            }
            response_bytes = json.dumps(response, indent=2).encode('utf-8')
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
    print(f"Starting JSON server on port {port}...")
    httpd.serve_forever()


if __name__ == "__main__":
    run()
