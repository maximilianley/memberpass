import sys
#sys.path.append('C:\Users\dietm\AppData\Roaming\Python\Python37\site-packages')
sys.path.append('C:\\Users\\dietm\\AppData\\Roaming\\Python\\Python37\\site-packages')
#sys.path.append('C:\Program Files (x86)\Microsoft Visual Studio\Shared\Python37_64\Lib\qrcode-7.4.2')
import qrcode
#import qrcode-7.4.2

image_path = 'C:\\Users\\dietm\\Documents\\win11_elitebook_files\\ideen\\membership_site\\backend\\qrcodes\\'
image_name = 'qrtest2.png'
sys.path.append(image_path)

data = "576033"
qr = qrcode.QRCode(version = 1,
                   box_size = 40,
                   border = 5)
qr.add_data(data)
qr.make(fit=True)
qrimage = qr.make_image(fill_color = '#000',
                    back_color = '#fff')
qrimage.save(image_path + image_name)

print("Finito")

# color combis: (#43b, #c93), 

# tipi farina pizza
# https://www.youtube.com/watch?v=bto0dz2--kE    -    dragonball raccontato male
# PlayStation All-Stars Battle Royale
