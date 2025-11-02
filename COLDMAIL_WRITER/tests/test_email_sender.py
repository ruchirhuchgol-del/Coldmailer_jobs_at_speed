import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cold_mailer.core.email_sender import EmailSender
import smtplib

class TestEmailSender(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        pass
    
    @patch('cold_mailer.core.email_sender.settings')
    def test_init_missing_credentials(self, mock_settings):
        """Test EmailSender initialization with missing credentials."""
        mock_settings.SENDER_EMAIL = ""
        mock_settings.SENDER_PASSWORD = ""
        
        with self.assertRaises(ValueError) as context:
            EmailSender()
        
        self.assertIn("SENDER_EMAIL and SENDER_PASSWORD", str(context.exception))
    
    @patch('cold_mailer.core.email_sender.settings')
    def test_init_success(self, mock_settings):
        """Test successful EmailSender initialization."""
        mock_settings.SENDER_EMAIL = "test@example.com"
        mock_settings.SENDER_PASSWORD = "test_password"
        
        # This should not raise an exception
        sender = EmailSender()
        
        self.assertIsInstance(sender, EmailSender)
        self.assertEqual(sender.sender_email, "test@example.com")
        self.assertEqual(sender.sender_password, "test_password")
        self.assertEqual(sender.smtp_server, "smtp.gmail.com")
        self.assertEqual(sender.smtp_port, 587)
    
    @patch('cold_mailer.core.email_sender.settings')
    @patch('cold_mailer.core.email_sender.smtplib.SMTP')
    def test_send_email_success(self, mock_smtp, mock_settings):
        """Test successful email sending."""
        mock_settings.SENDER_EMAIL = "test@example.com"
        mock_settings.SENDER_PASSWORD = "test_password"
        
        # Mock the SMTP connection
        mock_smtp_instance = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_smtp_instance
        
        # Create sender and test
        sender = EmailSender()
        result = sender.send_email(
            recipient_email="recipient@example.com",
            subject="Test Subject",
            body="Test Body"
        )
        
        # Verify results
        self.assertTrue(result)
        
        # Verify SMTP methods were called
        mock_smtp_instance.starttls.assert_called_once()
        mock_smtp_instance.login.assert_called_once_with("test@example.com", "test_password")
        mock_smtp_instance.sendmail.assert_called_once()
    
    @patch('cold_mailer.core.email_sender.settings')
    @patch('cold_mailer.core.email_sender.smtplib.SMTP')
    def test_send_email_auth_failure(self, mock_smtp, mock_settings):
        """Test email sending with authentication failure."""
        mock_settings.SENDER_EMAIL = "test@example.com"
        mock_settings.SENDER_PASSWORD = "wrong_password"
        
        # Mock the SMTP connection to raise authentication error
        mock_smtp_instance = MagicMock()
        mock_smtp_instance.login.side_effect = smtplib.SMTPAuthenticationError(535, b"Authentication failed")
        mock_smtp.return_value.__enter__.return_value = mock_smtp_instance
        
        # Create sender and test
        sender = EmailSender()
        result = sender.send_email(
            recipient_email="recipient@example.com",
            subject="Test Subject",
            body="Test Body"
        )
        
        # Should return False on authentication failure
        self.assertFalse(result)
    
    @patch('cold_mailer.core.email_sender.settings')
    @patch('cold_mailer.core.email_sender.smtplib.SMTP')
    def test_send_email_connection_failure(self, mock_smtp, mock_settings):
        """Test email sending with connection failure."""
        mock_settings.SENDER_EMAIL = "test@example.com"
        mock_settings.SENDER_PASSWORD = "test_password"
        
        # Mock the SMTP connection to raise connection error
        mock_smtp_instance = MagicMock()
        mock_smtp_instance.starttls.side_effect = smtplib.SMTPConnectError(421, b"Service not available")
        mock_smtp.return_value.__enter__.return_value = mock_smtp_instance
        
        # Create sender and test
        sender = EmailSender()
        result = sender.send_email(
            recipient_email="recipient@example.com",
            subject="Test Subject",
            body="Test Body"
        )
        
        # Should return False on connection failure
        self.assertFalse(result)

if __name__ == '__main__':
    unittest.main()