import sys
import json
import shutil
import os
import random
import traceback
import qr_image_generator_2 as qr_generator
import base64
import time
import paypal_communication_2 as paypal_communication
#import video_formatter as video_formatter_2
import video_formatter_2 as video_formatter
from urllib.parse import urlparse, parse_qs
import threading

# keys for json data processing
number_key = "number"
json_content_key = "json_content"

# keys for user data
username_key = "username"
email_key = "email_address"
userid_key = "user_id"
password_key = "password"
passes_key = "passes"
language_preference_key = "language_preference"
iban_key = "iban"
# also outstanding_key is a user data key 

# keys for pass data
passid_key = "pass_id"
owner_key = "owner"
ga_key = "ga" # generative authority
va_key = "va" # verificative auth.
pre_req_key = "pre_requisites"
pre_req_of_key = "pre_requisite_of"
price_key = "price"
style_key = "style"
title_key = "title"
layers_key = "layers" # holds color info for each layer
owns_pass_key = "owns_pass"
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

video_key = "video"
video_sett_key = "video_settings"
video_scale_key = "video_scale"
video_transx_key = "video_translate_x"
video_transy_key = "video_translate_y"
chunk_number_key = "chunk_number"
chunk_amount_key = "chunk_amount" # can be used in general for the transmission of chunks of any data 
end_chunk_key = "end_chunk"
chunk_data_key = "chunk_data"

codes_key = "codes" # for pending codes
code_key = "code" # for one single code
qr_code_key = "qrcode" # an image
src_pass_key = "source_pass" # every single pass, src or not, has its own id. But source_pass is the id the user searches for       # taylr swft 4 grammys
src_block_key = "source_block" # means the owner of the source pass hasactively blocked this instance pass 
pre_requ_block_key = "pre_requisite_block"
outstanding_key = "outstanding" # a dict? hm..
outstanding_data_key = "outstanding_data"
paid_price_amount_key = "paid_price_amount"
settled_price_key = "settled_price"
acquisition_state_key = "acquisition_state" # the source owner can accept a pass as acquired 
negotiation_key = "negotiation"
message_source_owner_key = "message_source_owner"
message_instance_owner_key = "message_instance_owner"
message_source_update_key = "message_source_update"
message_owner_update_key = "message_owner_update"
pass_data_key = "pass_data"
# following options are only visible to the user (not the source) in acquisitions 
payment_config_key = "payment_configuration"
going_to_pay_amount_key = "going_to_pay_amount"
group_status_key = "grouping_status"
checklist_status_key = "checklist_status"
###
transaction_data_key = "transaction_data"
outstanding_transactions_key = "outstanding_transactions"
transaction_code_key = "transaction_code"
generated_transaction_code_key = "generated_transaction_code"
# use pass_data_key
going_to_pay_total_amount_key = "going_to_pay_total_amount"
timestamp_key = "timestamp" # here used for order creation Zeitpunkt, aber kann allg. genutzt werden
tutorial_key = "tutorial"

# keys for request identification
credentials_key = "credentials"
login_key = "login"
registration_key = "registration" # productpass, resell your pass, sell a service, sth
acquire_key = "acquire"
search_key = "search"
search_multiple_key = "search_multiple"
view_key = "view"
view_multiple_key = "view_multiple"
request_verification_key = "request_verification"
verify_key = "verify"
create_key = "create"
list_instance_outstandings_key = "list_instance_outstandings"
list_source_outstandings_key = "list_source_outstandings" # the user is ga, and wants all of the gas's outstanding instances 
block_key = "block_pass"
unblock_key = "unblock_pass"
update_instance_key = "update_instance_pass"
update_multiple_instances_key = "update_multiple_instance_passes"
update_controll_instance_key = "control_update_instance_pass"
set_transaction_key = "set_transaction"
generate_paypal_transaction_key = "paypal_tansaction"
generate_transaction_code_key = "generate_transaction_code"
transfer_video_key = "transfer_video"
set_language_preference_key = "set_language"
set_username_key = "set_username"
set_password_key = "set_password"
set_email_key = "set_email"
set_iban_key = "set_iban"

# keys for request process results (response)
registration_success_key = "registration" # not necessary, just use status_key
status_key = "status"
message_key = "message"
dialog_number_key = "dialog_number" # d.n.: receive message with d.n. k, I respond with a message with d.n. k+1
no_response_key = "no response"

line_separator = ":"
user_file_name = "C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\users.txt"
pass_file_name = "C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\passes.txt"
pass_images_path = "C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\pass_images\\"
pass_videos_path = "C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\pass_videos\\"
qr_code_images_path = "C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\qrcodes\\qr_code_images_2\\"

user_id_limit = 10000000000 # 10 Mrd.
pass_id_limit = 100000000000
max_outstanding_user_transactions = 100
max_buffered_video_chunks = 1000000 # 1 Mio. -> etwa 1GB bei 1MB-Chunks
styleVideo = 4000 # korrekt?
default_no_value = "Gary Patrick Spongebob"

# must match the constants in the html 
english_preference = 3
deutsch_preference = 2
italiano_preference = 1
english_index = "english"
deutsch_index = "deutsch"
italiano_index = "italiano"

# this version of the data manipulation logic is more (darauf ausgerichtet) less strict with som keys. Maybe a key exists maybe not. and if it doesnt, yeah sometimes throw am exception, but other times just continue, dont sweat it. 

class DataAccess:

    # class vars
    # queue of threads that want to writea file
    # identify each thread by their respective self.id_value
    # access class vars with DataAccess.class_var

    user_manip_queue = []
    pass_manip_queue = []
    host_file_mappings = {}
    websocket_reference = None # cant be set, because websocket has no reference because it's not a class. It's just executed on a script. 
    paypal_payment_token_mapping = {}
    tutorial_agent = None # is supposed to be an ever active DataAccess instance/object

    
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
        self.buffered_video_chunks = []
        self.expected_video_buffer_chunks_amount = 0;
        self.process_lock = False # you can also write a class ProcessLock with methids set() and release() 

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

                    if login_key in request:
                        response = self.get_post_login_user_metadata()

                    elif acquire_key in request:
                        response = self.buy_pass(request[acquire_key])
                        
                    elif search_key in request:
                        response = self.search_passes(request[search_key])

                    elif search_multiple_key in request:
                        response = self.search_multiple_passes(request[search_multiple_key])
                        
                    elif view_key in request:
                        response = self.view_passes(request[view_key])

                    elif view_multiple_key in request:
                        response = self.view_multiple_passes(request[view_multiple_key])
                        
                    elif create_key in request:
                        response = self.create_pass(request[create_key])

                    elif request_verification_key in request:
                        response = self.generate_verification(request[request_verification_key])

                    elif verify_key in request:
                        response = self.verify(request[verify_key])

                    elif block_key in request:
                        response = self.block_pass(request[block_key])

                    elif unblock_key in request:
                        response = self.unblock_pass(request[unblock_key])

                    elif list_instance_outstandings_key in request:
                        response = self.get_instance_outstandings()

                    elif list_source_outstandings_key in request:
                        response = self.get_source_outstandings()

                    elif update_instance_key in request:
                        response = self.update_instance_pass(request[update_instance_key])

                    elif update_multiple_instances_key in request:
                        response = self.update_multiple_instance_passes(request[update_multiple_instances_key])

                    elif set_transaction_key in request:
                        response = self.set_transaction(request[set_transaction_key])

                    elif generate_transaction_code_key in request:
                        response = self.generate_transaction_code()

                    elif generate_paypal_transaction_key in request:
                        response = self.generate_paypal_transaction(request[generate_paypal_transaction_key])

                    elif update_controll_instance_key in request:
                        response = self.update_instance_pass_controll(request[update_controll_instance_key])

                    elif transfer_video_key in request:
                        response = self.process_incoming_video_chunk(request[transfer_video_key])

                    elif set_language_preference_key in request:
                        response = self.set_language_preference(request[set_language_preference_key])
                    
                    elif set_password_key in request:
                        response = self.set_password(request[set_password_key])

                    elif set_username_key in request:
                        response = self.set_username(request[set_username_key])

                    elif set_email_key in request:
                        response = self.set_email_address(request[set_email_key])

                    elif set_iban_key in request:
                        response = self.set_iban_number(request[set_iban_key])
                        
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

    def get_post_login_user_metadata(self):
        # essentially this function serves to return the user's settings and data, such as language preference, IBAN, ... to be then saved in the client's webbrowser's cache 
        user_data = self.session_user_data
        return {status_key: True, language_preference_key: user_data[language_preference_key], iban_key: user_data[iban_key]} # status attribute here is always True, as this function can (should) only be called after credentials have been verified to be valid 

    def set_language_preference(self, preference_data):
        try:
            if language_preference_key in preference_data:
                lang_pref = preference_data[language_preference_key]
                try:
                    lang_pref = DataAccess.contentToInt(lang_pref)
                    if (lang_pref == english_preference) or (lang_pref == deutsch_preference) or (lang_pref == italiano_preference):
                        self.setAttribute(DataAccess.contentToInt(self.session_user_data[userid_key]), [language_preference_key], lang_pref, user_file_name)
                        self.session_user_data = self.read_line_by_number(DataAccess.contentToInt(self.session_user_data[userid_key]), user_file_name)[json_content_key]
                except Exception as e:
                    pass
        except Exception as e:
            print(f"Problem occured while setting new language for user. {e}")
            traceback.print_exc()
        return {}

    def choose_message_by_language(self, message_dict):
        message = ""
        try:
            if type(message_dict) is dict:
                current_language = self.session_user_data[language_preference_key]
                if current_language == english_preference:
                    message = message_dict[english_index]
                elif current_language == deutsch_preference:
                    message = message_dict[deutsch_index]
                elif current_language == italiano_preference:
                    message = message_dict[italiano_index]
        except:
            pass
        return message

    def set_password(self, user_data):
        set_state = False
        message = ""
        try:
            if password_key in user_data:
                new_password = DataAccess.contentToString(user_data[password_key])
                if type(new_password) is str:
                    if len(new_password) < 1:
                        message = self.choose_message_by_language(
                            {
                                english_index: "Empty password.",
                                deutsch_index: "Passwort leer.",
                                italiano_index: "Password vuoto."
                            }
                        )
                    else:
                        self.setAttribute(DataAccess.contentToInt(self.session_user_data[userid_key]), [password_key], new_password, user_file_name)
                        self.session_user_data = self.read_line_by_number(DataAccess.contentToInt(self.session_user_data[userid_key]), user_file_name)[json_content_key]
                        set_state = True
                        message = self.choose_message_by_language(
                            {
                                english_index: "Password updated.",
                                deutsch_index: "Passwort aktualisiert.",
                                italiano_index: "Password cambiata."
                            }
                        )
        except Exception as e:
            print(f"Problem occured while setting new password for user. {e}")
            traceback.print_exc()
            
        return {status_key: set_state, message_key: message}

    def set_username(self, user_data):
        # accertati che un nome di usuario non si ripeta 
        set_state = False
        message = ""
        try:
            if username_key in user_data:
                new_username = DataAccess.contentToString(user_data[username_key])
                if type(new_username) is str:
                    if len(new_username) < 1:
                        message = self.choose_message_by_language(
                            {
                                english_index: "Empty username.",
                                deutsch_index: "Benutzername leer.",
                                italiano_index: "Nome vuoto."
                            }
                        )
                    else:
                        new_username_lower = new_username.lower()
                        exists = False;
                        self.user_file.seek(0)
                        for line in self.user_file:
                            parsed_data = self.parse_line(line.strip())
                            if parsed_data:
                                pnumber = parsed_data[number_key]
                                json_data = parsed_data[json_content_key]
                                name_entry = DataAccess.contentToString(json_data[username_key]).lower()
                                if name_entry == new_username_lower:
                                    if not (new_username_lower == self.session_user_data[username_key].lower()): # if this IS the case, then the user is just typing in his old name, which can be axepted as the new name
                                        # Theoretically there is a potential collision with a concurrent register() call, s.t., however unlikely, two users could get the same username.
                                        message = self.choose_message_by_language(
                                            {
                                                english_index: f"The username \'{new_username}\' already exists. Please choose a different username.",
                                                deutsch_index: f"Der Name \'{new_username}\' ist bereits vergeben. Such dir bitte einen anderen aus.",
                                                italiano_index: f"Il nome &apos;{new_username}&apos; appartiene gi&agrave; a un&apos;altro usuario. Perfavore sciegliere un nome diverso."
                                            }
                                        )
                                        exists = True
                                    break 
                        if not exists:
                            self.setAttribute(DataAccess.contentToInt(self.session_user_data[userid_key]), [username_key], new_username, user_file_name)
                            self.session_user_data = self.read_line_by_number(DataAccess.contentToInt(self.session_user_data[userid_key]), user_file_name)[json_content_key]
                            set_state = True
                            message = self.choose_message_by_language(
                                {
                                    english_index: "Username updated.",
                                    deutsch_index: "Benutzername aktualisiert.",
                                    italiano_index: "Nome cambiato."
                                }
                            )
        except Exception as e:
            print(f"Problem occured while setting new username for user. {e}")
            traceback.print_exc()
            
        return {status_key: set_state, message_key: message}

    # ich sollte im user vielleicht ein Attribut 'old_username' hinzufügen, damit man sich im Notfall auch mit den alten Daten noch anmelden kann. Das gleiche mit Passwort. 
    def set_email_address(self, user_data):
        set_state = False
        message = ""
        try:
            if email_key in user_data:
                new_email = DataAccess.contentToString(user_data[email_key])
                if "@" not in new_email:
                    message = self.choose_message_by_language(
                        {
                            english_index: "eMail doesn&apos;t contain a &apos;@&apos;.",
                            deutsch_index: "eMail enth&auml;lt kein &apos;@&apos;.",
                            italiano_index: "Questo eMail non contiene un &apos;@&apos;."
                        }
                    )
                elif type(new_email) is str:
                    self.setAttribute(DataAccess.contentToInt(self.session_user_data[userid_key]), [email_key], new_email, user_file_name)
                    self.session_user_data = self.read_line_by_number(DataAccess.contentToInt(self.session_user_data[email_key]), user_file_name)[json_content_key]
                    set_state = True
                    message = self.choose_message_by_language(
                        {
                            english_index: "eMail updated.",
                            deutsch_index: "eMail aktualisiert.",
                            italiano_index: "eMail cambiato."
                        }
                    )
        except Exception as e:
            print(f"Problem occured while setting new username for user. {e}")
            traceback.print_exc()
            
        return {status_key: set_state, message_key: message}

    def set_iban_number(self, user_data):
        set_state = False
        message = ""
        try:
            if iban_key in user_data:
                new_iban = DataAccess.contentToString(user_data[iban_key])
                new_iban = new_iban.replace(" ", "")
                if type(new_iban) is str:
                    if not (len(new_iban) == 22):
                        message = self.choose_message_by_language(
                            {
                                english_index: "IBAN must have a length of 22 characters.",
                                deutsch_index: "IBAN muss 22 Zeichen lang sein.",
                                italiano_index: "L&apos;IBAN deve avere una larghezza di 22 caratteri."
                            }
                        )
                    else:
                        self.setAttribute(DataAccess.contentToInt(self.session_user_data[userid_key]), [iban_key], new_iban, user_file_name)
                        self.session_user_data = self.read_line_by_number(DataAccess.contentToInt(self.session_user_data[userid_key]), user_file_name)[json_content_key]
                        set_state = True
                        message = self.choose_message_by_language(
                            {
                                english_index: "IBAN updated.",
                                deutsch_index: "IBAN aktualisiert.",
                                italiano_index: "IBAN attualizzato!"
                            }
                        )
        except Exception as e:
            print(f"Problem occured while setting new iban for user. {e}")
            traceback.print_exc()

        return {status_key: set_state, message_key: message}

    def process_incoming_video_chunk(self, video_data):
        # diese Funktion ist ziemlich locker. Sie wird nicht darauf achten ob chunks in richtiger Reihenfolge kommen, oder ob der buffer geleert und neu aufgefüllt werden muss.
        # Sie ist ausschliesslich reaktiv. Die Logik und Überprüfung ob das Video richtig angekommen ist überlasse ich dem Client.
        chunk_processed = False;
        try:
            if chunk_number_key in video_data and chunk_data_key in video_data:
                chunk_number = video_data[chunk_number_key]
                if type(chunk_number) is int:
                    if chunk_number == 0:
                        if chunk_amount_key in video_data:
                            chunk_amount = video_data[chunk_amount_key]
                            if type(chunk_amount) is int:
                                self.buffered_video_chunks = [] # clear
                                self.expected_video_buffer_chunks_amount = chunk_amount
                                if self.expected_video_buffer_chunks_amount > max_buffered_video_chunks:
                                    self.expected_video_buffer_chunks_amount = max_buffered_video_chunks
                    if chunk_number < self.expected_video_buffer_chunks_amount:
                        if chunk_number < len(self.buffered_video_chunks):
                            self.buffered_video_chunks[chunk_number] = video_data[chunk_data_key] # yes the chunk_number acts as an index. It gives the sequence in which the chunks are to be read
                        else:
                            missing_gap = chunk_number - len(self.buffered_video_chunks)
                            for x in range(missing_gap):
                                self.buffered_video_chunks.append(None)
                            self.buffered_video_chunks.append(video_data[chunk_data_key])
                        chunk_processed = True
                        response = {status_key: True}
                        if end_chunk_key in video_data:
                            response[end_chunk_key] = True
                            '''
                            print("Trying to convert video data to video file:")
                            video_data = ""
                            for chunk_data in self.buffered_video_chunks:
                                video_data += chunk_data
                            print("Read video data.")
                            video_location = pass_videos_path + "youFatAss" + "." + "mp4"
                            with open(video_location, "wb") as video_file:
                                video_data_bytes = base64.b64decode(video_data)
                                video_file.write(video_data_bytes)
                                print("wrote video file")
                        #time.sleep(0.12)
                            '''
                        return response
        except Exception as e:
            print(f"Problem while processing video chunk. {e}")
            traceback.print_exc()
        return {status_key: False}

    def view_multiple_passes(self, search_data):
        if (passid_key in search_data) and (title_key in search_data):
            pass_id_data = search_data[passid_key]
            title_data = search_data[title_key]
            if (type(pass_id_data) is list) and (type(title_data) is list):
                if len(pass_id_data) == len(title_data):
                    all_pass_data = []
                    for i in range(len(pass_id_data)):
                        pass_data = self.view_passes(
                            {
                                passid_key: pass_id_data[i],
                                title_key: title_data[i]
                            }
                        )
                        all_pass_data = all_pass_data + pass_data[pass_data_key] # also add if pass_data[pass_data_key] is empty? 
                    return {pass_data_key: all_pass_data}
        return {pass_data_key: []}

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

            #if not ((len(search_id) == 0) and (len(search_string) == 0)): # or True, if you wanna allow empty search listing
            if True:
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
                    read_line = self.read_line_by_number(int(instance_id), pass_file_name)
                    instance_data = read_line[json_content_key]
                    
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
                        if video_key in pass_data:
                            pass_entry[video_key] = pass_data[video_key]
                        if video_sett_key in pass_data:
                            pass_entry[video_sett_key] = pass_data[video_sett_key].copy()
                        if src_block_key in instance_data:
                            pass_entry[src_block_key] = instance_data[src_block_key]
                        if pre_requ_block_key in instance_data:
                            pass_entry[pre_requ_block_key] = instance_data[pre_requ_block_key]
                        if pre_req_key in pass_data:
                            pass_entry[pre_req_key] = pass_data[pre_req_key].copy()
                        if src_pass_key in instance_data:
                            # the evaluation of this comparison should be equivalent to 'instance_id != source_id' 
                            # instance_data[src_pass_key] should always be the same as source_id
                            pass_entry[src_pass_key] = instance_data[src_pass_key]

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
            user_data = self.session_user_data
            user_owned_passes = []
            for x in user_data[passes_key]:
                user_owned_passes.append(self.read_line_by_number(DataAccess.contentToInt(x), pass_file_name)[json_content_key])
            search_string = ""
            search_id = ""
            if src_pass_key in search_data:
                sp = search_data[src_pass_key]
                if type(sp) == int:
                    sp = str(sp)
                search_id = sp

            if title_key in search_data:
                search_string = search_data[title_key] # also give search_string a max length, zB 20 Zeichen 

            #if not ((len(search_id) == 0) and (len(search_string) == 0)):
            if True:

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
                                    if pre_req_of_key in pass_data:
                                        pass_entry[pre_req_of_key] = pass_data[pre_req_of_key].copy()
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
                                    if video_key in pass_data:
                                        pass_entry[video_key] = "/" + pass_data[video_key]
                                    if video_sett_key in pass_data:
                                        pass_entry[video_sett_key] = pass_data[video_sett_key].copy()
                                        
                                    pass_entry[owns_pass_key] = False
                                    found_instance = False
                                    for x in user_owned_passes:
                                        if not found_instance:
                                            # probably è perche sto leggendo (readline) qui, mentre faccio lo stesso nel main loop (seek 0 etc.)
                                            # user_pass_data = self.read_line_by_number(DataAccess.contentToInt(x), pass_file_name)[json_content_key]
                                            user_pass_data = x
                                            try:
                                                if src_pass_key in user_pass_data:
                                                    if user_pass_data[src_pass_key] == pass_data[passid_key]:
                                                        pass_entry[owns_pass_key] = True
                                                        found_instance = True
                                                else:
                                                    if user_pass_data[passid_key] == pass_data[passid_key]:
                                                        pass_entry[owns_pass_key] = True
                                                        found_instance = True
                                            except:
                                                traceback.print_exc()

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
        owning = False
        message = ""

        try:
            if passid_key in pass_data:
                read_line = self.read_line_by_number(int(pass_data[passid_key]), pass_file_name)
                if read_line:
                    pass_acquire_data = read_line[json_content_key]
                    #print("pass_acquire_data: \n" + str(pass_acquire_data))
                    if src_pass_key in pass_acquire_data:
                        pass_data[passid_key] = pass_acquire_data[src_pass_key]
                        pass_acquire_data = self.read_line_by_number(int(pass_data[passid_key]), pass_file_name)[json_content_key]
                        # makes sure you're acquiring a source pass, not an instance pass
                    ud = self.session_user_data
                    user_sources = []
                    user_instances_data = [] # analog zu user_sources
                    owning = False
                    for pass_id in ud[passes_key]:
                        try:
                            content = self.read_line_by_number(int(pass_id), pass_file_name)[json_content_key]
                            if src_pass_key in content:
                                if content[src_pass_key] == pass_data[passid_key]:
                                    owning = True
                                    # message is formated to be represented in an .innerHTML 
                                    message = self.choose_message_by_language(
                                        {
                                            english_index: "You already own this pass. As of now users can't own two instances of the same pass.",
                                            deutsch_index: "Du besitzt bereits diesen Pass. Momentan kann man nur eine Instanz des gleichen Passes besitzen.",
                                            italiano_index: "Hai gi&agrave; aquistato questo pass. Al momento &eacute; soltanto possibile avere una sola istanza dello stesso Pass."
                                        }
                                    )
                                    #break
                                user_sources.append(content[src_pass_key])
                                user_instances_data.append(content)
                            else:
                                if pass_id == pass_data[passid_key]:
                                    owning = True
                                    message = self.choose_message_by_language(
                                        {
                                            english_index: "You created this pass. Therefor you already own it.",
                                            deutsch_index: "Du hast diesen Pass erstellt. Daher besitzt du ihn bereits.",
                                            italiano_index: "Tu hai creato questo Pass. Per quello lo possiedi gi&agrave;."
                                        }
                                    )
                                    #break
                                user_sources.append(pass_id)
                                user_instances_data.append(content)
                        except Exception as e:
                            print(f"Exception during check of whether user already owns pass or not: {e}")

                    if pre_req_key not in pass_acquire_data:
                        raise Exception("The pass to be acquired doesnt have a field for pre-requisites. This shouldn't be.")
                    fulfills_prerequisites = True
                    blockage_state = False
                    pre_requisites = pass_acquire_data[pre_req_key]
                    if not owning: # 'if' war vorher nicht da 
                        for f in range(len(pre_requisites)):
                            pr = pre_requisites[f]
                            if pr not in user_sources:
                                fulfills_prerequisites = False
                                message = self.choose_message_by_language(
                                    {
                                        english_index: "You don't fulfill all pre-requisites. You need to own the pre-requisite passes first.",
                                        deutsch_index: "Du erf&uuml;llst nicht alle Voraussetzungen um diesen Pass zu erwerben.<br><br>Du musst zun&auml;chst diese erwerben.",
                                        italiano_index: "Non possiedi ancora tutti i pre-requisiti per aquistare questo Pass."
                                    }
                                )
                                break # dont break if you wanna list all missing passes and show the list to the user
                            else:
                                pr_instance_data = user_instances_data[f]
                                if src_block_key in pr_instance_data:
                                    blockage_state = blockage_state or pr_instance_data[src_block_key]
                                if pre_requ_block_key in pr_instance_data:
                                    blockage_state = blockage_state or pr_instance_data[pre_requ_block_key]
                            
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

                        # fulfillng/having the pre-requisites is one thing, whether they are unblocked is something else 
                        pass_entry = {
                            passid_key: str(new_id),
                            owner_key: ud[userid_key],
                            ga_key: False,
                            va_key: True,
                            src_pass_key: pass_data[passid_key],
                            src_block_key: False,
                            pre_requ_block_key: blockage_state, # at the time of aquisition the pre-requisites might already not all be free/unblocked
                            outstanding_data_key: {
                                settled_price_key: pass_acquire_data[price_key],
                                paid_price_amount_key: 0.0,
                                acquisition_state_key: False, # means the owner hasnt fully accepted the ownership of the instance, means a source block can be set by the source owner any time. As soon as it's accepted, the instance pass wont be source-blockable anymore  
                                negotiation_key: {
                                    message_source_update_key: False,
                                    message_source_owner_key: "",
                                    message_owner_update_key: False,
                                    message_instance_owner_key: ""
                                }
                            },
                            payment_config_key: {
                                going_to_pay_amount_key: 0.0,
                                group_status_key: False,
                                checklist_status_key: False
                            }
                        }

                        if self.add_line(new_id, pass_entry, pass_file_name):
                            if price_key in pass_acquire_data: # should always be 
                                try:
                                    if pass_acquire_data[price_key] > 0.0:
                                        if outstanding_key not in pass_acquire_data:
                                            self.addAttribute(pass_acquire_data[passid_key], [outstanding_key], [str(new_id)], pass_file_name)
                                        else:
                                            self.addToListAttribute(pass_acquire_data[passid_key], [outstanding_key], str(new_id), pass_file_name)
                                except:
                                    pass
                            ud = self.session_user_data
                            self.delete_line_by_number(int(ud[userid_key]), user_file_name, hold = True) # id: int outside of the json, but string inside .. make it also an int in the future
                            ud[outstanding_key].append(str(new_id))
                            ud[passes_key].append(str(new_id))
                            self.add_line(int(ud[userid_key]), ud, user_file_name)
                            bought = True
                            # message = "The pass has been acquired."
                            message = self.choose_message_by_language(
                                {
                                    english_index: "You have acquired the pass.",
                                    deutsch_index: "Pass wurde erworben.",
                                    italiano_index: "Pass aquistato!"
                                }
                            )
                    
        except Exception as e:
            traceback.print_exc()
            print(f"Exception while buying pass. {e}")

        return {status_key: bought, message_key: message, owns_pass_key: owning} # the thirs attr. "owns_pass_key" was added later, and for now is only needed by the tutorial agent to see if a pre-requisite is already owned.

    # future notes for create_pass(): As of now, the creator can crreate the pass with specified pre_requisites, w/o themselves having to fullfill those pre-requisites. But remember, An owner's source pass is also an instance pass  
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
                          pre_req_of_key: [],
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
                          video_key: "no_video.mp4",
                          video_sett_key: {
                            scale_key: 1.0,
                            transx_key: 0,
                            transy_key: 0
                            },
                          codes_key: [],
                          outstanding_key: [],
                          pre_requ_block_key: False # the block attr. exists here, as it does for all other instance passes. Whether you want to use it, or give it relevance, is up to you .. to how you implement the methods that work with it (and dont work with it) 
                          }

            style_number = -1
            if ga_key in pass_data:
                pass_entry[ga_key] = pass_data[ga_key]
            if va_key in pass_data:
                pass_entry[va_key] = pass_data[va_key]
            if pre_req_key in pass_data:
                pass_entry[pre_req_key] = []
                # check whether pre-requisites are actual source ids
                for pre_requ_pass_id in pass_data[pre_req_key]:
                    try:
                        pre_requ_data = self.read_line_by_number(DataAccess.contentToInt(pre_requ_pass_id), pass_file_name)[json_content_key]
                        if (src_pass_key not in pre_requ_data) and (pre_requ_pass_id not in pass_entry[pre_req_key]):
                            # now also make sure the creator (user) already has acquired/owns the pre-requisite
                            '''ud = self.session_user_data
                            pre_requ_acquired = False
                            if pre_requ_pass_id in ud[passes_key]:
                                pre_requ_acquired = True
                            else:
                                user_pass_data = self.read_line_by_number(DataAccess.contentToInt(pre_requ_pass_id), pass_file_name)[json_content_key]
                            if pre_requ_acquired:'''
                            if True:
                                pass_entry[pre_req_key].append(pre_requ_pass_id)
                                pre_requ_of_list_exists = True
                                if pre_req_of_key not in pre_requ_data:
                                    pre_requ_of_list_exists = False
                                    pre_requ_data[pre_req_of_key] = []
                                if new_id not in pre_requ_data[pre_req_of_key]:
                                    pre_requ_data[pre_req_of_key].append(DataAccess.contentToString(new_id))
                                    if pre_requ_of_list_exists:
                                        self.addToListAttribute(DataAccess.contentToInt(pre_requ_pass_id), [pre_req_of_key], DataAccess.contentToString(new_id), pass_file_name)
                                    else:
                                        self.addAttribute(DataAccess.contentToInt(pre_requ_pass_id), [pre_req_of_key], pre_requ_data[pre_req_of_key], pass_file_name)
                    except:
                        pass
            if price_key in pass_data:
                pass_entry[price_key] = pass_data[price_key]
            if style_key in pass_data:
                style_number = pass_data[style_key]
                pass_entry[style_key] = pass_data[style_key]
            if title_key in pass_data:
                pass_entry[title_key] = pass_data[title_key]
            if layers_key in pass_data:
                pass_entry[layers_key] = pass_data[layers_key].copy()
            if img_key in pass_data:
                try:
                    image_data = pass_data[img_key]
                    image_format = "jpeg" # "png" # Mr. MIME type/format 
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
            if style_number == styleVideo:
                try:
                    video_data = ""
                    video_format = "mp4"
                    string_new_id = str(new_id)
                    for chunk_data in self.buffered_video_chunks:
                        video_data += chunk_data
                    video_location = pass_videos_path + string_new_id + "." + video_format
                    with open(video_location, "wb") as video_file:
                        video_data_bytes = base64.b64decode(video_data)
                        video_file.write(video_data_bytes)
                        video_formatter.reformat_video(pass_videos_path, string_new_id, video_format)
                    video_file_name = f"{string_new_id}.{video_format}"
                    pass_entry[video_key] = video_file_name
                    DataAccess.host_file_mappings["/" + video_file_name] = pass_videos_path + video_file_name
                    self.buffered_video_chunks = [] # clear 
                except Exception as e:
                    print(f"Error during saving of video: {e}.") # togli Exception in un contesto prodottivo .. attacchi potenziali, e in questo caso non ce bisogno di vedere errori sulla console, semplicemente puoi ignorare  
                    pass_entry[video_key] = "no_video." + video_format
            if video_sett_key in pass_data:
                settings_data = pass_data[video_sett_key]
                if scale_key in settings_data and transx_key in settings_data and transy_key in settings_data:
                    # potrei verificare il tipo (int, float)
                    pass_entry[video_sett_key] = pass_data[video_sett_key].copy()
            if codes_key in pass_data:
                pass_entry[codes_key] = pass_data[codes_key].copy()

            if self.add_line(new_id, pass_entry, pass_file_name):
                ud = self.session_user_data
                self.delete_line_by_number(int(ud[userid_key]), user_file_name, hold = True) # id: int outside of the json, but string inside .. make it also an int in the future
                ud[passes_key].append(str(new_id))
                self.add_line(int(ud[userid_key]), ud, user_file_name)
                created = True
                message = self.choose_message_by_language(
                    {
                        english_index: "The pass has been created.",
                        deutsch_index: "Pass erstellt.",
                        italiano_index: "Pass creato!"
                    }
                )

            # perform additional action in case pass_data is labelled as a tutorial .. attention: this tutorial_key check, and in fact the entire create_pass method, may be used multiple times as a DoS attack
            # remember, you also have to acquire the prerequisites first, if there are any
            # you may even consider doing all this in a parallel thread, to do this in the background .. is nicer and more elegant 
            try:
                pre_req_passes_source_ids = pass_entry[pre_req_key]
                if tutorial_key in pass_data and pass_data[tutorial_key] == True and len(pre_req_passes_source_ids) <= 1:
                    #print("Yo MAMA so FAT!")
                    def acquire_tutorial_pre_requisite_passes():
                        #print("Yo MAMA executing method")
                        proceed = False #True
                        #print(f"YO MAMA has {pre_req_passes_source_ids} pre requisites")
                        if len(pre_req_passes_source_ids) == 1:
                            #print("YO MAMA has exactly 1 pre-requisite")
                            request_response = DataAccess.tutorial_agent.process_client_request(
                                {
                                    credentials_key: {
                                        username_key: DataAccess.tutorial_agent.session_user_data[username_key],
                                        password_key: DataAccess.tutorial_agent.session_user_data[password_key]
                                    },
                                    acquire_key: {
                                        passid_key: pre_req_passes_source_ids[0], # you may do a conversion to int or string here, but the receiving method already takes care of this
                                    },
                                    tutorial_key: True,
                                    dialog_number_key: 4444
                                }
                            )
                            try:
                                proceed = request_response[status_key] or request_response[owns_pass_key]
                            except Exception as e:
                                print("Yo MAMA Exception 1")
                                1
                        if (proceed): # or better 'proceed == True'?
                            #print("Yo MAMA proceeding")
                            DataAccess.tutorial_agent.process_client_request(
                                {
                                    credentials_key: {
                                        username_key: DataAccess.tutorial_agent.session_user_data[username_key],
                                        password_key: DataAccess.tutorial_agent.session_user_data[password_key]
                                    },
                                    acquire_key: {
                                        passid_key: new_id,
                                    },
                                    tutorial_key: True,
                                    dialog_number_key: 4444
                                }
                            )
                    execution_thread = threading.Thread(target=acquire_tutorial_pre_requisite_passes, kwargs={})
                    execution_thread.start()
            except Exception as e:
                print(f"Error trying to acquire pass for tutorial by the tutorial agent.\n {e}")

        except Exception as e:
            print(f"Error while creating pass. {e}")

        return {status_key: created, message_key: message}

    def get_instance_outstandings(self):
        assembled_list = False
        outstandings_list = []
        user_data = self.session_user_data
        try:
            if outstanding_key in user_data:
                for instance_id in user_data[outstanding_key]:
                    title_entry = "no text"
                    img_entry = "no image"
                    img_settings_entry = "no image settings"
                    price_entry = 0
                    instance_data = self.read_line_by_number(DataAccess.contentToInt(instance_id), pass_file_name)[json_content_key]
                    if src_pass_key in instance_data:
                        source_data = self.read_line_by_number(DataAccess.contentToInt(instance_data[src_pass_key]), pass_file_name)[json_content_key]
                        title_entry = source_data[title_key]
                        img_entry = source_data[img_key]
                        img_settings_entry = source_data[img_sett_key]
                        price_entry = source_data[price_key]
                    else:
                        print("No source pass should be outstanding. This shouldn't be possible.")
                    instance_data[title_key] = title_entry
                    instance_data[img_key] = img_entry
                    instance_data[img_sett_key] = img_settings_entry
                    instance_data[price_key] = price_entry
                    outstandings_list.append(instance_data) # aggiungi anche proprietario di src ?  
            else:
                self.addAttribute(user_data[userid_key], [outstanding_key], [], user_file_name)
            assembled_list = True
        except Exception as e:
            print(f"Error during listing of outstanding instances for user:\n{e}")
        return {status_key: assembled_list, pass_data_key: outstandings_list}

    def get_source_outstandings(self):
        assembled_list = False
        outstandings_list = []
        user_data = self.session_user_data
        source_list = []
        try:
            for pass_id in user_data[passes_key]:
                pass_data = self.read_line_by_number(DataAccess.contentToInt(pass_id), pass_file_name)[json_content_key]
                if src_pass_key not in pass_data:
                    if outstanding_key in pass_data:
                        for outstanding_id in pass_data[outstanding_key]:
                            instance_data = self.read_line_by_number(DataAccess.contentToInt(outstanding_id), pass_file_name)[json_content_key]
                            try:
                                instance_data.pop(pre_requ_block_key) # the information whether the pass is pre-req-blocked doesnt concern the source
                                instance_data.pop(payment_config_key)
                            except:
                                pass
                            instance_data[title_key] = pass_data[title_key]
                            instance_data[img_key] = pass_data[img_key]
                            instance_data[img_sett_key] = pass_data[img_sett_key]
                            instance_data[price_key] = pass_data[price_key]
                            outstandings_list.append(instance_data) # aggiungi titolo, foto e config.i   
            assembled_list = True
        except Exception as e:
            print(f"Error during listing of outstanding instances of owner's sources:\n{e}")
        return {status_key: assembled_list, pass_data_key: outstandings_list}

    def update_instance_pass(self, update_pass_data):
        try:
            if passid_key in update_pass_data:
                user_data = self.session_user_data
                #user_id = user_data[userid_key]
                pass_data = self.read_line_by_number(DataAccess.contentToInt(update_pass_data[passid_key]), pass_file_name)[json_content_key]
                if user_data[userid_key] == pass_data[owner_key]:
                    # user owns the instance
                    if payment_config_key not in pass_data:
                        pass_data[payment_config_key] = {
                            going_to_pay_amount_key: 0.0,
                            group_status_key: False,
                            checklist_status_key: False
                        }
                    pdc = pass_data[payment_config_key]
                    if payment_config_key in update_pass_data:
                        pc = update_pass_data[payment_config_key]
                        if going_to_pay_amount_key in pc:
                            if type(pc[going_to_pay_amount_key]) is float:
                                pdc[going_to_pay_amount_key] = pc[going_to_pay_amount_key]
                    if payment_config_key in update_pass_data:
                        pc = update_pass_data[payment_config_key]
                        if going_to_pay_amount_key in pc:
                            if type(pc[group_status_key]) is bool:
                                pdc[group_status_key] = pc[group_status_key]
                    if payment_config_key in update_pass_data:
                        pc = update_pass_data[payment_config_key]
                        if going_to_pay_amount_key in pc:
                            if type(pc[checklist_status_key]) is bool:
                                pdc[checklist_status_key] = pc[checklist_status_key]

                    # save pass_data
                    self.setAttribute(DataAccess.contentToInt(pass_data[passid_key]), [payment_config_key], pdc, pass_file_name)

                    if src_pass_key in pass_data:
                        if negotiation_key in update_pass_data:
                            if message_instance_owner_key in update_pass_data[negotiation_key]:
                                value = update_pass_data[negotiation_key][message_instance_owner_key]
                                if type(value) is str:
                                    pass_data[outstanding_data_key][negotiation_key][message_instance_owner_key] = value
                                    self.setAttribute(DataAccess.contentToInt(pass_data[passid_key]), [outstanding_data_key, negotiation_key, message_instance_owner_key], value, pass_file_name)

        except Exception as e:
            traceback.print_exc()
            print(f"Error during update of instance pass.\n {e}")
        return {}

    def update_instance_pass_controll(self, update_pass_data):
        # to update instance data from control -> source calls this 
        try:
            if passid_key in update_pass_data:
                user_data = self.session_user_data
                #user_id = user_data[userid_key]
                pass_data = self.read_line_by_number(DataAccess.contentToInt(update_pass_data[passid_key]), pass_file_name)[json_content_key]
                if src_pass_key in pass_data:
                    source_data = self.read_line_by_number(DataAccess.contentToInt(pass_data[src_pass_key]), pass_file_name)[json_content_key]
                    owner_data = self.read_line_by_number(DataAccess.contentToInt(pass_data[owner_key]), user_file_name)[json_content_key]
                    if user_data[userid_key] == source_data[owner_key]:
                        # user owns the source of the instance
                        if outstanding_data_key in pass_data:
                            outs_data = pass_data[outstanding_data_key]

                            if negotiation_key in outs_data and negotiation_key in update_pass_data:
                                if message_source_owner_key in outs_data[negotiation_key] and message_source_owner_key in update_pass_data[negotiation_key]:
                                    value = update_pass_data[negotiation_key][message_source_owner_key]
                                    if type(value) is str:
                                        outs_data[negotiation_key][message_source_owner_key] = value # useless
                                        self.setAttribute(DataAccess.contentToInt(pass_data[passid_key]), [outstanding_data_key, negotiation_key, message_source_owner_key], value, pass_file_name)

                            if settled_price_key in update_pass_data:
                                settled_price = update_pass_data[settled_price_key]
                                if type(settled_price) is not float:
                                    try:
                                        settled_price = float(settled_price)
                                    except:
                                        pass
                                if type(settled_price) is float:
                                    outs_data[settled_price_key] = settled_price
                                    # save pass_data
                                    self.setAttribute(DataAccess.contentToInt(pass_data[passid_key]), [outstanding_data_key, settled_price_key], settled_price, pass_file_name)

                            if acquisition_state_key in update_pass_data:
                                acquisition_state = update_pass_data[acquisition_state_key]
                                if type(acquisition_state) is not bool:
                                    try:
                                        acquisition_state = bool(acquisition_state)
                                    except:
                                        pass
                                if type(acquisition_state) is bool:
                                    if acquisition_state: # <-- das hat gefehlt 
                                        outs_data[acquisition_state_key] = acquisition_state
                                        # unblock if necessary
                                        if pass_data[src_block_key] == True:
                                            self.unblock_pass(
                                                {
                                                    passid_key: pass_data[passid_key]
                                                }
                                            )
                                        # remove from outstanding passes
                                        if outstanding_key in source_data and outstanding_key in owner_data:
                                            if pass_data[passid_key] in source_data[outstanding_key] and pass_data[passid_key] in owner_data[outstanding_key]:
                                                self.removeFromListAttribute(DataAccess.contentToInt(source_data[passid_key]), [outstanding_key], pass_data[passid_key], pass_file_name, hold = True)
                                                self.removeFromListAttribute(DataAccess.contentToInt(owner_data[userid_key]), [outstanding_key], pass_data[passid_key], user_file_name)
                                        self.setAttribute(DataAccess.contentToInt(pass_data[passid_key]), [outstanding_data_key, acquisition_state_key], acquisition_state, pass_file_name)
                                        
        except Exception as e:
            traceback.print_exc()
            print(f"Error during controll update of instance pass.\n {e}")
        return {}

    # this is a function that the controller DataAccess can call. For such functions you can try to implement a mechanism or check, that only allows the controller and no other thread to call these functions 
    def remove_instance_from_outstanding(self, pass_id):
        pass

    def update_multiple_instance_passes(self, update_passes_data):
        try:
            if type(update_passes_data) is list:
                for update_pass_data in update_passes_data:
                    # here instead of duplicating the code from update_instance_pass, just call update_instance_pass()
                    if passid_key in update_pass_data:
                        user_data = self.session_user_data
                        #user_id = user_data[userid_key]
                        pass_data = self.read_line_by_number(DataAccess.contentToInt(update_pass_data[passid_key]), pass_file_name)[json_content_key]
                        if user_data[userid_key] == pass_data[owner_key]:
                            # user owns the instance
                            if payment_config_key not in pass_data:
                                pass_data[payment_config_key] = {
                                    going_to_pay_amount_key: 0.0,
                                    group_status_key: False,
                                    checklist_status_key: False
                                }
                            pdc = pass_data[payment_config_key]
                            if payment_config_key in update_pass_data:
                                pc = update_pass_data[payment_config_key]
                                if going_to_pay_amount_key in pc:
                                    if type(pc[going_to_pay_amount_key]) is float:
                                        pdc[going_to_pay_amount_key] = pc[going_to_pay_amount_key]
                            if payment_config_key in update_pass_data:
                                pc = update_pass_data[payment_config_key]
                                if going_to_pay_amount_key in pc:
                                    if type(pc[group_status_key]) is bool:
                                        pdc[group_status_key] = pc[group_status_key]
                            if payment_config_key in update_pass_data:
                                pc = update_pass_data[payment_config_key]
                                if going_to_pay_amount_key in pc:
                                    if type(pc[checklist_status_key]) is bool:
                                        pdc[checklist_status_key] = pc[checklist_status_key]

                            # save pass_data
                            self.setAttribute(DataAccess.contentToInt(pass_data[passid_key]), [payment_config_key], pdc, pass_file_name)
        except Exception as e:
            traceback.print_exc()
            print(f"Error during update of instance pass.\n {e}")
        return {}

    def generate_transaction_code(self):
        user_data = self.session_user_data
        size = 15
        code = ""
        for i in range(size):
            code += str(random.randint(0, 9))
        self.setAttribute(DataAccess.contentToInt(user_data[userid_key]), [transaction_data_key, generated_transaction_code_key], code, user_file_name)
        self.session_user_data = self.read_line_by_number(DataAccess.contentToInt(user_data[userid_key]), user_file_name)[json_content_key] # <-- this line is VERY importnant. Here you are updating session_user_data at runtime, cause you need to. Do this in all places where the user's data must be updated at runtime! .. or alternatively just read from the userfile directly in these cases, and dint update user_session
        # you can orient yourself by the format of buy_pass(), you did it right there 
        return {status_key: True, transaction_code_key: code}

    @classmethod
    def generate_transaction_code_simple(cls):
        # just generates a code, but doesnt set/change the user data 
        size = 15
        code = ""
        for i in range(size):
            code += str(random.randint(0, 9))
        return code

    def set_transaction(self, transaction_data):
        transaction_set = False
        message = ""
        try:
            if transaction_code_key in transaction_data:
                user_data = self.session_user_data
                trans_data = user_data[transaction_data_key]
                if (transaction_data[transaction_code_key] == trans_data[generated_transaction_code_key]) and not (transaction_data[transaction_code_key] == default_no_value):
                    if pass_data_key in transaction_data:
                        if len(transaction_data[pass_data_key]) > 0:
                            try:
                                total_amount = 0.0
                                new_transactions_list = []
                                for instance_data in transaction_data[pass_data_key]:
                                    if passid_key in instance_data and going_to_pay_amount_key in instance_data:
                                        if instance_data[passid_key] in user_data[outstanding_key]:
                                            # I know here that the pass is actually still outstanding 
                                            new_transactions_list.append(
                                                {
                                                    passid_key: instance_data[passid_key],
                                                    going_to_pay_amount_key: instance_data[going_to_pay_amount_key]
                                                }
                                            )
                                            total_amount += instance_data[going_to_pay_amount_key]
                                if len(new_transactions_list) > 0:
                                    new_transaction_entry = {
                                        transaction_code_key: transaction_data[transaction_code_key],
                                        going_to_pay_total_amount_key: total_amount,
                                        timestamp_key: str(time.time()), # potrei anche usare time.localtime() che mi da informazioni nel formato giorno, minuto secondo,... ma va bene cosi, sti cazzi 
                                        pass_data_key: new_transactions_list
                                    }
                                    # save new_transaction_entry
                                    outs_trans = trans_data[outstanding_transactions_key]
                                    if len(outs_trans) > max_outstanding_user_transactions:
                                        difference = len(outs_trans) - max_outstanding_user_transactions
                                        count = 0
                                        while count < difference:
                                            # you can do this better by checking the timestamp, and removing the oldest transaction entry 
                                            outs_trans.pop(0) 
                                            count += 1
                                    outs_trans.append(new_transaction_entry)
                                    # the following call works, but you are copying an entire list with 100 or more entries, just changing one entry, and then writing everything back. In this case you should just operate on the list directly, calling rmoveFromListAttribute() and addToListAttribute().
                                    # however in the current implementation the call removeFromListAttribute() only works if the value to be removed is primitive, .. and then the first occurence will be removed. For more complex elements (another list, or an Object) you could implement a new function removeFromList...() which lets you remove by giving the index, instead of the value.
                                    self.setAttribute(DataAccess.contentToInt(user_data[userid_key]), [transaction_data_key, outstanding_transactions_key], outs_trans, user_file_name)
                                    self.setAttribute(DataAccess.contentToInt(user_data[userid_key]), [transaction_data_key, generated_transaction_code_key], default_no_value, user_file_name)
                                    self.session_user_data = self.read_line_by_number(DataAccess.contentToInt(user_data[userid_key]), user_file_name)[json_content_key]
                                    transaction_set = True
                                else:
                                    message = self.choose_message_by_language(
                                        {
                                            english_index: "This is an empty transaction. You have to at least transfer some money for one pass that is not yet fully acquired.",
                                            deutsch_index: "Leere &Uuml;berweisung. Du musst zumindest f&uuml;r einen Pass etwas &uuml;berweisen.",
                                            italiano_index: "Bonifico vuoto. Devi trasferire qualcosa per almeno un Pass."
                                        }
                                    )
                            except Exception as e:
                                traceback.print_exc()
                                message = self.choose_message_by_language(
                                    {
                                        english_index: "Provided transaction data is erroneous.",
                                        deutsch_index: "&Uuml;berweisungsdaten sind fehlerhaft.",
                                        italiano_index: "Dati per il bonifico sono errati."
                                    }
                                )
                        else:
                            message = self.choose_message_by_language(
                                {
                                    english_index: "This is an empty transaction. You have to at least transfer some money for one pass.",
                                    deutsch_index: "Leere &Uuml;berweisung. Du musst zumindest f&uuml;r einen Pass etwas &uuml;berweisen.",
                                    italiano_index: "Bonifico vuoto. Devi trasferire qualcosa per almeno un Pass."
                                }
                            )
                    else:
                        pass
                else:
                    message = self.choose_message_by_language(
                        {
                            english_index: "The given transaction code is not valid. Please regenerate it and try again.",
                            deutsch_index: "Der Verwendungszweck ist falsch. Bitte regenerieren.",
                            italiano_index: "Il codice d&apos;identificazione per il bonifico &eacute; sbagliato.<br>Per favore rigenerarlo."
                        }
                    )
            else:
                message = "Please provide a valid transaction code"
        except Exception as e:
            traceback.print_exc()
            print(f"Error while setting transaction for user.\n {e}") # print such messages while also giving the current client id (session) .. so kannst du auch client-Verbindungen abbrechen wenn dus brauchst
        return {status_key: transaction_set, message_key: message}

    def generate_paypal_transaction(self, transaction_data):
        transaction_generated = False
        message = ""
        try:
            user_data = self.session_user_data
            trans_data = user_data[transaction_data_key]
            if pass_data_key in transaction_data and type(transaction_data[pass_data_key]) is list:
                if len(transaction_data[pass_data_key]) > 0:
                    try:
                        no_amount = 0.0
                        total_amount = no_amount
                        new_transactions_list = []
                        for instance_data in transaction_data[pass_data_key]:
                            if passid_key in instance_data and going_to_pay_amount_key in instance_data:
                                if instance_data[passid_key] in user_data[outstanding_key]:
                                    # I know here that the pass is actually still outstanding 
                                    new_transactions_list.append(
                                        {
                                            passid_key: instance_data[passid_key],
                                            going_to_pay_amount_key: instance_data[going_to_pay_amount_key]
                                        }
                                    )
                                    total_amount += instance_data[going_to_pay_amount_key]
                        if len(new_transactions_list) > 0 and total_amount > no_amount:
                            new_transaction_entry = {
                                transaction_code_key: DataAccess.generate_transaction_code_simple(),
                                going_to_pay_total_amount_key: total_amount,
                                timestamp_key: str(time.time()), # potrei anche usare time.localtime() che mi da informazioni nel formato giorno, minuto secondo,... ma va bene cosi, sti cazzi 
                                pass_data_key: new_transactions_list
                            }
                            transaction_code = new_transaction_entry[transaction_code_key]
                            # mach pp bezahlung
                            pp = paypal_communication
                            """if total_amount <= 0.3: # <- paypal Gebuehern einberechnen 
                                total_amount = 0.3
                            else:
                                total_amount = format(total_amount + total_amount*0.029, '.2f')"""
                            total_amount = format(total_amount + max(0.30, total_amount*0.029), '.2f')
                            result = pp.generate_api_payment(amt = total_amount, description = transaction_code)
                            checkout_link = result
                            if type(checkout_link) is str:
                                # save entry
                                outs_trans = trans_data[outstanding_transactions_key]
                                if len(outs_trans) > max_outstanding_user_transactions:
                                    difference = len(outs_trans) - max_outstanding_user_transactions
                                    count = 0
                                    while count < difference:
                                        # you can do this better by checking the timestamp, and removing the oldest transaction entry 
                                        outs_trans.pop(0) 
                                        count += 1
                                outs_trans.append(new_transaction_entry)
                                # the following call works, but you are copying an entire list with 100 or more entries, just changing one entry, and then writing everything back. In this case you should just operate on the list directly, calling rmoveFromListAttribute() and addToListAttribute().
                                # however in the current implementation the call removeFromListAttribute() only works if the value to be removed is primitive, .. and then the first occurence will be removed. For more complex elements (another list, or an Object) you could implement a new function removeFromList...() which lets you remove by giving the index, instead of the value.
                                self.setAttribute(DataAccess.contentToInt(user_data[userid_key]), [transaction_data_key, outstanding_transactions_key], outs_trans, user_file_name)
                                self.setAttribute(DataAccess.contentToInt(user_data[userid_key]), [transaction_data_key, generated_transaction_code_key], default_no_value, user_file_name)
                                self.session_user_data = self.read_line_by_number(DataAccess.contentToInt(user_data[userid_key]), user_file_name)[json_content_key]

                                # set new entry to paypal_payments dictionary
                                try:
                                    parsed_url = urlparse(checkout_link)
                                    query_params = parse_qs(parsed_url.query)
                                    token_value = query_params.get('token', [''])[0]
                                    DataAccess.paypal_payment_token_mapping[token_value] = pp.current_access_token
                                    #print("token mapping:")
                                    #print(str(DataAccess.paypal_payment_token_mapping))
                                except:
                                    #print("AAAAHHHHH")
                                    #traceback.print_exc()
                                    pass

                                message = checkout_link
                                transaction_generated = True
                        else:
                            message = self.choose_message_by_language(
                                {
                                    english_index: "This is an empty payment. You have to at least transfer some money for one pass that is not yet fully acquired.",
                                    deutsch_index: "Leere Zahlen. Du musst zumindest f&uuml;r einen Pass etwas bezahlen.",
                                    italiano_index: "Pagamento vuoto. Devi pagare qualcosa per almeno un Pass."
                                }
                            )
                    except Exception as e:
                        traceback.print_exc()
                        message = self.choose_message_by_language(
                            {
                                english_index: "Provided payment data is erroneous.",
                                deutsch_index: "Bezahldaten sind fehlerhaft.",
                                italiano_index: "Dati di pagamento sono errati."
                            }
                        )
                else:
                    message = "This is an empty payment. You have to at least transfer some money for one pass."
                    message = self.choose_message_by_language(
                        {
                            english_index: "This is an empty payment. You have to at least transfer some money for one pass.",
                            deutsch_index: "Leere Zahlung. Du musst zumindest f&uuml;r einen Pass etwas bezahlen.",
                            italiano_index: "Pagamento vuoto. Devi pagare qualcosa per almeno un Pass."
                        }
                    )
                pass
            else:
                # client should always send a pass_data_key, even if there are just 0 passes
                pass
        except Exception as e:
            traceback.print_exc()
            print(f"Error while generating paypal transaction for user.\n {e}") # print such messages while also giving the current client id (session) .. so kannst du auch client-Verbindungen abbrechen wenn dus brauchst
        return {status_key: transaction_generated, message_key: message}

    def block_pass(self, block_data):
        # this function will feature (..features) a new mechnism. It's a lock mechanism tht works similarly to the manip_queue of the client thread (DataAccess instance)
        # The purpose is to only allow the execution of one client request at a time, per client. This means, if block_pass() is called, and then it is called again,
        # and the first call of block_pass() hasn't finished (returned) yet, the second call must not be processed. You can then decide if you still wanna remember/proces
        # the second/following request, or discard it.
        # Even though I will make sure that the client side waits for a response before sending another request,.. this mechanism can be used for all the function here
        # in DataAccess. I think this might be important i.o. to avoid data corruption within the activities of the same client (among clients is already ensured by the manip_queue).
        #
        # This mechanism should do for now, and, the way it's implemented, does in fact I think remove any potential racing conditions.
        # However, a more professional/elegant way to do it would be to rewrite the customShutil() function, maybe assign internal process ids (and a hold parameter would also
        # correspond to such an id), and this way maybe you wouldnt have to be one-by-one sequential, but could schedule incomming requests and execute them when the time is right.
        # Dann gibts ja auch noch die dialog_number, aber das wirst du schon alles hinkriegen wenn du dich damit beschaeftigst.
        #
        # Das was ich hier korrigiere, muss ich wahrscheinlich auch analog in unblock_pass korrigieren. 

        if self.process_lock:
            return {no_response_key: {}}
        else:
            pass_blocked = False
            self.process_lock = True
            # as of now, no other client can interfere with your (this client's) blocking hierarchy .. this means you dont have to hold the entire process, just the elementary file write operations, as usual 
            if passid_key in block_data:
                pass_id = block_data[passid_key]
                user_data = self.session_user_data
                try:
                    instance_data = self.read_line_by_number(DataAccess.contentToInt(pass_id), pass_file_name)[json_content_key]
                    print("Got qqqq")
                    if src_pass_key in instance_data:
                        # I know it's not a source pass
                        owner_data = self.read_line_by_number(DataAccess.contentToInt(instance_data[owner_key]), user_file_name)[json_content_key]
                        source_id = instance_data[src_pass_key]
                        print("Got ssss")
                        print(source_id)
                        print(str(user_data[passes_key]))
                        if DataAccess.contentToString(source_id) in user_data[passes_key]: # musste contentToString machen, weil source_id eon int typ ist
                            print("Got here")
                            # I know the user actually owns the source of the instance they want to block
                            passes_stack = [pass_id]
                            while len(passes_stack) > 0:
                                instance_id = passes_stack.pop(0)
                                try: # ich könnte auch einfach druchgehend einen hold=True setzen, auch für die read-Vorgänge .. pro Iteration in der Schleife, für die ganze Schleife (etwas lang?) .. study well what an interference could do  
                                    instance_data = self.read_line_by_number(DataAccess.contentToInt(instance_id), pass_file_name)[json_content_key]
                                    print('instance: '+instance_id)
                                    print(str(instance_data))
                                    if src_pass_key in instance_data: # like this, source passes are exempt from blockage .. Begründung: es soll einfach sein einen Pass zu kreieren (aber etwas restriktiver sein (wenn auch trotzdem noch einfach) einen zu erhalten) .. you can change this in the future if you want to.
                                        source_data = self.read_line_by_number(DataAccess.contentToInt(instance_data[src_pass_key]), pass_file_name)[json_content_key]
                                        print("belongs to source: " + source_data[title_key])
                                        blockage_state = False
                                        if src_block_key in instance_data:
                                            blockage_state = instance_data[src_block_key]
                                        if instance_id == pass_id:
                                            self.addAttribute(DataAccess.contentToInt(instance_id), [src_block_key], True, pass_file_name)
                                        if pre_requ_block_key in instance_data:
                                            blockage_state = blockage_state or instance_data[pre_requ_block_key]
                                        if not instance_id == pass_id:
                                            self.setAttribute(DataAccess.contentToInt(instance_id), [pre_requ_block_key], True, pass_file_name)
                                            print('Setting pre requ block on:')
                                            print(source_data[title_key])
                                        if not blockage_state:
                                            print("wasnt not blocked")
                                            if pre_req_of_key in source_data:
                                                print("source has pre_req_of_key")
                                                for pre_req_of_source_id in source_data[pre_req_of_key]: # data has been manipulated in the meantime? pass deleted z.B. ? .. ich glaube, dass das zunächst von dem inneren try-except-Block berücksichtigt wird 
                                                    for owner_instance_id in owner_data[passes_key]:
                                                        owner_instance_id_data = self.read_line_by_number(DataAccess.contentToInt(owner_instance_id), pass_file_name)[json_content_key]
                                                        if src_pass_key in owner_instance_id_data:
                                                            print(owner_data[username_key] + " owns instance of " + str(owner_instance_id_data[src_pass_key]))
                                                            if pre_req_of_source_id == owner_instance_id_data[src_pass_key]:
                                                                passes_stack.append(owner_instance_id)
                                except Exception as e:
                                    traceback.print_exc()
                                    print(f"Block pass: Error during hierarchy tracing of pre-requisite-of pass.\n {e}")
                    pass_blocked = True
                except Exception as e:
                    traceback.print_exc()
                    print(f"Error while attempting to block pass.\n {e}")
            self.process_lock = False
            return {status_key: pass_blocked}

    def unblock_pass(self, unblock_data):
        # wenn pass bezahlt ist, soll er nicht mehr als outstanding angezeigt werden, und der source_block muss auf False gesetzt werden. Dafür könnte ich ja gleich diese Funktion verwenden. 
        # Pässe sollten aber theoretisch auch wider in die outstanding-Liste gesetzt werden köönen (zB bei monatl./regelmässigen Bezahlungen) .. dann trotzdem noch nicht blocken, weil default ist immer unblocked, um Benutzung zu ermöglichen 

        if self.process_lock:
            return {no_response_key: {}}
        else:
            pass_unblocked = False
            self.process_lock = True
            # as of now, no other client can interfere with your (this client's) blocking hierarchy .. this means you dont have to hold the entire process, just the elementary file write operations, as usual 
            if passid_key in unblock_data:
                pass_id = unblock_data[passid_key]
                user_data = self.session_user_data
                try:
                    instance_data = self.read_line_by_number(DataAccess.contentToInt(pass_id), pass_file_name)[json_content_key]
                    if src_pass_key in instance_data:
                        # I know it's not a source pass
                        owner_data = self.read_line_by_number(DataAccess.contentToInt(instance_data[owner_key]), user_file_name)[json_content_key]
                        source_id = instance_data[src_pass_key]
                        if source_id in user_data[passes_key]:
                            # I know the user actually owns the source of the instance they want to block
                            passes_stack = [pass_id]
                            while len(passes_stack) > 0:
                                instance_id = passes_stack.pop(0)
                                try: # ich könnte auch einfach druchgehend einen hold=True setzen, auch für die read-Vorgänge .. pro Iteration in der Schleife, für die ganze Schleife (etwas lang?) .. study well what an interference could do  
                                    instance_data = self.read_line_by_number(DataAccess.contentToInt(instance_id), pass_file_name)[json_content_key]
                                    source_data = None
                                    if src_pass_key in instance_data:
                                        source_data = self.read_line_by_number(DataAccess.contentToInt(instance_data[src_pass_key]), pass_file_name)[json_content_key]
                                    else:
                                        source_data = instance_data
                                    blockage_state = False 
                                    if src_block_key not in instance_data:
                                        instance_data[src_block_key] = False
                                    if pre_requ_block_key not in instance_data:
                                        instance_data[pre_requ_block_key] = False
                                    if instance_id == pass_id:
                                        blockage_state = instance_data[src_block_key] and not instance_data[pre_requ_block_key]
                                        if instance_data[src_block_key]:
                                            self.addAttribute(DataAccess.contentToInt(instance_id), [src_block_key], False, pass_file_name)
                                    else:
                                        blockage_state = instance_data[pre_requ_block_key] and not instance_data[src_block_key]
                                        if instance_data[pre_requ_block_key]:
                                            self.addAttribute(DataAccess.contentToInt(instance_id), [pre_requ_block_key], False, pass_file_name)
                                    if blockage_state:
                                        if pre_req_of_key in source_data:
                                            for pre_req_of_source_id in source_data[pre_req_of_key]: # data has been manipulated in the meantime? pass deleted z.B. ? .. ich glaube, dass das zunächst von dem inneren try-except-Block berücksichtigt wird 
                                                for owner_instance_id in owner_data[passes_key]:
                                                    owner_instance_id_data = self.read_line_by_number(DataAccess.contentToInt(owner_instance_id), pass_file_name)[json_content_key]
                                                    owner_source_id = None
                                                    owner_instance_is_source = False
                                                    if src_pass_key in owner_instance_id_data:
                                                        owner_source_id = owner_instance_id_data[src_pass_key]
                                                    else:
                                                        owner_instance_is_source = True
                                                        owner_source_id = owner_instance_id
                                                    if pre_req_of_source_id == owner_source_id:
                                                        if owner_instance_is_source:
                                                            passes_stack.append(owner_instance_id)
                                                        else:
                                                            if pre_req_key not in owner_instance_id_data:
                                                                self.addAttribute(DataAccess.contentToInt(owner_instance_id), [pre_req_key], [], pass_file_name)
                                                                passes_stack.append(owner_instance_id)
                                                            else:
                                                                instance_is_free = True
                                                                for owner_instance_pre_req_source_id in owner_instance_id_data[pre_req_key]:
                                                                    for owner_instance_id_2 in owner_data[passes_key]:
                                                                        owner_instance_id_2_data = self.read_line_by_number(DataAccess.contentToInt(owner_instance_id_2), pass_file_name)[json_content_key]
                                                                        owner_source_id_2 = None
                                                                        if src_pass_key in owner_instance_id_2_data:
                                                                            owner_source_id_2 = owner_instance_id_2_data[src_pass_key]
                                                                        else:
                                                                            owner_source_id_2 = owner_instance_id_2
                                                                        if owner_source_id_2 == owner_instance_pre_req_source_id:
                                                                            if src_block_key not in owner_instance_id_2_data:
                                                                                owner_instance_id_2_data[src_block_key] = False
                                                                                self.addAttribute(DataAccess.contentToInt(owner_instance_id_2), [src_block_key], False, pass_file_name)
                                                                            if pre_requ_block_key not in owner_instance_id_2_data:
                                                                                owner_instance_id_2_data[pre_requ_block_key] = False
                                                                                self.addAttribute(DataAccess.contentToInt(owner_instance_id_2), [pre_requ_block_key], False, pass_file_name)
                                                                            if owner_instance_id_2_data[src_block_key] or owner_instance_id_2_data[pre_requ_block_key]:
                                                                                instance_is_free = False
                                                                                # break, hard break (maybe even multiple breaks) here 
                                                                            owner_instance_id_2_data
                                                                            # can theoretically break here
                                                                        # can also break here 
                                                                if instance_is_free:
                                                                    passes_stack.append(owner_instance_id)
                                                        # theoretically you can do a break here
                                except Exception as e:
                                    traceback.print_exc()
                                    print(f"Unblock pass: Error during hierarchy tracing of pre-requisite-of pass and check of pre-requisite passes.\n {e}")
                    pass_unblocked = True
                except Exception as e:
                    traceback.print_exc()
                    print(f"Error while attempting to unblock pass.\n {e}")
            self.process_lock = False
            return {status_key: pass_unblocked}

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
                isBlocked = False # maybe you are being tolerant here. But maybe in the future you want to start with isBlocked = True 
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
                    if src_block_key in pdata and pre_requ_block_key in pdata:
                        isBlocked = pdata[src_block_key] or pdata[pre_requ_block_key]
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
                                if src_block_key in pdata and pre_requ_block_key in pdata:
                                    isBlocked = pdata[src_block_key] or pdata[pre_requ_block_key]
                                break
                        # no else, because then it means it is a source pass, and that means the user sohuld own it, as they are ga
                        if acquired:
                            break
                        
                # if so, generate code
                if acquired and not isBlocked:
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
                    message = "This pass is currently blocked, or you don't own this pass."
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

    # should I turn everything to lowercase? should I implement that? 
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
                    user_entry = {
                        username_key: new_username,
                        email_key: new_email,
                        password_key: password,
                        language_preference_key: 2, # deutsch
                        iban_key: "",
                        passes_key: [],
                        userid_key: str(new_id),
                        outstanding_key: [],
                        transaction_data_key: {
                            generated_transaction_code_key: "000000"+str(new_id),
                            outstanding_transactions_key: []
                        }
                    }
                    self.add_line(new_id, user_entry, user_file_name)
                    self.session_user_data = user_entry
                    
                    registration = True
                    message = "Registration succeeded."
                    message = self.choose_message_by_language(
                        {
                            english_index: "Registration succeeded.",
                            deutsch_index: "Registrierung erfolgreich.",
                            italiano_index: "Ti sei registrato!."
                        }
                    )
                    
            except Exception as e:
                print("Exception during credentials verification.")
                print(e)

        #print("Registration: " + str({status_key: registration, message_key: message}))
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
                    # field = field[i] <-- wrong
                    field = field[index_path[i]]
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
        self.editAttribute(target_number, index_path, attribute_value, filename, hold = hold)

    def setAttribute(self, target_number, index_path, attribute_value, filename, hold = False): # set and add are as of now the same. add creates or overwrites the attribute 
        self.editAttribute(target_number, index_path, attribute_value, filename, hold = hold)

    def addToListAttribute(self, target_number, index_path, attribute_value, filename, hold = False):
        self.editAttribute(target_number, index_path, attribute_value, filename, isList = True, hold = hold)

    def removeAttribute(self, target_number, index_path, attribute_value, filename, hold = False):
        self.editAttribute(target_number, index_path, attribute_value, filename, remove = True, hold = hold)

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
