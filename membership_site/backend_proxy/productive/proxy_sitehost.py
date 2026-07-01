

# suggerimento di ChatGPT:

import socket
import ssl
import time
import threading
from http.server import HTTPServer, CGIHTTPRequestHandler
import sys
import http.client
sys.path.append("C:/Users/maxim/Documents/idee/membership_site/backend/")

class ProxyHandler(CGIHTTPRequestHandler):
    def do_GET(self):
        host = "torcik.dynv6.net"  # The actual host to forward requests to
        port = 443  # The port to forward requests to
	# maybe since you are both receiving and sending on port 443, this creates a collision?
        # print("Received request:\n" + self.requestline)
        # for h,v in self.headers.items():
        #     print(f"{h}: {v}")  # contiene molte informazioni interessanti: user agent (iphone, android, o altro), ip, ...
        
        request_string = str(self.requestline)
        size_str = len(request_string)
        ite = 0
        buffer = ""
        req_list = []
        while ite < size_str:
            str_char = request_string[ite]
            if str_char == " " and len(buffer) > 0:
                req_list.append(buffer)
                buffer = ""
            else:
                buffer += str_char
            ite += 1
        if len(req_list) >= 2:
            1
            #print("Extracted request contents: pos 0: " + req_list[0] + "; pos 1: " + req_list[1])

        #Forward the request to the actual server
        #print("Setup connection to forwarding host")
        ipv6_addr = socket.getaddrinfo(host, port, socket.AF_INET6, socket.SOCK_STREAM)[0][-1]
        #print("acquired IP-Address: " + str(ipv6_addr[0]))
        response = ""
        #with socket.create_connection((host, port), timeout = 5) as sock:
        host_conn = http.client.HTTPSConnection(host, port, context = ssl.create_default_context())
        if len(req_list) >= 2:
            #print("Connection set up.")
            # Send the original request
            #sock.sendall(self.requestline.encode("utf-8"))
            #sock.sendall(b"\r\n")
            #for header, value in self.headers.items():
            #    mod_value = value
            #    if header == "Host":
            #        mod_value = host
            #        1
            #    print(f"Sending: {header}: {mod_value}")
            #    sock.sendall(f"{header}: {mod_value}\r\n".encode("utf-8"))
            #sock.sendall(b"\r\n")
            #sock.sendall("dgfthtdzjtd".encode('utf-8'))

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
            #response = sock.recv(500000)

            #host_conn.request(req_list[0], req_list[1])
            host_conn.request("GET", req_list[1])
            response = host_conn.getresponse().read()
            #print("Pollicino")

            # Send the response back to the client
            # print(response.decode('utf-8')) # solo per vedere se ricevo qualcosa
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(response) # forward content
        host_conn.close()


# Set up the SSL context
ssl_path = '/home/projects/p1/ssl_certificate/'
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ssl_context.load_cert_chain(f'{ssl_path}fullchain.pem', f'{ssl_path}privkey.pem')  # Update with your certificate and key paths

PORT_NUMBER = 443 #80 for HTTP, 443 for HTTPS   #44800
IPv6_ADDRESS = '212.132.115.94'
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
    thread_amount = 10 # qualÃ¨ il senso di creare diversi thread?
    [Thread(i) for i in range(thread_amount)]
    # DataCleanup()
    #time.sleep(9e9)
    time.sleep(60*60*24*7) # 1 settimana



