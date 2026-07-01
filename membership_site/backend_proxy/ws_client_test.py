import asyncio
import websockets
import json

current_websocket = None

async def send_message():
    global current_websocket
    IPv6_PREFIX = "2a02:8070:6388:8860:"
    IPv6_POSTFIX = "52f:e3f4:b12:4ec4"
    WS_PORT = 480
    # uri = f"wss://[{IPv6_PREFIX}{IPv6_POSTFIX}]:{str(WS_PORT)}"
    uri = f"wss://memberpass.dynv6.net:{str(WS_PORT)}"
    
    websocket = await websockets.connect(uri, ssl=True)
    current_websocket = websocket
    
    # Send a JSON message to the server
    message = {
        "action": "some_action",
        "data": {
            "key": "value"
        }
    }
    await websocket.send(json.dumps(message))
        
    # Receive a response from the server
    response = await websocket.recv()
    print("Received:", response)

async def main():
    await send_message()

async def sendAgain():
    global current_websocket
    if current_websocket:
        await current_websocket.send("TTTTTTTTTTTTTT 8888888888888")
    else:
        print("The websocket connection is closed or non-existent. Please establish one")

def send_another_message():
    asyncio.run(sendAgain())

def send_initial():
    asyncio.run(main())
