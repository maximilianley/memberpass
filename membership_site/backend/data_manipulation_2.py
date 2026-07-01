import sys
import json
import shutil
import os
import random

# keys for json data processing
number_key = "number"
json_content_key = "json_content"

# keys for user data
username_key = "username"
email_key = "email_address"
userid_key = "user_id"
password_key = "password"
passes_key = "passes"

# keys for pass data
passid_key = "pass_id"
owner_key = "owner"
ga_key = "ga" # generative authority
va_key = "va" # verificative auth.
pre_req_key = "pre_requisites"
price_key = "price"
style_key = "style"
title_key = "title"
layers_key = "layers" # holds color info for each layer
"""
red_key = "r"
green_key = "g"
blue_key = "b"
"""
img_key = "image"
img_sett_key = "img_settings"
scale_key = "scale"
transx_key = "translate_x"
transy_key = "translate_y"
codes_key = "codes" # for pending codes
src_pass_key = "source_pass"
pass_data_key = "pass_data"

# keys for request identification
credentials_key = "credentials"
registration_key = "registration" # productpass, resell your pass, sell a service, sth
acquire_key = "acquire"
search_key = "search"
view_key = "view"
create_key = "create"

# keys for request process results (response)
registration_success_key = "registration" # not necessary, just use status_key
status_key = "status"
message_key = "message"
dialog_number_key = "dialog_number" # d.n.: receive message with d.n. k, I respond with a message with d.n. k+1
no_response_key = "no response"

line_separator = ":"
user_file_name = "users.txt"
pass_file_name = "passes.txt"

user_id_limit = 10000000000 # 10 Mrd.
pass_id_limit = 100000000000

class DataAccess:

    # class vars
    # queue of threads that want to writea file
    # identify each thread by their respective self.id_value
    # access class vars with DataAccess.class_var

    user_manip_queue = []
    pass_manip_queue = []

    
    @classmethod
    def generateUserID(cls):
        return random.randint(1, user_id_limit)

    @classmethod
    def generatePassID(cls):
        return random.randint(1, pass_id_limit)

        

    def __init__(self):
        self.kk = 9
        self.id_value = id(self)
        self.session_user_data = None # only works for reading. If you wanna write, you still have to effectively write the file
        self.user_file = open(user_file_name, 'r')
        self.pass_file = open(pass_file_name, 'r')

    def queue_for_user(self):
        DataAccess.user_manip_queue.append(self.id_value)

    def queue_for_pass(self):
        DataAccess.pass_manip_queue.append(self.id_value)

    def process_client_request(self, request):
        # does something with the received message (add arg for it in function signature) and also returns a response string or sth, to be sent back to the client
        # already assumes that request is a dictionary (json.loads())
        response = {no_response_key: "no response"}
        
        if registration_key in request: # this and credentials: the check of email, userid, ... (also numero telefono?) shouldn't be done here, but in the respective method. Change this
            registration_data = request[registration_key]
            if password_key in registration_data:
                password = registration_data[password_key]
                username = None
                email = None
                if username_key in registration_data:
                    username = registration_data[username_key]
                if email_key in registration_data:
                    email = registration_data[email_key]
                response = self.register_user(password, username = username, email = email)
                
        elif credentials_key in request:
            cred = request[credentials_key]
            if password_key in cred:
                password = cred[password_key]
                username = None
                email = None
                user_id = None
                if username_key in cred:
                    username = cred[username_key]
                if email_key in cred:
                    email = cred[email_key]
                if userid_key in cred:
                    user_id = cred[userid_key]

                if self.verify_credentials(password, username = username, email = email, userid = user_id):

                    if acquire_key in request:
                        response = self.buy_pass(request[acquire_key])
                        
                    elif search_key in request:
                        response = self.search_passes(request[search_key])
                        
                    elif view_key in request:
                        response = self.view_passes()
                        
                    elif create_key in request:
                        response = self.create_pass(request[create_key])

                    else:
                        response = {status_key: True, message_key: "Credentials are valid."} # equiv. a un login

                else:
                    response = {status_key: False, message_key: "Credentials are invalid."}

        if dialog_number_key in request:
            dialog_number = None
            try:
                dialog_number = int(request[dialog_number_key])
            except Exception as e:
                # print("dialog number is probably not an integer. {e}")
                2
            if type(dialog_number) is int:
                response[dialog_number_key] = dialog_number + 1
                    
        return response

    def view_passes(self):
        # similar to search_passes, but the owner is the same
        passes_data = []
        try:
            user_passes = []
            if passes_key in self.session_user_data:
                for pass_id in self.session_user_data[passes_key]:
                    read_line = self.read_line_by_number(int(pass_id), pass_file_name)
                    pass_data = read_line[json_content_key]
                    if src_pass_key in pass_data:
                        user_passes.append(int(pass_data[src_pass_key]))
                    else:
                        user_passes.append(int(pass_data[passid_key]))

            for pass_id in user_passes:
                read_line = self.read_line_by_number(pass_id, pass_file_name)
                pass_data = read_line[json_content_key]
                
                # what to remove
                if codes_key in pass_data:
                    pass_data.pop(codes_key)

                # GA- und VA-Werte anpassen
                # im Laufe der Weiterentwicklung von MP muss dieser code ausgebaut werden
                if ga_key in pass_data:
                    pass_data[ga_key] = False

                passes_data.append(pass_data)
                    
        except Exception as e:
            print(f"Problem loading user's passes. {e}")

        return {pass_data_key: passes_data}

    def search_passes(self, search_data):
        max_amount = 50
        found_count = 0
        # return data that can be public
        passes_data = []
        try:
            search_string = ""
            search_id = ""
            if src_pass_key in search_data:
                sp = search_data[src_pass_key]
                if type(sp) == int:
                    sp = str(sp)
                search_id = sp

            if title_key in search_data:
                search_string = search_data[title_key]

            if not ((len(search_id) == 0) and (len(search_string) == 0)):

                self.pass_file.seek(0)
                for line in self.pass_file:
                    parsed_data = self.parse_line(line.strip())
                    if parsed_data:
                        pass_data = parsed_data[json_content_key]
                        if not src_pass_key in pass_data:
                            if (search_id.lower() in pass_data[passid_key].lower()) and ((title_key not in pass_data) or (search_string.lower() in content[title_key].lower())):
                                if found_count < max_amount:

                                    pass_entry = {passid_key: pass_data[passid_key]}
                                    if pre_req_key in pass_data:
                                        pass_entry[pre_req_key] = pass_data[pre_req_key].copy()
                                    if price_key in pass_data:
                                        pass_entry[price_key] = pass_data[price_key]
                                    if style_key in pass_data:
                                        pass_entry[style_key] = pass_data[style_key]
                                    if title_key in pass_data:
                                        pass_entry[title_key] = pass_data[title_key]
                                    if layers_key in pass_data:
                                        pass_entry[layers_key] = pass_data[layers_key].copy()
                                    if img_key in pass_data:
                                        pass_entry[img_key] = pass_data[img_key]
                                    if img_sett_key in pass_data:
                                        pass_entry[img_sett_key] = pass_data[img_sett_key].copy()

                                    passes_data.append(pass_entry)
                                    found_count += 1

                                else:
                                    break
                
        except Exception as e:
            print(f"Problem while listing passes that match search. {e}")
            passes_data = []

        return {pass_data_key: passes_data}

    def buy_pass(self, pass_data):
        bought = False
        message = ""

        try:
            if passid_key in pass_data:
                read_line = self.read_line_by_number(int(pass_data[passid_key]), pass_file_name)
                if read_line:
                    ud = self.session_user_data
                    owning = False
                    for pass_id in ud[passes_key]:
                        try:
                            content = self.read_line_by_number(int(pass_id), pass_file_name)[json_content_key]
                            if src_pass_key in content:
                                if content[src_pass_key] == pass_data[passid_key]:
                                    owning = True
                                    message = "You already own this pass. As of now users can't own two instances of the same pass."
                                    break
                        except Exception as e:
                            print(f"Exception during check of whether user already owns pass or not: {e}")
                            
                    if not owning:
                        # create pass, but not a source pass
                        new_id = DataAccess.generatePassID()
                        self.pass_file.seek(0)
                        for line in self.pass_file:
                            parsed_data = self.parse_line(line.strip())
                            if parsed_data:
                                pnumber = parsed_data[number_key]
                                if pnumber == new_id:
                                    new_id += random.randint(1, 1000)
                                elif pnumber > parsed_data[number_key]:
                                    break

                        pass_entry = {passid_key: str(new_id),
                              owner_key: ud[userid_key],
                              ga_key: False,
                              va_key: True,
                              src_pass_key: pass_data[passid_key]
                              }

                        if self.add_line(new_id, pass_entry, pass_file_name):
                            ud = self.session_user_data
                            self.delete_line_by_number(int(ud[userid_key]), user_file_name, hold = True) # id: int outside of the json, but string inside .. make it also an int in the future
                            ud[passes_key].append(str(new_id))
                            self.add_line(int(ud[userid_key]), ud, user_file_name)
                            bought = True
                            # message = "The pass has been acquired."
                            message = "You have acquired the pass."
                    
        except Exception as e:
            print(f"Exception while buying pass. {e}")

        return {status_key: bought, message_key: message}

    def create_pass(self, pass_data):
        created = False
        message = ""

        try:
            new_id = DataAccess.generatePassID()
            self.pass_file.seek(0)
            for line in self.pass_file:
                parsed_data = self.parse_line(line.strip())
                if parsed_data:
                    pnumber = parsed_data[number_key]
                    if pnumber == new_id:
                        new_id += random.randint(1, 1000)
                    elif pnumber > parsed_data[number_key]:
                        break

            pass_entry = {passid_key: str(new_id),
                          owner_key: self.session_user_data[userid_key],
                          ga_key: True,
                          va_key: True,
                          pre_req_key: [],
                          price_key: 0.0,
                          style_key: 1,
                          title_key: "No Title",
                          layers_key: [
                              "#000000",
                              "#000000",
                              "#000000",
                              "#000000",
                              "#000000",
                              "#000000"
                              ],
                          img_key: "",
                          img_sett_key: {
                              scale_key: 1.0,
                              transx_key: 0, # int or px ?
                              transy_key: 0
                              },
                          codes_key: []
                          }
            
            if ga_key in pass_data:
                pass_entry[ga_key] = pass_data[ga_key]
            if va_key in pass_data:
                pass_entry[va_key] = pass_data[va_key]
            if pre_req_key in pass_data:
                pass_entry[pre_req_key] = pass_data[pre_req_key].copy()
            if price_key in pass_data:
                pass_entry[price_key] = pass_data[price_key]
            if style_key in pass_data:
                pass_entry[style_key] = pass_data[style_key]
            if title_key in pass_data:
                pass_entry[title_key] = pass_data[title_key]
            if layers_key in pass_data:
                pass_entry[layers_key] = pass_data[layers_key].copy()
            if img_key in pass_data:
                pass_entry[img_key] = pass_data[img_key]
            if img_sett_key in pass_data:
                pass_entry[img_sett_key] = pass_data[img_sett_key].copy()
            if codes_key in pass_data:
                pass_entry[codes_key] = pass_data[codes_key].copy()

            if self.add_line(new_id, pass_entry, pass_file_name):
                ud = self.session_user_data
                self.delete_line_by_number(int(ud[userid_key]), user_file_name, hold = True) # id: int outside of the json, but string inside .. make it also an int in the future
                ud[passes_key].append(str(new_id))
                self.add_line(int(ud[userid_key]), ud, user_file_name)
                created = True
                message = "The pass has been created."

        except Exception as e:
            print("Error while creating pass. {e}")

        return {status_key: created, message_key: message}

    def register_user(self, password, username = None, email = None, userid = None): # passed args must be strings

        registration = False
        message = "Schweinshaxn"
        
        veri_key = None
        veri_comparison = None
        comp_desc = ""
        
        if not username == None:
            veri_key = username_key
            veri_comparison = username
            comp_desc = "username"
        elif not email == None:
            veri_key = email_key
            veri_comparison = email
            comp_desc = "e-Mail address"
        elif not userid == None:
            veri_key = userid_key
            veri_comparison = userid
            comp_desc = "user ID"

        if not veri_key == None:

            try:
                new_id = DataAccess.generateUserID()
                exists = False
                self.user_file.seek(0)
                for line in self.user_file:
                    parsed_data = self.parse_line(line.strip())
                    if parsed_data:
                        pnumber = parsed_data[number_key]
                        json_data = parsed_data[json_content_key]
                        if pnumber == new_id:
                            new_id += random.randint(1, 1000)
                        if json_data[veri_key] == veri_comparison: # in Zukunft immer prüfen ob veri_key in parsed_data, nicht unbedingt für user file, aber schon für pass file .. falls in Zukunft neue keys dazukommen oder weggenommen werden
                            message = "The "+comp_desc+" \""+veri_comparison+"\" already exists. Please take another one."
                            exists = True
                            break
                if not exists:
                    new_username = username if username else ""
                    new_email = email if email else ""
                    user_entry = {username_key: new_username, email_key: new_email, password_key: password, passes_key: [], userid_key: str(new_id)}
                    self.add_line(new_id, user_entry, user_file_name)
                    registration = True
                    message = "Registration succeeded."
                    self.session_user_data = user_entry
                    
            except Exception as e:
                print("Exception during credentials verification.")
                print(e)

        return {status_key: registration, message_key: message}

    def verify_credentials(self, password, username = None, email = None, userid = None):
        verified = False
        
        veri_key = None
        veri_comparison = None
        
        if not username == None:
            veri_key = username_key
            veri_comparison = username
        elif not email == None:
            veri_key = email_key
            veri_comparison = email
        elif not userid == None:
            veri_key = userid_key
            veri_comparison = userid

        if not veri_key == None:

            user_data = self.session_user_data
            if user_data:
                if user_data[password_key] == passsword and user_data[veri_key] == veri_comparison:
                    return True
            
            try:
                self.user_file.seek(0)
                for line in self.user_file:
                    parsed_data = self.parse_line(line.strip())
                    if parsed_data:
                        json_data = parsed_data[json_content_key]
                        if json_data[password_key] == password and json_data[veri_key] == veri_comparison:
                            verified = True
                            self.session_user_data = json_data
                            break
            except Exception as e:
                print(f"Exception during credentials verification.\n {e}")
                2

        return verified

    def parse_line(self, line):
        # Assuming the line format is "number:{json content}", and assumes that line has no newline characters
        parts = line.split(line_separator, 1)

        if len(parts) == 2:
            number_part, json_content_part = parts
            try:
                number = int(number_part)
                json_content = json.loads(json_content_part)
                return {number_key: number, json_content_key: json_content}
            except ValueError as e:
                print(f"Error parsing line: {line}. {e}")

        return None

    def read_line_by_number(self, target_number, filename):
        file = self.getFileByName(filename)
        if file:
            file.seek(0)
            for line in file:
                parsed_data = self.parse_line(line.strip())
                if parsed_data and parsed_data[number_key] == target_number:
                    return parsed_data

        return None

    def delete_line_by_number(self, target_number, filename, hold = False):
        file = self.getFileByName(filename)
        if file:
            # Create a temporary file
            temp_filename = filename + "." + str(self.id_value)
            with open(temp_filename, 'w') as temp_file:
                file.seek(0)
                for line in file:
                    parsed_data = self.parse_line(line.strip())
                    if parsed_data and parsed_data[number_key] == target_number:
                        continue  # Skip the line to be deleted
                    temp_file.write(line)

            self.customShutil(temp_filename, filename, hold)

    def add_line(self, target_number, json_content, filename, hold = False):
        file = self.getFileByName(filename)
        if file:
            # Create a temporary file
            temp_filename = filename + "." + str(self.id_value)
            with open(temp_filename, 'w') as temp_file:
                added = False
                file.seek(0)
                for line in file:
                    parsed_data = self.parse_line(line.strip())
                    if parsed_data and parsed_data[number_key] > target_number and not added:
                        # Insert the new line before the line with a greater number
                        new_line = f"{target_number}:{json.dumps(json_content)}" # or json.dumps() ?
                        temp_file.write(new_line + "\n")
                        added = True

                    temp_file.write(line)
                    
                if not added:
                    # If the target number is greater than all existing numbers, append the new line
                    new_line = f"{target_number}:{json.dumps(json_content)}"
                    temp_file.write(new_line + "\n")
                    
            self.customShutil(temp_filename, filename, hold)
            return True
        return False

    def getFileByName(self, filename):
        if filename == user_file_name:
            return self.user_file
        if filename == pass_file_name:
            return self.pass_file
        return None

    def customShutil(self, temp_filename, original_filename, hold):
        
        if original_filename == user_file_name:
            
            self.queue_for_user()
            while not DataAccess.user_manip_queue[0] == self.id_value:
                1
            shutil.move(temp_filename, original_filename)
            if not hold:
                DataAccess.user_manip_queue.pop(0)
            try:
                os.remove(temp_filename)
            except:
                pass
            self.user_file.close()
            self.user_file = open(user_file_name, 'r')
            
        elif original_filename == pass_file_name:
            
            self.queue_for_pass()
            while not DataAccess.pass_manip_queue[0] == self.id_value:
                1
            shutil.move(temp_filename, original_filename)
            if not hold:
                DataAccess.pass_manip_queue.pop(0)
            try:
                os.remove(temp_filename)
            except:
                pass
            self.pass_file.close()
            self.pass_file = open(pass_file_name, 'r')

        else:
            sgusglkjhsdg # <- I want to throw an exception here
        



# the 'hold' parameter in customShutil() (when True) means that still after this elementary operation (removal of the temporary file)
# the user/client/process still wants to remain active, that is doesnt want to allow other waiting processes to enter in the
# meantime .. until hold is finally set to false -> this effect is achieved by deliberately not calling .pop(0) on the waiting queue
# when hold = True, meaning that process is still active and the other proc.s still have to wait.
# This is a way to ensure that crucial operations consisting of more than one elementary op., and which could theoretically get screwed up 
# if some other proc. dazwischenfummelt (even if THAT should happen, the probility of damage is small anyway (but yeah, THEORETICALLY still there)),
# that now even theoretically damage can't happen.

# for all processes: when you read and pseudo-write (tmpfile_with_process_id) it's all ok, but when you do an effective write, you wait your turn.

# https://www.youtube.com/watch?v=pkIS-bQGDQE
# Beyond the Flow of Time | Full Chrono Trigger Album [2021]
# https://www.youtube.com/watch?v=oHC_8SWX_kE   -   loony tunes back in action: aahaha haha
# https://www.youtube.com/watch?v=O9MvdMqKvpU   -   Pocahontas

# Erfahrung im Arbeitsmarkt, den Arbeitsmarkt kennenlernen

# https://github.com/Ankit404butfound/PyWhatKit/blob/master/pywhatkit/mail.py   -   pywhatkit send email

# batchata guitar plugin (FL Studio .. LMMS ?)
