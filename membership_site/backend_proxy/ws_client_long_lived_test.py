import threading
import websocket

def create_websocket_client(client_id):
    print(f"Starting client {client_id}")
    client = websocket.WebSocketApp("wss://memberpass.dynv6.net:480")
    client.run_forever()

def execute_test():
    # mach mehr um mehr parallele Clients zu testen 
    client_thread1 = threading.Thread(target=create_websocket_client, args=("1"))
    client_thread2 = threading.Thread(target=create_websocket_client, args=("2"))
    client_thread3 = threading.Thread(target=create_websocket_client, args=("3"))

    client_thread1.start()
    client_thread2.start()
    client_thread3.start()
    
