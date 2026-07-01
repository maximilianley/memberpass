import http.server
import socket

# Dictionary to map requested URLs to corresponding file paths
file_mappings = {
    "/": "/home/chino/Documents/ideen/membership_site/main_site.html",
    "/create_2.html": "/home/chino/Documents/ideen/membership_site/create_2.html",
    "/favicon.ico": "/home/chino/Documents/ideen/membership_site/favicon.ico"
}

global httpd
# Specify the IPv6 address and port when creating the server
ipv6_address = "2a02:8070:6388:8860:7e48:1467:1613:a82a"  # Listen on all available IPv6 addresses
port = 44800

server_address = (ipv6_address, port)

class MyHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Content-Type", "text/html; charset=utf-8")
        super().end_headers()

    def do_GET(self):
        print("Nuova domanda")
        if self.path in file_mappings:
            # If the requested URL is in the file_mappings dictionary, serve the corresponding file
            file_path = file_mappings[self.path]
            self.send_response(200)
            self.end_headers()
            with open(file_path, "rb") as file:
                self.wfile.write(file.read())
        else:
            # If the requested URL is not found, return a 404 error
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'File not found')
        print("Closing connection to client.")
        self.wfile.close()

        '''#del(httpd)
        httpd = http.server.HTTPServer(server_address, self, bind_and_activate=False)
        httpd.socket = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        httpd.server_bind()
        httpd.server_activate()'''

        httpd.shutdown()
        print(f"Serve again")
        httpd.serve_forever()

handler = MyHandler

# Use socket.AF_INET6 to create an IPv6 socket
httpd = http.server.HTTPServer(server_address, handler, bind_and_activate=False)
httpd.socket = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
httpd.server_bind()
httpd.server_activate()

print(f"Serving on port {port} over IPv6")
httpd.serve_forever()
