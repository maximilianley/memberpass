import asyncio
import sys
import ssl
import socket
import json
sys.path.append('/home/chino/.local/lib/python3.10/site-packages')
sys.path.append('/home/chino/Documents/ideen/membership_site/backend/')
import websockets
import data_manipulation_4 as backend

async def handle_socket_connection(websocket, path):
    
    access = backend.DataAccess()
    # This function handles WebSocket connections.
    async for message in websocket:
        # Receive a message from the client
        # print("Master Windu")
        try:
            json_message = json.loads(message)
            response = access.process_client_request(json_message)
            response = json.dumps(response)
            await websocket.send(response)
        except Exception as e:
            print("Server exception:")
            print(e)

def passFileMappingReference(file_mappings_dict):
    backend.DataAccess.host_file_mappings = file_mappings_dict
    print("Passed file-mappings reference used for page and resource indexes.")

IP_ADDRESS = "2a02:8070:6388:8860:709b:74cd:ef45:e976"
PORT = 480 # nicht der https 443 port, denn der der ist für das website-hosting bestimmt

# Path to your SSL certificate and private key
SSL_CERTIFICATE_PATH = 'C:\\Certbot\\live\\torcik.dynv6.net\\fullchain.pem'
SSL_PRIVATE_KEY_PATH = 'C:\\Certbot\\live\\torcik.dynv6.net\\privkey.pem'

# Create an SSL context
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ssl_context.load_cert_chain(SSL_CERTIFICATE_PATH, SSL_PRIVATE_KEY_PATH)

# set the maximal size of messages to be received
MAX_MESSAGE_SIZE = 6 * 1024 * 1024  # 6 MB in bytes

def setIPv6andPort(ipv6, port):
    IP_ADDRESS = ipv6
    PORT = port

def run_websocket(event_loop):
    print("Websocket.")

    # Start the WebSocket server on the specified IPv6 host and port
    start_server = websockets.serve(
                                    handle_socket_connection,
                                    IP_ADDRESS,
                                    PORT,
                                    family = socket.AF_INET6,
                                    ssl = ssl_context,
                                    max_size = MAX_MESSAGE_SIZE
                                    )  # Listen on all IPv6 interfaces
    
    # Run the server indefinitely
    # asyncio.get_event_loop().run_until_complete(start_server)
    event_loop.run_until_complete(start_server)
    
    print("Setting server to run indefinitely.")
    # asyncio.get_event_loop().run_forever()
    event_loop.run_forever()
    
    print("Server stopped.")

