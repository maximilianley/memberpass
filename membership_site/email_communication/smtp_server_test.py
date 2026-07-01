import asyncore
from smtpd import SMTPServer

class MySMTPServer(SMTPServer):
    def process_message(self, peer, mailfrom, rcpttos, data, **kwargs):
        print(f"Received message from {mailfrom} to {rcpttos}")

def run_server():
    smtp_server = MySMTPServer(('127.0.0.1', 1025), None)
    print("SMTP server running on 127.0.0.1:1025")
    try:
        asyncore.loop()
    except KeyboardInterrupt:
        smtp_server.close()

if __name__ == "__main__":
    run_server()
