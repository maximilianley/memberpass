import sys
import json
import shutil
import os
import random
import traceback
import qr_image_generator as qr_generator
import base64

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
code_key = "code" # for one single code
qr_code_key = "qrcode" # an image
src_pass_key = "source_pass" # every single pass, src or not, has its own id. But source_pass is the id the user searches for       # taylr swft 4 grammys
pass_data_key = "pass_data"

# keys for request identification
credentials_key = "credentials"
registration_key = "registration" # productpass, resell your pass, sell a service, sth
acquire_key = "acquire"
search_key = "search"
search_multiple_key = "search_multiple"
view_key = "view"
request_verification_key = "request_verification"
verify_key = "verify"
create_key = "create"

# keys for request process results (response)
registration_success_key = "registration" # not necessary, just use status_key
status_key = "status"
message_key = "message"
dialog_number_key = "dialog_number" # d.n.: receive message with d.n. k, I respond with a message with d.n. k+1
no_response_key = "no response"

line_separator = ":"
user_file_name = "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\backend\\users.txt"
pass_file_name = "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\backend\\passes.txt"
pass_images_path = "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\backend\\pass_images\\"
qr_code_images_path = "C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\backend\\qrcodes\\qr_code_images_2\\"

user_id_limit = 10000000000 # 10 Mrd.
pass_id_limit = 100000000000

class DataAccess:

    # class vars
    # queue of threads that want to writea file
    # identify each thread by their respective self.id_value
    # access class vars with DataAccess.class_var

    user_manip_queue = []
    pass_manip_queue = []
    host_file_mappings = {}

    
    @classmethod
    def generateUserID(cls):
        return random.randint(1, user_id_limit)

    @classmethod
    def generatePassID(cls):
        return random.randint(1, pass_id_limit)

    @classmethod
    def contentToString(cls, content):
        if type(content) is not str:
            return str(content)
        else:
            return content

    @classmethod
    def contentToInt(cls, content):
        if type(content) is not int:
            return int(content)
        else:
            return content

        

    def __init__(self):
        self.kk = 9
        self.id_value = id(self)
        self.session_user_data = None # only works for reading. If you wanna write, you still have to effectively write the file
        self.user_file = open(user_file_name, 'r')
        self.pass_file = open(pass_file_name, 'r')

    def queue_for_user(self):
        if self.id_value not in DataAccess.user_manip_queue:
            DataAccess.user_manip_queue.append(self.id_value)

    def queue_for_pass(self):
        if self.id_value not in DataAccess.pass_manip_queue:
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

                    elif search_multiple_key in request:
                        response = self.search_multiple_passes(request[search_multiple_key])
                        
                    elif view_key in request:
                        response = self.view_passes(request[view_key])
                        
                    elif create_key in request:
                        response = self.create_pass(request[create_key])

                    elif request_verification_key in request:
                        response = self.generate_verification(request[request_verification_key])

                    elif verify_key in request:
                        #if code_key in request[verify_key]:
                        #    response = self.verify(request[verify_key][code_key])
                        response = self.verify(request[verify_key])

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

    def view_passes(self, view_data):
        max_amount = 50
        found_count = 0
        # similar to search_passes, but the owner is the same
        # difference: no amount limit implemented; empty string returns all passes instead of none;
        passes_data = []
        try:
            search_string = ""
            search_id = ""
            if passid_key in view_data:
                search_id = DataAccess.contentToString(view_data[passid_key])

            if title_key in view_data:
                search_string = view_data[title_key]
            # the user should also be able to search for the instance id in this case (acquired pass), not only source id (created pass)
            user_passes = []
            instance_passes = [] # I mean the id of the pass
            if passes_key in self.session_user_data:
                for pass_id in self.session_user_data[passes_key]:
                    contains_id = search_id.lower() in pass_id.lower()
                    read_line = self.read_line_by_number(int(pass_id), pass_file_name)
                    pass_data = read_line[json_content_key]
                    source_id = pass_id
                    if src_pass_key in pass_data:
                        source_id = pass_data[src_pass_key]
                        if not contains_id:
                            contains_id = search_id.lower() in source_id.lower()
                        #user_passes.append(int(pass_data[src_pass_key]))
                    #else:
                    #    user_passes.append(int(pass_data[passid_key])) # pass_data[passid_key] == pass_id
                    if contains_id:
                        user_passes.append(source_id)
                        instance_passes.append(pass_id)

            for i in range(len(user_passes)):
                source_id = user_passes[i]
                instance_id = instance_passes[i]
                read_line = self.read_line_by_number(int(source_id), pass_file_name)
                pass_data = read_line[json_content_key]
                
                # what to remove
                #if codes_key in pass_data:
                #    pass_data.pop(codes_key)

                # GA- und VA-Werte anpassen
                # im Laufe der Weiterentwicklung von MP muss dieser code ausgebaut werden
                #if ga_key in pass_data:
                #    pass_data[ga_key] = False

                #passes_data.append(pass_data)

                # do it like in search_passes
                if search_string.lower() in pass_data[title_key].lower():
                    pass_entry = {passid_key: instance_id}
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
                    
        except Exception as e:
            print(f"Problem loading user's passes. {e}")
            traceback.print_exc()

        return {pass_data_key: passes_data}

    def search_multiple_passes(self, search_data):
        if (src_pass_key in search_data) and (title_key in search_data):
            pass_id_data = search_data[src_pass_key]
            title_data = search_data[title_key]
            if (type(pass_id_data) is list) and (type(title_data) is list):
                if len(pass_id_data) == len(title_data):
                    all_pass_data = []
                    for i in range(len(pass_id_data)):
                        pass_data = self.search_passes(
                            {
                                src_pass_key: pass_id_data[i],
                                title_key: title_data[i]
                            }
                        )
                        all_pass_data = all_pass_data + pass_data[pass_data_key]
                    return {pass_data_key: all_pass_data}
        return {pass_data_key: []}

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
                search_string = search_data[title_key] # also give search_string a max length, zB 20 Zeichen 

            if not ((len(search_id) == 0) and (len(search_string) == 0)):

                self.pass_file.seek(0)
                for line in self.pass_file:
                    parsed_data = self.parse_line(line.strip())
                    if parsed_data:
                        pass_data = parsed_data[json_content_key]
                        if not src_pass_key in pass_data:
                            if (search_id.lower() in pass_data[passid_key].lower()) and ((title_key not in pass_data) or (search_string.lower() in pass_data[title_key].lower())):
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
                                        pass_entry[img_key] = "/" + pass_data[img_key] # must be a source 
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
                    pass_acquire_data = read_line[json_content_key]
                    #print("pass_acquire_data: \n" + str(pass_acquire_data))
                    if src_pass_key in pass_acquire_data:
                        pass_data[passid_key] = pass_acquire_data[src_pass_key]
                        pass_acquire_data = self.read_line_by_number(int(pass_data[passid_key]), pass_file_name)
                        # makes sure you're acquiring a source pass, not an instance pass
                    ud = self.session_user_data
                    user_sources = []
                    owning = False
                    for pass_id in ud[passes_key]:
                        try:
                            content = self.read_line_by_number(int(pass_id), pass_file_name)[json_content_key]
                            if src_pass_key in content:
                                if content[src_pass_key] == pass_data[passid_key]:
                                    owning = True
                                    message = "You already own this pass. As of now users can't own two instances of the same pass."
                                    #break
                                user_sources.append(content[src_pass_key])
                            else:
                                if pass_id == pass_data[passid_key]:
                                    owning = True
                                    message = "You created this pass. Therefor you already own it."
                                    #break
                                user_sources.append(pass_id)
                        except Exception as e:
                            print(f"Exception during check of whether user already owns pass or not: {e}")

                    if pre_req_key not in pass_acquire_data:
                        raise Exception("The pass to be acquired doesnt have a field for pre-requisites. This shouldn't be.")
                    fulfills_prerequisites = True
                    pre_requisites = pass_acquire_data[pre_req_key]
                    for pr in pre_requisites:
                        if pr not in user_sources:
                            fulfills_prerequisites = False
                            message = "You don't fulfill all pre-requisites. You need to own the pre-requisite passes first."
                            break # dont break if you wanna list all missing passes and show the list to the user
                            
                    if (not owning) and fulfills_prerequisites:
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
                try:
                    image_data = pass_data[img_key]
                    image_format = "png"
                    string_new_id = str(new_id)
                    image_location = pass_images_path + string_new_id + "." + image_format
                    with open(image_location, "wb") as image_file:
                        image_data_bytes = base64.b64decode(image_data)
                        image_file.write(image_data_bytes)
                    image_file_name = f"{string_new_id}.{image_format}"
                    pass_entry[img_key] = image_file_name
                    DataAccess.host_file_mappings["/" + image_file_name] = pass_images_path + image_file_name
                except Exception as e:
                    print(f"Error during saving of image {e}.") # Beschäftigung
                    pass_entry[img_key] = "no_foto." + image_format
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
            print(f"Error while creating pass. {e}")

        return {status_key: created, message_key: message}

    def generate_verification(self, pass_data):

        # jetziger Stand: 1. ein Passmitglied kann den source-Pass mit Verifikationscodes zuspammen 

        code_generated = False
        message = "";

        if passid_key in pass_data:
            try:
                pass_id = pass_data[passid_key]
                pass_id = DataAccess.contentToString(pass_id)
                # get the user id
                ud = self.session_user_data
                
                # has the user even acquired the pass?
                acquired = False
                source_id = ""
                source_found = False
                instance_id_name = "NO_PASS_ID"
                if pass_id in ud[passes_key]:
                    instance_id_name = pass_id
                    # for redundancy you can also check if pass is owned by user, but at this point this should already be given 
                    acquired = True
                    pdata = self.read_line_by_number(int(pass_id), pass_file_name)[json_content_key]
                    if src_pass_key in pdata:
                        source_id = pdata[src_pass_key]
                    else:
                        source_id = pass_id # this means the ga wants to get verified .. which is ok, why not
                    source_found = True
                else:
                    # source passes dont have src_pass_key, while normal user passes do as a reference to the originator pass
                    for instance_pass_id in ud[passes_key]:
                        pdata = self.read_line_by_number(int(instance_pass_id), pass_file_name)[json_content_key]
                        if src_pass_key in pdata: # means this is an instance pass, not a source/originator pass
                            if pdata[src_pass_key] == pass_id and pdata[owner_id] == ud[userid_key]:
                                instance_id_name = instance_pass_id
                                acquired = True
                                source_id = pass_id
                                source_found = True
                                break
                        # no else, because then it means it is a source pass, and that means the user sohuld own it, as they are ga
                        if acquired:
                            break
                        
                # if so, generate code
                if acquired:
                    if source_found:
                        # generate code
                        number_digits = 6
                        code = ""
                        for i in range(number_digits):
                            code += str(random.randint(0, 9))

                        qr_base64_data = "Picanha mal passada." # pao de queijo
                        if qr_generator.generate_image(instance_id_name, code):
                            qr_base64_data = qr_generator.getImageDataBase64(instance_id_name)
                            
                        code_generated = True

                        image_format = "png"
                        image_file_name = "no_foto" + "." + image_format
                        try:
                            image_file_name = instance_id_name + "_qr" + "." + image_format
                            image_location = qr_code_images_path + image_file_name
                            with open(image_location, "wb") as image_file:
                                image_data_bytes = base64.b64decode(qr_base64_data)
                                image_file.write(image_data_bytes)
                        except Exception as e:
                            print(f"Error during saving of qr-image {e}.") # Beschäftigung
                            image_file_name = "no_foto" + "." + image_format

                        image_file_key = f"/{image_file_name}"
                        if image_file_key not in DataAccess.host_file_mappings:
                            DataAccess.host_file_mappings[image_file_key] = f"{qr_code_images_path}{image_file_name}"

                        # delete current instance_id_name entry, if it exists .. code taken from verify() function .. inefficient, many passes.txt accesses: copy and temp and paste. can be optimized 
                        instance_identifier = "no_identifier"
                        full_source_data = self.read_line_by_number(int(source_id), pass_file_name)[json_content_key]
                        codes_list = full_source_data[codes_key]
                        list_position = -2
                        is_contained = False
                        for i in range(len(codes_list)):
                            list_position = i
                            list_entry = codes_list[i]
                            instance_identifier = list(list_entry.keys())[0]
                            if instance_identifier == instance_id_name:
                                # delete entry here
                                full_source_data[codes_key].pop(i)
                                self.delete_line_by_number(int(source_id), pass_file_name, hold = True)
                                self.add_line(int(source_id), full_source_data, pass_file_name)
                                # no need to delete the image, as it and the reference to it will still exist 
                                break
                    
                        # save code in owner's pass (src pass)
                        # {instance_id_name: {code_key: code}}
                        self.addToListAttribute(source_id, [codes_key], {instance_id_name: {code_key: code, qr_code_key: image_file_name}}, pass_file_name)
                        # you should also add a process that over time deletes the verification qr codes over time 
                        # send verif. code(s) as response
                        return {status_key: code_generated, codes_key: {code_key: code, qr_code_key: image_file_name}}
                    else:
                        raise Exception("No source pass for the provided pass id has been found. This should not happen.")
                else:
                    message = "You don't own this pass."
            except Exception as e:
                traceback.print_exc()
                print(f"Error while generating verification code. {e}")
        else:
            message = "Pass ID not provided."
            
        return {status_key: code_generated, message_key: message}

    def verify(self, verification_data):
        verified = False
        message = ""

        # can you optimize this method by changing the order of the checks?
        # there is still one mistake with this method: if the user is not ga, but provides the source_id, the method erroniously assumes that the user doesnt own the pass. But for now I'll just assume that instance-pass owners provide the instance-pass id and not the source-pass id
        # jetziger Stand: 1. jedes Mitgkied kann ein Mitglied verifizieren, 2. nach einer erfolgreichen Verifikation durch den GA wird der Code gelöscht

        try:
            if passid_key in verification_data:
                # verification_code is just a string
                if code_key in verification_data:
                    ud = self.session_user_data
                    owns_pass_id_1 = False
                    owns_pass_id_2 = False
                    is_source_owner = False
                    
                    pass_id = verification_data[passid_key]
                    owns_pass_id_1 = pass_id in ud[passes_key]
                    is_source_owner = owns_pass_id_1
                    line_entry = self.read_line_by_number(int(pass_id), pass_file_name)
                    if line_entry:
                        pdata = line_entry[json_content_key]
                        if codes_key not in pdata:
                            # verdaulich sein
                            pass_id = pdata[src_pass_key]
                            owns_pass_id_2 = pass_id in ud[passes_key]
                            is_source_owner = owns_pass_id_2
                            pdata = self.read_line_by_number(int(pass_id), pass_file_name)[json_content_key]
                        codes_list = pdata[codes_key]
                        
                        code = verification_data[code_key]

                        if owns_pass_id_1 or owns_pass_id_2:
                            # user either owns an instance- or a source-pass
                            instance_identifier = "no_identifier"
                            list_position = -2
                            is_contained = False
                            for i in range(len(codes_list)):
                                list_position = i
                                list_entry = codes_list[i]
                                instance_identifier = list(list_entry.keys())[0]
                                if list_entry[instance_identifier][code_key] == code:
                                    is_contained = True
                                    break
                                
                            if is_contained:
                                if is_source_owner:
                                    
                                    # self.removeFromListAttribute(int(pass_id), [codes_key], code, pass_file_name)
                                    pdata = self.read_line_by_number(int(pass_id), pass_file_name)[json_content_key]
                                    pdata[codes_key].pop(list_position) # remove this instance code  
                                    self.delete_line_by_number(int(pass_id), pass_file_name, hold = True)
                                    self.add_line(int(pass_id), pdata, pass_file_name)

                                    qr_image_location = qr_code_images_path + instance_identifier + "." + "png" 
                                    if os.path.exists(qr_image_location):
                                        os.remove(qr_image_location)

                                verified = True
                                message = "Pass verified."
                            else:
                                message = "No member of this pass holds this verification code."
                        else:
                            message = "Only members of the same pass can verify eachother. But you don't own this pass."
                    else:
                        message = "There doesn't seem to exist a pass under this id."
                else:
                    message = "The code for verification is not provided."
            else:
                message = "The verifier pass id is not provided."
        except Exception as e:
            traceback.print_exc()
            print(f"Error while verifying code. {e}")
            
        return {status_key: verified, message_key: message}

    def ga_verify(self, verification_code):
        # this method allows only the ga to verify the code
        return None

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
                if user_data[password_key] == password and user_data[veri_key] == veri_comparison:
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
        # there is no redundancy check to check whethter this target_number already exists. of course it's my resp. to make sure of that, but shouldn't I have a safety check nonetheless?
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

    def editAttribute(self, target_number, index_path, attribute_value, filename, remove = False, isList = False, hold = False):
        
        if type(index_path) is not list:
            raise Exception("The index_path parameter must be a list.")
        if len(index_path) < 1:
            raise Exception("An attribute-key for the attribute value is not provided.")
        target_id = DataAccess.contentToInt(target_number)
        data = self.read_line_by_number(target_id, filename)[json_content_key]
        if data:
            try:
                field = data
                for i in range(len(index_path)-1):
                    field = field[i]
                if isList:
                    if remove:
                        field[index_path[-1]].remove(attribute_value)
                    else:
                        field[index_path[-1]].append(attribute_value)
                else:
                    if remove:
                        field.pop(index_path[-1])
                    else:
                        field[index_path[-1]] = attribute_value
            except Exception as e:
                path_chain = DataAccess.contentToString(target_number) + " : "
                for i in index_path:
                    path_chain += i + " -> "
                path_chain = "\"" + path_chain + "\""
                raise Exception("An error occured during access, assignment or removal of the attribute. Access chain:\n" + path_chain + f"\nwith the following exception:\n{e}")

            try:
                self.delete_line_by_number(target_id, filename, hold = True)
                self.add_line(target_id, data, filename, hold = hold)
            except Exception as e:
                if hold:
                    self.release_process_lock()
                raise Exception(f"Error occurred during line delete or line add. The Exception:\n{e}")

            return True
                
        else:
            raise Exception(f"There is no data at the specified id {target_id}.")
        return False

    def addAttribute(self, target_number, index_path, attribute_value, filename, hold = False):
        self.editAttribute(self, target_number, index_path, attribute_value, filename, hold = hold)

    def addToListAttribute(self, target_number, index_path, attribute_value, filename, hold = False):
        self.editAttribute(target_number, index_path, attribute_value, filename, isList = True, hold = hold)

    def removeAttribute(self, target_number, index_path, attribute_value, filename, hold = False):
        self.editAttribute(self, target_number, index_path, attribute_value, filename, remove = True, hold = hold)

    def removeFromListAttribute(self, target_number, index_path, attribute_value, filename, hold = False):
        self.editAttribute(target_number, index_path, attribute_value, filename, remove = True, isList = True, hold = hold)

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

    def release_process_lock(self):
        if DataAccess.user_manip_queue[0] == self.id_value:
            DataAccess.user_manip_queue.pop(0)

    def request_process_lock(self):
        # really it's not requesting anything, it's just waiting for its turn 
        self.queue_for_user()
        while not DataAccess.user_manip_queue[0] == self.id_value:
            1
        



# the 'hold' parameter in customShutil() (when True) means that still after this elementary operation (removal of the temporary file)
# the user/client/process still wants to remain active, that is doesnt want to allow other waiting processes to enter in the
# meantime .. until hold is finally set to false -> this effect is achieved by deliberately not calling .pop(0) on the waiting queue
# when hold = True, meaning that process is still active and the other proc.s still have to wait.
# This is a way to ensure that crucial operations consisting of more than one elementary op., and which could theoretically get screwed up 
# if some other proc. dazwischenfummelt (even if THAT should happen, the probility of damage is small anyway (but yeah, THEORETICALLY still there)),
# that now even theoretically damage can't happen.

# in general: when strings are received from the client, trim them (space, newline, other characters)
# as a general rule: id values are stored in form of strings. They are only interpreted as int by the method that uses them, according to the need

# for all processes: when you read and pseudo-write (tmpfile_with_process_id) it's all ok, but when you do an effective write, you wait your turn.

# https://www.youtube.com/watch?v=pkIS-bQGDQE
# Beyond the Flow of Time | Full Chrono Trigger Album [2021]
# https://www.youtube.com/watch?v=oHC_8SWX_kE   -   loony tunes back in action: aahaha haha
# https://www.youtube.com/watch?v=O9MvdMqKvpU   -   Pocahontas

# Erfahrung im Arbeitsmarkt, den Arbeitsmarkt kennenlernen

# https://github.com/Ankit404butfound/PyWhatKit/blob/master/pywhatkit/mail.py   -   pywhatkit send email

# batchata guitar plugin (FL Studio .. LMMS ?)
