import base64
import threading
import time
import requests
import base64
import json
from urllib.parse import urlparse, parse_qs
import traceback

class RunObject:
    def __init__(self):
        self.value = None
        
    def getID(self):
        return id(self)

    def getValue(self):
        return self.value

# get these from your 'paypal live environment' (like the sandbox environment) when you login into you pp business account 
client_id = "AThF5qdEpwH9We-9ZggqrfV4Z82-rA6F54Vv4hF3uUNsBV6gvpFhg1d20DiLxCP93719YsV1lNmF6L7j"
secret_key = "EKDvFF2vBwwaSfeuQ2s1BXjYUHVD4j5PTRU6jBDGwSgvT2LCq5unjSDxwGYBN7qQuI-JF6HKb32-9To0"
current_access_token = None
paypal_payment_token_mapping = {} # nach Bedarf setzen 

def set_basic_authentication(headers_field):
    auth_string = client_id + ":" + secret_key
    encoded_bytes = base64.b64encode(auth_string.encode('utf-8'))
    auth_b64 = encoded_bytes.decode('utf-8')
    headers_field['authorization'] = f"basic {auth_b64}"

current_run_object = None
sleepTimeSeconds = 2

def get_access_token():
    acc_tok = "no token"
    try:
        url = "https://api-m.paypal.com/v1/oauth2/token"
        payload = "grant_type=client_credentials"
        headers = {
            'accept': "application/json",
            'accept-language': "en_US",
            'content-type': "application/x-www-form-urlencoded",
            'authorization': "TTTTTTTTTTTTTTTTTTTTTTT"
        }
        set_basic_authentication(headers)
        get_access_token_response = requests.request("POST", url, data=payload, headers=headers)
        sc = str(get_access_token_response.status_code)
        if (sc == '200') or (sc == '201'):
            token = json.loads(get_access_token_response.text)['access_token']
            acc_tok = token
    except:
        pass
    return acc_tok

def execute_api_requests(amt = 0.01, description = ""):
    global current_access_token
    try:
        # from the paypal developer page 
        my_run_object = current_run_object
        
        url = "https://api-m.paypal.com/v1/oauth2/token"
        payload = "grant_type=client_credentials"
        headers = {
            'accept': "application/json",
            'accept-language': "en_US",
            'content-type': "application/x-www-form-urlencoded",
            'authorization': "TTTTTTTTTTTTTTTTTTTTTTT"
        }
        set_basic_authentication(headers)
        get_access_token_response = requests.request("POST", url, data=payload, headers=headers)
        sc = str(get_access_token_response.status_code)
        if not ((sc == '200') or (sc == '201')):
            # my_run_object.value = 56
            print("Autenticazione non ha funzionato.")
            return None
        token = json.loads(get_access_token_response.text)['access_token']
        current_access_token = token
        url = "https://api-m.paypal.com/v2/checkout/orders"
        payload = """{
           \"intent\": \"CAPTURE\",
           \"purchase_units\": [
             {
               \"reference_id\": \"22222\",
               \"description\": \"%s\",
               \"amount\": {
                 \"currency_code\": \"EUR\",
                 \"value\": \"%s\"
               }
             }
           ],
           \"application_context\": {
             \"return_url\": \"https://memberpass.dynv6.net/paypalCaptureVerification\",
             \"cancel_url\": \"https://memberpass.dynv6.net/paypalCancelPayment\"
           }
         }""" #% str(amt)
        # Replace placeholders with variables
        payload = payload % (description, str(amt))
        # https://torcik.dynv6.net/acquisitions_2.html
        headers = {
         'accept': "application/json",
         'content-type': "application/json",
         'accept-language': "en_US",
         'authorization': f"Bearer {token}"
        }
        checkout_response = requests.request("POST", url, data=payload, headers=headers)
        sc = str(checkout_response.status_code)
        if not ((sc == '200') or (sc == '201')):
            print("Richiesta per checkout non ha funzionato.")
            print(checkout_response.text)
            return None
        checkout_link = json.loads(checkout_response.text)['links'][1]['href']
        # print(f"Checkout: {checkout_link}")
        my_run_object.value = checkout_link
        # return checkout_link
    except Exception as e:
        print(e)
    

def generate_api_payment(amt = 0.01, description = ""):
    global current_run_object

    current_run_object = RunObject()
    execution_thread = threading.Thread(target=execute_api_requests, kwargs={'amt':amt, 'description':description})
    execution_thread.start()

    # Start time
    start_time = time.time()
    max_wait_seconds = 7

    # Wait for thread 2 to finish or timeout after 3 seconds
    while execution_thread.is_alive():
        if time.time() - start_time > max_wait_seconds:
            if execution_thread.is_alive():
                # print("execution_thread is still running.")
                return False
            else:
                print("Wow, proprio azzecato.")
    # print("execution_thread finished before timeout.")
    isNone = 2
    if current_run_object.value == None:
        isNone = 1
    if isNone == 2:
        return current_run_object.value
    return False

def execute_capture_payment(link=""):
    my_run_object = current_run_object
    
    try:
        # from the paypal APEX api page 
        parsed_url = urlparse(link)
        query_params = parse_qs(parsed_url.query)
        token_value = query_params.get('token', [''])[0]
        #print(f"Token mapping: {str(paypal_payment_token_mapping)}")
        url = f"https://api-m.paypal.com/v2/checkout/orders/{token_value}/capture"
        headers = {
            'content-type': "application/json",
            'authorization': f"Bearer {paypal_payment_token_mapping[token_value]}"
        }
        response = requests.request("POST", url, headers=headers)
        paypal_payment_token_mapping.pop(token_value)
        sc = str(response.status_code)
        if (sc == '200') or (sc == '201'):
            content = json.loads(response.text)
            #print(f"Payment status: {content['status']}")
        else:
            print(response.text)
            # try with a new token
            print("Retry capture")
            headers = {
                'content-type': "application/json",
                'authorization': f"Bearer {get_access_token()}"
            }
            response = requests.request("POST", url, headers=headers)
            sc = response.status_code
            if (sc == '200') or (sc == '201'):
                content = json.loads(response.text)
                #print(f"Payment status: {content['status']}")
        
    except Exception as e:
        print("Mist passiert")
        traceback.print_exc()
        my_run_object.value = False

def capture_payment(link):
    global current_run_object

    current_run_object = RunObject()
    execution_thread = threading.Thread(target=execute_capture_payment, kwargs={'link':link})
    execution_thread.start()

    # generate_payment doesnt return anything
    # differently from execute_api_requests, it just starts execute_capture_payment and lets it execute concurrently and doesnt wait for it to finish. This way this method is non-blocking.
    

