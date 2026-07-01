import asyncio
import sys
import ssl
import socket
import json
import traceback
sys.path.append('/home/projects/p1/backend/')
import websockets
import ws_client_wrapper as wrapper

# client mapping?
# listen for on_close 

async def handle_socket_connection(websocket, path):
    
    #client = wrapper.WebSocketClientWrapper()
    # Lego StarWars, Chrono Trigger

    current_event_loop = asyncio.get_running_loop() # o .get_event_loop()?
    client = wrapper.WebSocketClientWrapper(current_event_loop)

    #async def awaitWrapCall():
    #    await websocket.send(client.received_message)
    #    print("Sent data back to client.")

    #def on_receive_function():
    #    print("Received and forwarding response:\n" + str(client.received_message))
    #    #current_event_loop.run_until_complete(websocket.send(client.received_message))
    #    current_event_loop.run_until_complete(awaitWrapCall())
        
    async def on_receive_function():
        await websocket.send(client.received_message)

    client.on_receive_action = on_receive_function
    async for message in websocket:
        #print(f"message \"{message}\" in websocket {id(websocket)}")
        print("Incomming and send.")
        client.send(message)
        '''
        try:
            json_message = json.loads(message)
            response = access.process_client_request(json_message)
            response = json.dumps(response)
            await websocket.send(response)
        except Exception as e:
            1
            # traceback.print_exc() # habe ich auskommentiert um console nicht so voll zu haben 
            # in a server attack, this might get printed often, if the message is not a json
            print("Server exception:")
            print(e)
        '''

#def passFileMappingReference(file_mappings_dict):
#    backend.DataAccess.host_file_mappings = file_mappings_dict
#    print("Passed file-mappings reference used for page and resource indexes.")

IP_ADDRESS = "212.132.115.94" # localhost
PORT = 480 # nicht der https 443 port, denn der der ist fÃ¼r das website-hosting bestimmt

# Path to your SSL certificate and private key
SSL_CERTIFICATE_PATH = '/home/projects/p1/ssl_certificate/fullchain.pem'
SSL_PRIVATE_KEY_PATH = '/home/projects/p1/ssl_certificate/privkey.pem'

# Create an SSL context
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ssl_context.load_cert_chain(SSL_CERTIFICATE_PATH, SSL_PRIVATE_KEY_PATH)

# set the maximal size of messages to be received
# MAX_MESSAGE_SIZE = 6 * 1024 * 1024  # 6 MB in bytes
# MAX_MESSAGE_SIZE = 12 * 1024 * 1024
MAX_MESSAGE_SIZE = 60 * 1024 * 1024 # should be the same or a little higher as the actual server 

#local_data_access = backend.DataAccess()

def setIPv6andPort(ipv6, port):
    global IP_ADDRESS
    global PORT
    IP_ADDRESS = ipv6
    PORT = port

def run_websocket(event_loop):
    print("Proxy Websocket.")

    # Start the WebSocket server on the specified IPv6 host and port
    start_server = websockets.serve(
                                    handle_socket_connection,
                                    IP_ADDRESS,
                                    PORT,
                                    family = socket.AF_INET, # IPv4 Adresse
                                    ssl = ssl_context,
                                    max_size = MAX_MESSAGE_SIZE
                                    )  # Listen on all IPv6 interfaces
    
    # Run the server indefinitely
    # asyncio.get_event_loop().run_until_complete(start_server)
    print(f"STRATING PROXY WEBSERVER on ip {IP_ADDRESS} and port {PORT}.")
    event_loop.run_until_complete(start_server)
    
    print("Setting proxy server to run indefinitely.")
    # asyncio.get_event_loop().run_forever()
    event_loop.run_forever()
    
    print("Proxy Server stopped.")

