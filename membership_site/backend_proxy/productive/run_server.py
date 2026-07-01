import asyncio

import sys
PATH_TO_SITEHOST = "/home/projects/p1/backend/"
PATH_TO_WEBSOCKET = "/home/projects/p1/backend/"
sys.path.append(PATH_TO_SITEHOST)
sys.path.append(PATH_TO_WEBSOCKET)

import proxy_sitehost as hosting
#import websocket_for_sites_2 as sites_ws

import threading
import time

IPv6_PREFIX = "2a02:8070:6388:8860"
IPv6_POSTFIX = "f1b2:7f8e:bf95:8946"
IPv6_ADDRESS_SITEHOST = IPv6_PREFIX + ":" + IPv6_POSTFIX
IPv6_ADDRESS_WEBSOCKET = IPv6_ADDRESS_SITEHOST
PORT_SITEHOST = 443
PORT_WEBSOCKET = 480 # all these fields are from an old file, but here they are not used and can be removed 
if PORT_WEBSOCKET == PORT_SITEHOST:
    print("One process/service per port, not multiple services!!")
    PORT_WEBSOCKET += 1


class UnnecessaryThreadWrapper(threading.Thread):
    def __init__(self, runnerMethod):
        threading.Thread.__init__(self)
        self.runnerMethod = runnerMethod
        self.daemon = True
        self.start()

    def run(self):
        self.runnerMethod()

def startSiteHosting():
    print("Starting proxy site host.")
    #hosting.setIPaddressAndPort(IPv6_ADDRESS_SITEHOST, PORT_SITEHOST)
    hosting.run_hosting()

def startWebSocket():
    # Create and set up an event loop
    import proxy_webserver as sites_ws # must import here, because the event_loop belongs to this thread (ich koentnte es auch eleganter mchen, aber egal)
    print("imported proxy_webserver")
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop) # necessario perche websocket_for_sites usa procedure 'async' 

    print("Starting proxy web-socket.")
    #hosting.running_websocket = sites_ws
    #sites_ws.setIPv6andPort(IPv6_ADDRESS_WEBSOCKET, PORT_WEBSOCKET)
    sites_ws.run_websocket(loop) # this call blocks. After this is called, in the current scope, nothing else gets executed 
    
def run_idle_thread():
    while True:
        print("idling around.")
        time.sleep(10)

#UnnecessaryThreadWrapper(startSiteHosting)
#UnnecessaryThreadWrapper(startWebSocket)
thread_site_hosting = threading.Thread(target = startSiteHosting)
thread_webserver = threading.Thread(target = startWebSocket)
thread_site_hosting.start()
thread_webserver.start()
#UnnecessaryThreadWrapper(run_idle_thread)
# each thread has its own event loop 
