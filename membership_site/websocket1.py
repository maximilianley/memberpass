import asyncio
import sys
import socket
sys.path.append('/home/chino/.local/lib/python3.10/site-packages')
import websockets

# magari vorrai anche avere un ID di ogni client, per poter identificare ogni connessione websocket

async def echo(websocket, path):
    # This function handles WebSocket connections.
    async for message in websocket:
        # Receive a message from the client
        print(f"Received message: {message}; from client object id {str(id(websocket))}")

        # Echo the received message back to the client
        await websocket.send(f"Server received: {message}")

IP_ADDRESS = "2a02:8070:6388:8860:efe8:726c:5549:dc4d"
PORT = 480

# Start the WebSocket server on the specified IPv6 host and port
start_server = websockets.serve(echo,
                                IP_ADDRESS,
                                PORT,
                                family=socket.AF_INET6)  # Listen on all IPv6 interfaces
print("Websocket.")
# Run the server indefinitely
asyncio.get_event_loop().run_until_complete(start_server)
print("HHKKJJ")
asyncio.get_event_loop().run_forever()
print("SSSSCCDD")

