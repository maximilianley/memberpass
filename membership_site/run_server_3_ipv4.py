import asyncio

import sys
PATH_TO_SITEHOST = "C:\\Users\\maxim\\Documents\\idee\\membership_site\\"
PATH_TO_WEBSOCKET = "C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\"
sys.path.append(PATH_TO_SITEHOST)
sys.path.append(PATH_TO_WEBSOCKET)

import site_host_12_ipv4 as hosting
#import websocket_for_sites_2 as sites_ws

import threading
import time

#IPv6_PREFIX = "2a02:8070:6388:8860" # "2001:9e8:afd4:c000"
#IPv6_POSTFIX = "f1ca:3044:94b8:d190"
#IPv6_ADDRESS_SITEHOST = IPv6_PREFIX + ":" + IPv6_POSTFIX

IPv6_ADDRESS_SITEHOST = "10.211.154.183" # "192.168.178.119"
IPv6_ADDRESS_WEBSOCKET = IPv6_ADDRESS_SITEHOST
PORT_SITEHOST = 443
PORT_WEBSOCKET = 480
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
    print("Starting site host.")
    hosting.setIPaddressAndPort(IPv6_ADDRESS_SITEHOST, PORT_SITEHOST)
    hosting.run_hosting()

def startWebSocket():
    # Create and set up an event loop
    import websocket_for_sites_4_ipv4 as sites_ws # must import here, because the event_loop belongs to this thread (ich koentnte es auch eleganter mchen, aber egal) 
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop) # necessario perche websocket_for_sites usa procedure 'async' 

    print("Starting web-socket.")
    hosting.running_websocket = sites_ws
    hosting.setPaypalFields()
    sites_ws.setIPv6andPort(IPv6_ADDRESS_WEBSOCKET, PORT_WEBSOCKET)
    sites_ws.passFileMappingReference(hosting.file_mappings)
    sites_ws.run_websocket(loop) # this call blocks. Fter this is called, in the current scope, nothing else gets executed 
    
    '''
    def my_coroutine():
        #sites_ws.passFileMappingReference(hosting.file_mappings)
        sites_ws.run_websocket()
    asyncio.run(my_coroutine())
    loop.run_until_complete(my_coroutine())
    my_coroutine()
    '''

UnnecessaryThreadWrapper(startSiteHosting)
UnnecessaryThreadWrapper(startWebSocket)
# each thread has its own event loop 
