import socket
import threading
import json
import keyboard
import sys

sys.path.append('C:\\Users\\dietm\\Documents\\Python_projects\\server_crdts')

DATA_FILE = "data.json"
PASS_DATA_FILE = "sdfygaf.json"
NEWLINE = "NEWLINE"


# for very big files, the save and load methods may be 

def load_data():
    """Load the data from the data file."""
    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return {"balances": {}, "credentials": {}}

def load_pass_data():
    try:
        with open(PASS_DATA_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}

def save_data(data):
    """Save the data to the data file."""
    with open(DATA_FILE, "w") as file:
        json.dump(data, file)

def save_pass_data(data):
    """Save the data to the data file."""
    with open(Pass_DATA_FILE, "w") as file:
        json.dump(data, file)
        

def authenticate_client(username, password):
    """Authenticate a client based on the provided credentials."""
    data = load_data()
    credentials = data["credentials"]
    return username in credentials and credentials[username] == password

def handle_transaction(client_data, client_socket):
    """Handle a transaction request."""
    sender = client_data["sender"]
    receiver = client_data["receiver"]
    conversion_success = True
    amount = client_data["amount"]

    data = load_data()
    balances = data["balances"]

    if sender in balances and receiver in balances and balances[sender] >= amount:
        balances[sender] -= amount
        balances[receiver] += amount
        save_data(data)

        response = {"status": "success", "message": "Transaction successful"}
    else:
        if not (receiver in balances):
            response_message = "Transaction failed"+NEWLINE+"The specified receiver ID does not exist."+NEWLINE+"Make sure to specifiy the correct receiver ID."
            response = {"status": "failure", "message": response_message}
        elif balances[sender] < amount:
            response_message = "Transaction failed"+NEWLINE+"You're balance is not enough for the transfer."+NEWLINE+"Please choose a smaller amount."
            response = {"status": "failure", "message": response_message}

    client_socket.sendall((json.dumps(response) + '\n').encode())

def handle_balance_request(client_data, client_socket):
    """Handle a balance request."""
    username = client_data["username"]

    data = load_data()
    balances = data["balances"]

    if username in balances:
        balance = balances[username]
        response = {"status": "success", "balance": balance}
    else:
        response = {"status": "failure", "message": "Client not found"}

    client_socket.sendall((json.dumps(response) + '\n').encode())

def handle_registration_request(client_data, client_socket):
    """Handle a registration request."""
    username = client_data["username"]
    password = client_data["password"]

    data = load_data()
    credentials = data["credentials"]
    balances = data["balances"]

    if username in credentials:
        response = {"status": "failure", "message": "Username already exists"}
    else:
        credentials[username] = password
        balances[username] = 5000.0
        save_data(data)
        response = {"status": "success", "message": "Registration successful"}

    print("Sending data from handle_registration")
    client_socket.sendall((json.dumps(response) + '\n').encode())
    print("Data has been senttttttt")

def handle_change_password_request(client_data, client_socket):
    """ Handle a change password request."""
    username = client_data["username"]
    password = client_data["password"]
    new_password = client_data["new_password"]

    data = load_data()
    credentials = data["credentials"]

    response_message = ""
    request_successful = True
    if credentials[username] == password:
        credentials[username] = new_password # support 2 password saving, for old and new password
        save_data(data)
        response_message = "The new password has been changed."
    else:
        request_successful = False
        response_message = "Didn't work"+NEWLINE+"Something went wrong"

    response = {}
    if request_successful:
        response = {"status": "success", "message": response_message}
    else:
        response = {"status": "failure", "message": response_message}
    client_socket.sendall((json.dumps(response) + '\n').encode())

def process_client_data(client_socket):
    """Process client data."""
    client_socket.settimeout(120)

    while True:
        try:
            data = client_socket.recv(1024).decode()
            print("NIGGAA")
            print(data)
            if not data:
                print("Empty string. Client probably closed connection.")
                break
            try:
                client_data = json.loads(data)
                print(client_data)

                if "username" in client_data and "password" in client_data:
                    username = client_data["username"]
                    password = client_data["password"]

                    authenticated = authenticate_client(username, password)
                    print("User authenticated: "+str(authenticated))

                    if authenticated:
                        if "sender" in client_data and "receiver" in client_data and "amount" in client_data:
                            handle_transaction(client_data, client_socket)
                        elif "balance_request" in client_data:
                            handle_balance_request(client_data, client_socket)
                        elif "change_password_request" in client_data and "new_password" in client_data:
                            handle_change_password_request(client_data, client_socket)
                    elif "registration_request" in client_data:
                        handle_registration_request(client_data, client_socket)
                    else:
                        response = {"status": "failure", "message": "Authentication failed"}
                        client_socket.sendall(json.dumps(response).encode())
            except:
                print("Something went wrong during the processing of the client's data. Received data is not in JSON format.")
        except:
            print("Timeout occurred. No new messages received.") # è veramente un timeout?
            break

    print("Closing Client.")
    client_socket.close()



# https://www.youtube.com/watch?v=pkIS-bQGDQE
# Beyond the Flow of Time | Full Chrono Trigger Album [2021]
# https://www.youtube.com/watch?v=oHC_8SWX_kE   -   loony tunes back in action: aahaha haha
# https://www.youtube.com/watch?v=O9MvdMqKvpU   -   Pocahontas

# Erfahrung im Arbeitsmarkt, den Arbeitsmarkt kennenlernen

# https://github.com/Ankit404butfound/PyWhatKit/blob/master/pywhatkit/mail.py   -   pywhatkit send email
