import http.server
import socketserver
import socket

# Define the IP and port for the server
IP = "2a02:8070:6388:8860:c787:877b:2d91:dcb1"  # This represents the IPv6 any address
PORT = 44800

# Create a custom request handler that serves three HTML files
class MyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/main_site.html':
            self.path = 'main_site.html'
        elif self.path == '/create_2.html':
            self.path = 'create_2.html'
        elif self.path == '/create_2.html':
            self.path = 'create_2.html'
        return super().do_GET()

# Create an IPv6 server socket
with socket.socket(socket.AF_INET6, socket.SOCK_STREAM) as server_socket:
    server_socket.bind((IP, PORT))
    server_socket.listen(5)
    print(f"Server is running at http://[{IP}]:{PORT}")

    # Serve requests concurrently
    with socketserver.ThreadingTCPServer((IP, PORT), MyHandler) as httpd:
        httpd.serve_forever()
