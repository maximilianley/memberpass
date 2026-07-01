import smtplib
from email.mime.text import MIMEText

def send_email():
    from_email = 'kacka@durchfall.com'
    to_email = 'maximilianthomasley@gmail.com'

    msg = MIMEText("Master Yoda. Il migliore.")
    msg['Subject'] = 'email da yoda'
    msg['From'] = from_email
    msg['To'] = to_email

    with smtplib.SMTP('127.0.0.1', 1025) as server:
        server.sendmail(from_email, [to_email], msg.as_string())

if __name__ == "__main__":
    send_email()
