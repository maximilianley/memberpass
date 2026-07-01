import time
import threading
import socket
import socketserver
import ssl
from http.server import CGIHTTPRequestHandler, HTTPServer
import os
import sys
sys.path.append("C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\") # path to paypal_communication 
import paypal_communication_2 as paypal_communication

running_websocket = None # the running websocket instance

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

html_files_path = 'C:\\Users\\maxim\\Documents\\idee\\membership_site\\'
qr_images_path = 'C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\qrcodes\\qr_code_images_2\\'
pass_images_path = 'C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\pass_images\\'
pass_videos_path = 'C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\pass_videos\\'

main_page = "main_site8.html"
view_page = "view_16.html"
acquire_page = "acquire_5.html"
create_page = "create_12.html"
scan_qr_code_page = "scan_qr_code_3.html"
acquisitions_page = "acquisitions_3.html"
pass_controll_page = "pass_controll_3.html"
login_register_page = "login_register_4.html"
language_page = "language2.html"
general_code_script = "general_code_2.js"
verif_success_sound = "verification_ok_sound.mp3"
verif_failure_sound = "verification_error_sound.mp3"
logo_png_file = "mplogo10.png"

file_mappings = {
    "/": f"{html_files_path}{main_page}",
    f"/{create_page}": f"{html_files_path}{create_page}",
    f"/{view_page}": f"{html_files_path}{view_page}",
    f"/{acquire_page}": f"{html_files_path}{acquire_page}",
    f"/{login_register_page}": f"{html_files_path}{login_register_page}",
    f"/{acquisitions_page}": f"{html_files_path}{acquisitions_page}",
    f"/{language_page}": f"{html_files_path}{language_page}",
    "/qrtest2.png": f"{html_files_path}qrtest2.png",
    "/memberpassIcon.ico": f"{html_files_path}memberpassIcon.ico",
    "/favicon.ico": f"{html_files_path}favicon.ico",
    f"/{logo_png_file}": f"{html_files_path}{logo_png_file}",
    f"/{scan_qr_code_page}": f"{html_files_path}{scan_qr_code_page}",
    f"/{general_code_script}": f"{html_files_path}{general_code_script}",
    "/html5_scan_alter.js": f"{html_files_path}html5_scan_alter.js",
    f"/{pass_controll_page}": f"{html_files_path}{pass_controll_page}",
    f"/{verif_success_sound}": f"{html_files_path}{verif_success_sound}",
    f"/{verif_failure_sound}": f"{html_files_path}{verif_failure_sound}"
}

for name in os.listdir(pass_images_path):
    file_mappings[f"/{name}"] = f"{pass_images_path}{name}"

for name in os.listdir(pass_videos_path):
    file_mappings[f"/{name}"] = f"{pass_videos_path}{name}"

for name in os.listdir(qr_images_path):
    file_mappings[f"/{name}"] = f"{qr_images_path}{name}"

RESOURCE_EXCLUSION_PREFIX = "?EXCLUSION_PARAMETER"
paypal_capture_verification_endpoint = "paypalCaptureVerification"
paypal_cancel_payment_endpoint = "paypalCancelPayment"

def trimResourcePath(s):
    # Find the index of RESOURCE_EXCLUSION_PREFIX in the string
    index = s.find(RESOURCE_EXCLUSION_PREFIX)
    
    # If RESOURCE_EXCLUSION_PREFIX is found, trim the string from that index
    if index != -1:
        return s[:index]
    #else:
    #    return s
    
    index = s.find(paypal_capture_verification_endpoint)
    if index != -1:
        paypal_communication.capture_payment(s)
        return f"/{acquisitions_page}"

    index = s.find(paypal_cancel_payment_endpoint)
    if index != -1:
        return f"/{acquisitions_page}"
            
    return s

class Handler(CGIHTTPRequestHandler):
    def do_GET(self):
        resource_path = self.path
        resource_path = trimResourcePath(resource_path)
        if resource_path in file_mappings:
            file_path = file_mappings[resource_path]
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8') # non sono soltanto dati di tipo text/html, ma sembra funzionare comunque con solo text/html 
            self.end_headers()

            with open(file_path, "rb") as file:
                read_file = file.read()
                self.wfile.write(read_file)
                # self.wfile.write("#########".encode('utf-8')) # <-- must be byte-like and not a string.
                # quello che sto cercando di fare qui è mandare un string alla fine, come terminazione (sarebbe un chunk?).
                # al'lo stesso tempo però voglio anche vedere se il client riesce a rendere il website o no, con questo messaggio di terminazione addizzionale 
                # print("SENT FILE")
                # print(read_file)
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'File not found')
            #print("File not found")

# Create an SSL context to enable HTTPS
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
#ssl_context.load_cert_chain('/etc/letsencrypt/live/torcik.dynv6.net/fullchain.pem', '/etc/letsencrypt/live/torcik.dynv6.net/privkey.pem')
ssl_context.load_cert_chain('C:\\Certbot\\live\\torcik.dynv6.net\\fullchain.pem',
                            'C:\\Certbot\\live\\torcik.dynv6.net\\privkey.pem')
#C:\Users\dietm\Documents\win11_elitebook_files\ideen\membership_site\certificate\letsencrypt\torcik.dynv6.net\torcik.dynv6.net
# Create ONE socket.

PORT_NUMBER = 443 #80 for HTTP, 443 for HTTPS   #44800
IPv6_ADDRESS = '2a02:8070:6388:8860:709b:74cd:ef45:e976'
addr = (IPv6_ADDRESS, PORT_NUMBER)
wrapped_socket = None

# this here is the global scope 

def setIPaddressAndPort(ip_address, port):
    global IPv6_ADDRESS
    global PORT_NUMBER
    global addr
    IPv6_ADDRESS = ip_address
    PORT_NUMBER = port
    addr = (IPv6_ADDRESS, PORT_NUMBER) # muss global sein

def setPaypalFields():
    try: # try of if ?
        paypal_communication.paypal_payment_token_mapping = running_websocket.paypal_payment_token_mapping
        #print(f"from hosting: {id(paypal_communication.paypal_payment_token_mapping)}")
    except:
        #print("NOO!")
        pass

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

cleanup_pause_seconds = 120 # 2 Minuten
# dont worry about data cleanup for now. This is meant to remove pass_images at runtime and consequentially update the
# file_mappings variable at runtime, which hosts the images. But worry about this when you start to implement a feature
# for removing a pass, or editing a pass.
# You dont need to host qr-code-images because they are so small they can be encoded in base64 and sent like that (the base64 is not too big)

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
    thread_amount = 10
    [Thread(i) for i in range(thread_amount)]
    # DataCleanup()
    #time.sleep(9e9)
    time.sleep(60*60*24*7) # 1 settimana
