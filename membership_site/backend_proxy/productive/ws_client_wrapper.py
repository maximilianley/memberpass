
import websocket
import threading
import time
import random
import asyncio

WEBSOCKET_SERVER_DOMAIN = "torcik.dynv6.net"
WEBSOCKET_SERVER_PORT = 480

class WebSocketClientWrapper:
    
    def __init__(self, loop):
        self.url = f"wss://{WEBSOCKET_SERVER_DOMAIN}:{str(WEBSOCKET_SERVER_PORT)}"
        self.loop = loop # the event_loop to perform async calls
        self.connection = None
        self.connection_running = False
        self.send_count = 0
        self.count_limit = 3
        self.send_id = random.randint(1, 10000)
        self.connection_thread = None
        self.received_message = ""
        
        self.on_receive_action = lambda : 1

        self.establish_connection()

    def establish_connection(self):
        try:
            self.connection = websocket.WebSocketApp(self.url, on_message=self.on_receive)
            self.open_connection()
        except:
            pass

    def open_connection(self):
        self.connection_thread = threading.Thread(target=self.run_connection)
        self.connection_thread.start()

    def send(self, message, keep=-1):
        if keep == -1:
            self.send_id = random.randint(1, 10000)
            keep = self.send_id
            self.send_count = 0
        if keep == self.send_id:
            self.send_count += 1
            if self.send_count <= self.count_limit:
                try:
                    if self.connection_running and self.socket_open():
                        self.connection.send(message)
                        self.send_count = 0
                    else:
                        self.close()
                        self.open_connection()
                        time.sleep(1) # sinnvoll?
                        self.send(message, keep=keep)
                except:
                    self.send(message, keep=keep) # retry send
            else:
                self.send_count = 0

    async def wrapped_await_action_call(self):
        await self.on_receive_action()

    def on_receive(self, ws, message):
        try:
            self.received_message = message
            #self.on_receive_action() # non funziona, perchÃ© funzione di on_receive_action ha bisogno di essere invocato con 'await'
            #self.loop.create_task(self.wrapped_await_action_call()) # .create_task() impiegha troppo tempo (tipo 10s!)
            asyncio.run_coroutine_threadsafe(self.wrapped_await_action_call(), self.loop)
        except Exception as e:
            print(f"Problem at on_receive:\n{e}")

    def close(self):
        try:
            self.connection.close()
            self.connection_running = False
        except:
            pass

    def is_connected(self):
        return self.is_open

    def socket_open(self):
        is_connected = False
        try:
            is_connected = self.connection.sock.connected == True
        except:
            pass
        return is_connected

    def run_connection(self):
        time.sleep(0.3) # if self.connection is set initially, waiting a little can ensure that self.connection is completely initialized (the WebSocketApp() object) 
        self.connection_running = True
        self.connection.run_forever()
        self.connection_running = False
        
