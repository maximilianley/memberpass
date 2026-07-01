import os
import sys
import base64
# sys.path.append('C:\\Users\\dietm\\AppData\\Roaming\\Python\\Python37\\site-packages')

import qrcode

image_format = 'png' # auch wenn ich für die pass imgs auf jpeg umgeshiftet bin, lass ich das pngnoch für die qrbilder 
image_path = 'C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\qrcodes\\qr_code_images_1\\'

def getImagePathByName(name):
    return image_path + name + '.' + image_format

def generate_image(name, data):
    generated = False
    if (type(name) is not str) and (type(code) is not str):
        raise Exception("The provided parameters \'name\' and \'data\' must be strings.")
    qr = qrcode.QRCode(
        version = 1,
        box_size = 40,
        border = 5
    )

    qr.add_data(data)
    qr.make(fit=True)
    qrimage = qr.make_image(
        fill_color = '#000',
        back_color = '#fff'
    )

    qrimage.save(getImagePathByName(name))
    generated = True

    return generated

def getImageDataBase64(name):
    base64_string = "NO BASE64 DATA"
    try:
        with open(getImagePathByName(name), "rb") as image_file:
            image_data = image_file.read()
            base64_string = base64.b64encode(image_data).decode("utf-8")
    except Exception as e:
        1
    return base64_string

def delete_image(name):
    image_location = getImagePathByName(name) # path
    if os.path.exists(image_location):
        os.remove(image_location)
    
