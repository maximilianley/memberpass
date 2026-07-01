import time
import threading
import socket
import socketserver
import ssl
from http.server import CGIHTTPRequestHandler, HTTPServer

# Dictionary to map requested URLs to corresponding file paths
# "/": "/home/chino/Documents/ideen/membership_site/main_site3.html",
"""
noch aus Ubuntu vom elitebook

    "/": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\main_site5.html",
    "/maxi_site.html": "/home/chino/Documents/ideen/membership_site/maxi_site.html",
    "/torcik.png": "/home/chino/Documents/ideen/membership_site/torcik.png",
    "/wwwwwww": "/home/chino/Documents/ideen/membership_site/qr_scanner_test.html",
    "/create_4.html": "/home/chino/Documents/ideen/membership_site/create_4.html",
    "/create_6.html": "/home/chino/Documents/ideen/membership_site/create_6.html",
    "/view_5.html": "/home/chino/Documents/ideen/membership_site/view_5.html",
    "/acquire.html": "/home/chino/Documents/ideen/membership_site/acquire.html",
    "/favicon.ico": "/home/chino/Documents/ideen/membership_site/favicon.ico"

"""
file_mappings = {
    "/": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\main_site7.html",
    "/create_9.html": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\create_9.html",
    "/view_13.html": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\view_13.html",
    "/acquire_2.html": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\acquire_2.html",
    "/login_register_3.html": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\login_register_3.html",
    "/acquisitions.html": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\acquisitions.html",
    "/language.html": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\language.html",
    "/qrtest2.png": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\backend\\qrcodes\\qrtest2.png",
    "/favicon.ico": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\favicon.ico",
    "/scan_qr_code.html": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\scan_qr_code.html",
    "/general_code.js": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\general_code.js",
    "/html5_scan_alter.js": "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\html5_scan_alter.js"
}

class Handler(CGIHTTPRequestHandler):
    def do_GET(self):
        if self.path in file_mappings:
            file_path = file_mappings[self.path]
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()

            with open(file_path, "rb") as file:
                self.wfile.write(file.read())
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'File not found')

# Create an SSL context to enable HTTPS
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
#ssl_context.load_cert_chain('/etc/letsencrypt/live/torcik.dynv6.net/fullchain.pem', '/etc/letsencrypt/live/torcik.dynv6.net/privkey.pem')
ssl_context.load_cert_chain('C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\certificate\\letsencrypt\\torcik.dynv6.net\\torcik.dynv6.net\\fullchain.pem',
                            'C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\certificate\\letsencrypt\\torcik.dynv6.net\\torcik.dynv6.net\\privkey.pem')
#C:\Users\dietm\Documents\win11_elitebook_files\ideen\membership_site\certificate\letsencrypt\torcik.dynv6.net\torcik.dynv6.net
# Create ONE socket.
PORT_NUMBER = 443 #80 for HTTP, 443 for HTTPS   #44800
addr = ('2a02:8070:6388:8860:406d:44b7:c15e:3235', PORT_NUMBER)
sock = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(addr)
sock.listen(5)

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

thread_amount = 10
[Thread(i) for i in range(thread_amount)]
#time.sleep(9e9)
time.sleep(60*60*24) # 1 giorno
