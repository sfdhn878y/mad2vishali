
import os
import ssl
import smtplib

from email.message import EmailMessage
from email.utils import formataddr


def send_email(recipient, subject, body, html_body=None):

    smtp_host = os.environ.get(
        'SMTP_HOST', 'smtp.gmail.com'
    )

    smtp_port = int(
        os.environ.get('SMTP_PORT', '587')
    )

    smtp_email = os.environ.get('SMTP_EMAIL', '').strip()

    smtp_password = os.environ.get(
        'SMTP_PASSWORD', ''
    ).replace(' ', '')

    sender_name = os.environ.get(
        'SMTP_SENDER_NAME',
        'GradeX Examination Portal'
    )

    if not smtp_email or not smtp_password:

        raise RuntimeError(
            'SMTP credentials are not configured.'
        )

    if not isinstance(recipient, str) or not recipient.strip():

        raise ValueError(
            'Recipient email address is required.'
        )

    if not isinstance(subject, str) or not subject.strip():

        raise ValueError(
            'Email subject is required.'
        )

    message = EmailMessage()

    message['From'] = formataddr(
        (sender_name, smtp_email)
    )

    message['To'] = recipient.strip()

    message['Subject'] = subject.strip()

    message.set_content(body)

    if html_body is not None:

        message.add_alternative(
            html_body,
            subtype='html'
        )

    context = ssl.create_default_context()

    with smtplib.SMTP(
        smtp_host,
        smtp_port,
        timeout=30
    ) as server:

        server.ehlo()

        server.starttls(context=context)

        server.ehlo()

        server.login(
            smtp_email,
            smtp_password
        )

        server.send_message(message)

    return True
