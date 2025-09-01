from http.server import BaseHTTPRequestHandler, HTTPServer
import json


class JSONPOSTHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        # Try to parse JSON
        try:
            json_data = json.loads(post_data)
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


def run(server_class=HTTPServer, handler_class=JSONPOSTHandler, port=8081):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Starting JSON server on port {port}...")
    httpd.serve_forever()


if __name__ == "__main__":
    run()
