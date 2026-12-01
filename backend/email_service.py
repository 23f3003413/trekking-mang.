
import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


def send_email(
    to_email,
    subject,
    body,
    html_body=None,
    attachment_content=None,
    attachment_name=None
):

    smtp_server = os.environ.get("SMTP_SERVER")
    smtp_port = int(os.environ.get("SMTP_PORT", 587))
    smtp_email = os.environ.get("SMTP_EMAIL")
    smtp_password = os.environ.get("SMTP_PASSWORD")

    if not all([smtp_server, smtp_email, smtp_password]):
        raise ValueError("Email configuration is missing")

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = smtp_email
    message["To"] = to_email

    message.set_content(body)

    if html_body:
        message.add_alternative(html_body, subtype="html")

    if attachment_content and attachment_name:
        message.add_attachment(
            attachment_content.encode("utf-8"),
            maintype="text",
            subtype="csv",
            filename=attachment_name
        )

    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(smtp_email, smtp_password)
        server.send_message(message)

    return True
