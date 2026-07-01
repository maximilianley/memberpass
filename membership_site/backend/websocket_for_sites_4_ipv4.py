import asyncio
import sys
import ssl
import socket
import json
import traceback
sys.path.append('/home/chino/.local/lib/python3.10/site-packages') # <- I dont think this path matters 
sys.path.append('C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\')
import websockets
import data_manipulation_6 as backend
import backend_constants as constants

paypal_payment_token_mapping = {}
#print(f"from ws: {id(paypal_payment_token_mapping)}")

# initialize tutorial agent
backend_tutorial_agent = backend.DataAccess()
backend_tutorial_agent.process_client_request(
        {
	    backend.credentials_key: {
		backend.username_key: constants.tutorialagent_username,
		backend.password_key: constants.tutorialagent_password
	    },
	    backend.login_key: {},
	    backend.dialog_number_key: 5555
        }
    )
backend.DataAccess.tutorial_agent = backend_tutorial_agent

async def handle_socket_connection(websocket, path):
    
    access = backend.DataAccess() # this DataAccess() instance is specific to the client connection
    # print(f"DataAccess object {access}")
    # method gets called every time I (a client) reestablishes a connection .. websocket will also be the same object, as long as connection isnt interrupted
    
    # running_backend = access
    # This function handles WebSocket connections.
    async for message in websocket:
        # print(f"message \"{message}\" in websocket {id(websocket)}")
        # Receive a message from the client
        # print("Master Windu")
        try:
            json_message = json.loads(message)
            response = access.process_client_request(json_message)
            response = json.dumps(response)
            await websocket.send(response)
            # print("Response was sent.")
        except Exception as e:
            1
            # traceback.print_exc() # habe ich auskommentiert um console nicht so voll zu haben 
            # in a server attack, this might get printed often, if the message is not a json
            print("Server exception:")
            print(e)

def passFileMappingReference(file_mappings_dict):
    backend.DataAccess.host_file_mappings = file_mappings_dict
    print("Passed file-mappings reference used for page and resource indexes.")

IP_ADDRESS = "2a02:8070:6388:8860:dad:156:6f23:b661"
PORT = 480 # nicht der https 443 port, denn der der ist für das website-hosting bestimmt

# Path to your SSL certificate and private key
SSL_CERTIFICATE_PATH = 'C:\\Certbot\\live\\torcik.dynv6.net\\fullchain.pem'
SSL_PRIVATE_KEY_PATH = 'C:\\Certbot\\live\\torcik.dynv6.net\\privkey.pem'

# Create an SSL context
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ssl_context.load_cert_chain(SSL_CERTIFICATE_PATH, SSL_PRIVATE_KEY_PATH)

# set the maximal size of messages to be received
# MAX_MESSAGE_SIZE = 6 * 1024 * 1024  # 6 MB in bytes
# MAX_MESSAGE_SIZE = 12 * 1024 * 1024
MAX_MESSAGE_SIZE = 60 * 1024 * 1024

local_data_access = backend.DataAccess()

def setIPv6andPort(ipv6, port):
    global IP_ADDRESS
    global PORT
    IP_ADDRESS = ipv6
    PORT = port

def run_websocket(event_loop):
    print("Websocket.")
    backend.DataAccess.paypal_payment_token_mapping = paypal_payment_token_mapping
    #print(f"from DataAccess: {id(backend.DataAccess.paypal_payment_token_mapping)}")

    # Start the WebSocket server on the specified IPv6 host and port
    start_server = websockets.serve(
                                    handle_socket_connection,
                                    IP_ADDRESS,
                                    PORT,
                                    family = socket.AF_INET,######family = socket.AF_INET6,
                                    ssl = ssl_context,
                                    max_size = MAX_MESSAGE_SIZE
                                    )  # Listen on all IPv6 interfaces
    
    # Run the server indefinitely
    # asyncio.get_event_loop().run_until_complete(start_server)
    print("STRATING WEBSERVER")
    event_loop.run_until_complete(start_server)
    
    print("Setting server to run indefinitely.")
    # asyncio.get_event_loop().run_forever()
    event_loop.run_forever()
    
    print("Server stopped.")

