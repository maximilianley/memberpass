import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Email configuration
sender_email = "maximilianthomasley@gmail.com"
receiver_email = "krassermaxi@yahoo.com"
subject = "email di test. vediamo"
#body = "Sciao, sono Alessandro Borghese, e osci sciudicero il tuo $%#&!"
body = "trallali trallala ding ding dong" # trala hupsasa

# Set up the MIMEText and MIMEMultipart objects
message = MIMEMultipart()
message["From"] = sender_email
message["To"] = receiver_email
message["Subject"] = subject
message.attach(MIMEText(body, "plain"))

# Set up the SMTP server
smtp_server = "smtp.gmail.com"
smtp_port = 587
smtp_username = "maximilianthomasley@gmail.com"
smtp_password = "vajw japm ffhy dcwi" # application password

# Connect to the SMTP server and send the email
try:
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(smtp_username, smtp_password)
        server.sendmail(sender_email, receiver_email, message.as_string())
    print("Email sent successfully!")
except Exception as e:
    print(f"Error: {e}")

#  Taiyo (Sun) by Ian Post
