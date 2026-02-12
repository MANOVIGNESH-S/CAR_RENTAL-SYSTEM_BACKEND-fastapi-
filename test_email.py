import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Gmail SMTP settings
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = ""   # full Gmail address
SMTP_PASSWORD = ""        # 16-character App Password
SMTP_FROM = ""

# Recipient
TO_EMAIL = "manoat7575@gmail.com"

def send_email():
    subject = " Gmail SMTP Test (Python)"
    body = "Hello!\n\nThis is a test email sent using Gmail SMTP with an App Password.\n\n— WheelzOn System"

    # Create email message
    msg = MIMEMultipart()
    msg["From"] = SMTP_FROM
    msg["To"] = TO_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        print("Connecting to SMTP server...")
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()  # Secure connection
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
            print(f"Email sent successfully to {TO_EMAIL}")
    except smtplib.SMTPAuthenticationError as e:
        print("Authentication failed: check your App Password or Gmail address")
        print("Error details:", e)
    except Exception as e:
        print("Error sending email:", e)

if __name__ == "__main__":
    send_email()
