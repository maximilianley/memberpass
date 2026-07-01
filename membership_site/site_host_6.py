#!/usr/bin/python
# from BaseHTTPServer import BaseHTTPRequestHandler,HTTPServer
from http.server import BaseHTTPRequestHandler,HTTPServer
import socket

PORT_NUMBER = 44800

# Dictionary to map requested URLs to corresponding file paths
file_mappings = {
    "/": "/home/chino/Documents/ideen/membership_site/main_site.html",
    "/create_2.html": "/home/chino/Documents/ideen/membership_site/create_2.html",
    "/favicon.ico": "/home/chino/Documents/ideen/membership_site/favicon.ico"
}

# This class will handle any incoming request from
# a browser 
class myHandler(BaseHTTPRequestHandler):

    # Handler for the GET requests
    def do_GET(self):
        print   ('Get request received')
        if self.path in file_mappings:
            print("Valid path")
            file_path = file_mappings[self.path]
            self.send_response(200)
            self.send_header('Content-type','text/html')
            self.end_headers()
            # Send the html message
            #self.wfile.write("Hello World !")
            with open(file_path, "rb") as file:
                self.wfile.write(file.read())
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'File not found')

try:
    # Create a web server and define the handler to manage the
    # incoming request
    server = HTTPServer(('2a02:8070:6388:8860:1a82:be78:eee0:4a07', PORT_NUMBER), myHandler, bind_and_activate=False)
    server.socket = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
    server.server_bind()
    server.server_activate()
    print ('Started httpserver on port ' , PORT_NUMBER)

    # Wait forever for incoming http requests
    server.serve_forever()

except KeyboardInterrupt:
    print ('^C received, shutting down the web server')
    server.socket.close()
