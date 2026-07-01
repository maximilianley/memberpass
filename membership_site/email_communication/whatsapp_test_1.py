import pywhatkit

# Variables
phone_numer = '+5521983954527'
group_id = ''
message = 'Wiederherstellungscode:\n\n56978456'
time_hour = 19
time_minute = 50
waiting_time_to_send = 15 # seconds
close_tab = False
waiting_time_to_close = 2 # seconds

mode = "contact"

'''
if mode == "contact":
    # Send a WhastApp message to an specific contact
    pywhatkit.sendwhatmsg(phone_numer, message, time_hour, time_minute, waiting_time_to_send, close_tab, waiting_time_to_close)
elif mode == "group":
    # Send a WhastApp message to an specific group
    pywhatkit.sendwhatmsg_to_group(group_id, message, time_hour, time_minute, waiting_time_to_send, close_tab, waiting_time_to_close)
else:
    print("Error code: 97654")
    print("Error Message: Please select a mode to send your message.")
'''


pywhatkit.mail.send_mail("maximilianthomasley@gmail.com", "georghager8", "GGGDDD", "mava fanculo", "maximilianthomasley@gmail.com")
print("ha funzionato")

# vajw japm ffhy dcwi
