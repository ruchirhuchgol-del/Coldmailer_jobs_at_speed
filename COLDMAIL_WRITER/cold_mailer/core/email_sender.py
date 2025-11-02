import smtplib
import logging
import html
import re
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

from cold_mailer.utils.config import settings
from cold_mailer.utils.logger import setup_logger, log_exception

logger = setup_logger(__name__)

def sanitize_email_content(content: str) -> str:
    """
    Sanitize email content to prevent injection attacks.
    
    Args:
        content: Email content to sanitize
        
    Returns:
        Sanitized content
    """
    if not content:
        return ""
    
    # Remove any HTML tags (we're sending plain text)
    content = html.escape(content)
    
    # Remove any potentially dangerous characters
    content = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', content)
    
    # Limit length to prevent abuse
    return content[:100000]  # Limit to 100k characters

def validate_email_address(email: str) -> bool:
    """
    Validate email address format.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if email is valid, False otherwise
    """
    if not email:
        return False
        
    # Basic email validation regex
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

class EmailSender:
    """
    Handles sending emails via SMTP.

    This class is configured to use Gmail's SMTP server and requires
    an App Password for authentication.
    """

    def __init__(self):
        """Initializes the email sender with configuration settings."""
        self.sender_email = settings.SENDER_EMAIL
        self.sender_password = settings.SENDER_PASSWORD
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587

        if not all([self.sender_email, self.sender_password]):
            error_msg = "SENDER_EMAIL and SENDER_PASSWORD must be configured in .env file."
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.info("EmailSender initialized successfully.")

    def send_email(self, recipient_email: str, subject: str, body: str) -> bool:
        """
        Composes and sends an email.

        Args:
            recipient_email: The email address of the recipient.
            subject: The subject line of the email.
            body: The HTML or plain text body of the email.

        Returns:
            True if the email was sent successfully, False otherwise.
        """
        # Validate inputs
        if not validate_email_address(recipient_email):
            logger.error(f"Invalid recipient email address: {recipient_email}")
            return False
            
        if not validate_email_address(self.sender_email):
            logger.error(f"Invalid sender email address: {self.sender_email}")
            return False
            
        if not subject.strip():
            logger.error("Email subject cannot be empty")
            return False

        # Sanitize content
        sanitized_subject = sanitize_email_content(subject)
        sanitized_body = sanitize_email_content(body)

        logger.info(f"Attempting to send email to {recipient_email}")
        message = MIMEMultipart()
        message["From"] = self.sender_email
        message["To"] = recipient_email
        message["Subject"] = sanitized_subject

        # We assume the body is plain text for now, but could be HTML
        message.attach(MIMEText(sanitized_body, "plain"))

        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()  # Secure the connection
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, recipient_email, message.as_string())
            
            logger.info(f"Email successfully sent to {recipient_email}")
            return True
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"SMTP authentication failed for {recipient_email}. Check your email and password.")
            log_exception(logger, e, "SMTP authentication error")
            return False
        except smtplib.SMTPConnectError as e:
            logger.error(f"Failed to connect to the SMTP server when sending to {recipient_email}.")
            log_exception(logger, e, "SMTP connection error")
            return False
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error occurred when sending email to {recipient_email}.")
            log_exception(logger, e, "SMTP error")
            return False
        except Exception as e:
            logger.error(f"An unexpected error occurred while sending email to {recipient_email}.")
            log_exception(logger, e, "Unexpected error in email sending")
            return False