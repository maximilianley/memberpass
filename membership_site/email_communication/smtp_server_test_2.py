import asyncore
from smtpd import SMTPServer
import smtplib
from email.mime.text import MIMEText

class MySMTPServer(SMTPServer):
    def process_message(self, peer, mailfrom, rcpttos, data, **kwargs):
        print(f"Received message from {mailfrom} to {rcpttos}")

        # Try delivering the message to Gmail without logging in
        try:
            from_email = mailfrom
            to_email = rcpttos[0]  # Assuming only one recipient for simplicity

            # Convert bytes to string
            if isinstance(data, bytes):
                data = data.decode('utf-8')

            msg = MIMEText(data)
            msg['Subject'] = 'Test Email'
            msg['From'] = from_email
            msg['To'] = to_email

            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()
                server.sendmail(from_email, to_email, msg.as_string())

            print(f"Message delivered to {to_email}")
        except Exception as e:
            print(f"Failed to deliver message: {str(e)}")

def run_server():
    smtp_server = MySMTPServer(('127.0.0.1', 1025), None)
    print("SMTP server running on 127.0.0.1:1025")
    try:
        asyncore.loop()
    except KeyboardInterrupt:
        smtp_server.close()

if __name__ == "__main__":
    run_server()
