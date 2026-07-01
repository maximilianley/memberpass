"""
import time
import threading
import socket
import socketserver
import ssl
from http.server import CGIHTTPRequestHandler, HTTPServer
import os
import sys
sys.path.append("C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\") # path to paypal_communication 

class Handler(CGIHTTPRequestHandler):
    def do_GET(self):
        resource_path = self.path
        resource_path = trimResourcePath(resource_path)
        if resource_path in file_mappings:
            file_path = file_mappings[resource_path]
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()

            with open(file_path, "rb") as file:
                self.wfile.write(file.read())
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'File not found')


ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ssl_context.load_cert_chain('C:\\Certbot\\live\\memberpass.dynv6.net\\fullchain.pem',
                            'C:\\Certbot\\live\\memberpass.dynv6.net\\privkey.pem')

PORT_NUMBER = 443 
IPv6_ADDRESS = '2a02:8070:6388:8860:709b:74cd:ef45:e976'
addr = (IPv6_ADDRESS, PORT_NUMBER)
wrapped_socket = None

def initialize_socket():
    global wrapped_socket
    #addr = (IPv6_ADDRESS, PORT_NUMBER)
    sock = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(addr)
    sock.listen(5) # I think make it bigger i.o. to accept more client connections 

    wrapped_socket = ssl_context.wrap_socket(sock, server_side=True)
    #wrapped_socket = sock
    #wrapped_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

# Launch 100 listener threads.
class Thread(threading.Thread):
    def __init__(self, i):
        threading.Thread.__init__(self)
        self.i = i
        self.daemon = True
        self.start()

    def run(self):
        httpd = HTTPServer(addr, Handler, False)
        #wrapped_socket = ssl_context.wrap_socket(sock, server_side=True)
        httpd.socket = wrapped_socket
        print('Started httpserver ' + str(self.i) + ' on port ', PORT_NUMBER)
        httpd.serve_forever()

class DataCleanup(threading.Thread):
    def __init__(self):
        threading.Thread.__init__(self)
        self.daemon = True
        self.start()

    def run(self):
        print("Cleanup Thread started.")
        while True:
            time.sleep(cleanup_pause_seconds)
            print("Hello Borat")

def run_hosting():
    initialize_socket()
    thread_amount = 10 # possible client connections 
    [Thread(i) for i in range(thread_amount)]
    time.sleep(60*60*24*7) # 1 settimana

"""



# suggerimento di ChatGPT:

import socket
import ssl
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import sys
sys.path.append("C:/Users/maxim/Documents/idee/membership_site/backend/")

class ProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        host = "memberpass.dynv6.net"  # The actual host to forward requests to
        port = 443  # The port to forward requests to

        # Forward the request to the actual server
        with socket.create_connection((host, port)) as sock:
            # Send the original request
            sock.sendall(self.requestline.encode("utf-8"))
            sock.sendall(b"\r\n")
            for header, value in self.headers.items():
                sock.sendall(f"{header}: {value}\r\n".encode("utf-8"))
            sock.sendall(b"\r\n")

            # possible code to also send a body, but for my usecase not necessary
            '''
            content_length = self.headers.get('Content-Length')
            if content_length:
                body = self.rfile.read(int(content_length))
                sock.sendall(body)
            '''

            # Receive the response from the actual server
            response = b""
            '''
            while True:
                data = sock.recv(500000) # 500KB;  'data' is a chunk of data received from the server. Could be various chunks
                if not data: # if this should evaluate to True, then data == b""  (empty)
                    break
                response += data
            '''
            response = sock.recv(500000)

        # Send the response back to the client
        print(response.decode('utf-8'))
        #self.send_response(200)
        #self.send_header("Content-type", "text/html")
        #self.end_headers()
        #self.wfile.write(response) # forward content


# Set up the SSL context
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ssl_context.load_cert_chain('cert.pem', 'key.pem')  # Update with your certificate and key paths

PORT_NUMBER = 443 #80 for HTTP, 443 for HTTPS   #44800
IPv6_ADDRESS = '2a02:8070:6388:8860:709b:74cd:ef45:e976'
addr = (IPv6_ADDRESS, PORT_NUMBER)
wrapped_socket = None

def initialize_socket():
    global wrapped_socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(addr)
    sock.listen(5) # I think make it bigger i.o. to accept more client connections 

    wrapped_socket = ssl_context.wrap_socket(sock, server_side=True)

class Thread(threading.Thread):
    def __init__(self, i):
        threading.Thread.__init__(self)
        self.i = i
        self.daemon = True
        self.start()

    def run(self):
        httpd = HTTPServer(addr, ProxyHandler, False)
        #wrapped_socket = ssl_context.wrap_socket(sock, server_side=True)
        httpd.socket = wrapped_socket
        print('Started httpserver ' + str(self.i) + ' on port ', PORT_NUMBER)
        httpd.serve_forever()

def run_hosting():
    initialize_socket()
    thread_amount = 10 # qualè il senso di creare diversi thread?
    [Thread(i) for i in range(thread_amount)]
    # DataCleanup()
    #time.sleep(9e9)
    time.sleep(60*60*24*7) # 1 settimana

# print("Proxy server running at", addr)
# server.serve_forever()


