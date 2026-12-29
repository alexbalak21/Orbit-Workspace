import smtplib
from email.message import EmailMessage
from flask import current_app

class MailService:
    @staticmethod
    def send(to, subject, link):
        c = current_app.config
        if c["SMTP_HOST"]:
            msg = EmailMessage(); msg["From"], msg["To"], msg["Subject"] = c["MAIL_FROM"], to, subject; msg.set_content(link)
            try:
                with smtplib.SMTP(c["SMTP_HOST"], c["SMTP_PORT"], timeout=10) as s:
                    s.starttls()
                    if c["SMTP_USER"]: s.login(c["SMTP_USER"], c["SMTP_PASSWORD"])
                    s.send_message(msg)
            except (OSError, smtplib.SMTPException): current_app.logger.exception("Email failed")
        elif c["APP_ENV"] == "development":
            current_app.logger.warning("%s for %s: %s", subject, to, link)
        else:
            current_app.logger.error("Email is not configured; nothing was sent.")
