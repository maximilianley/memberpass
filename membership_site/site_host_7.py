import time, threading, socket, socketserver
from http.server import BaseHTTPRequestHandler, HTTPServer

# Dictionary to map requested URLs to corresponding file paths
file_mappings = {
    "/": "/home/chino/Documents/ideen/membership_site/maxi_site.html",
    "/torcik.png": "/home/chino/Documents/ideen/membership_site/torcik.png",
    "/wwwwwww": "/home/chino/Documents/ideen/membership_site/qr_scanner_test.html",
    "/.well-known/pki-validation/7F2D4DE7F88E398F0EED0B91A3F6E9AF.txt": "/home/chino/Documents/ideen/membership_site/7F2D4DE7F88E398F0EED0B91A3F6E9AF.txt",
    "/create_4.html": "/home/chino/Documents/ideen/membership_site/create_4.html",
    "/create_6.html": "/home/chino/Documents/ideen/membership_site/create_6.html",
    "/view_5.html": "/home/chino/Documents/ideen/membership_site/view_5.html",
    "/acquire.html": "/home/chino/Documents/ideen/membership_site/acquire.html",
    "/favicon.ico": "/home/chino/Documents/ideen/membership_site/favicon.ico"
}

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path in file_mappings:
            '''
            if self.path != '/':
                self.send_error(404, "Object not found")
                return
            '''
            file_path = file_mappings[self.path]
            self.send_response(200)
            #self.send_header('Content-type', 'text/html')
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            '''
            # serve up an infinite stream
            i = 0
            while True:
                self.wfile.write("%i " % i)
                time.sleep(0.1)
                i += 1
            '''
            with open(file_path, "rb") as file:
                    self.wfile.write(file.read())
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'File not found')

# Create ONE socket.
PORT_NUMBER = 44800#80 #44800
addr = ('2a02:8070:6388:8860:d061:21e:891c:65bf', PORT_NUMBER)
sock = socket.socket (socket.AF_INET6, socket.SOCK_STREAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(addr)
sock.listen(5)

# Launch 100 listener threads.
class Thread(threading.Thread):
    def __init__(self, i):
        threading.Thread.__init__(self)
        self.i = i
        self.daemon = True
        self.start()
    def run(self):
        httpd = HTTPServer(addr, Handler, False)

        # Prevent the HTTP server from re-binding every handler.
        # https://stackoverflow.com/questions/46210672/
        httpd.socket = sock
        httpd.server_bind = self.server_close = lambda self: None
        print ('Started httpserver '+str(self.i)+' on port ' , PORT_NUMBER)
        httpd.serve_forever()
[Thread(i) for i in range(10)]
time.sleep(9e9)
