import unittest
from unittest.mock import patch, MagicMock
import sys
import os
import tempfile

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cold_mailer.db.models import UserProfile, Application, init_db, get_user_profile, save_user_profile, add_application

class TestModels(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        # Use a temporary database for testing
        self.test_db_path = os.path.join(tempfile.gettempdir(), "test_portfolio.db")
        self.test_db_url = f"sqlite:///{self.test_db_path}"
    
    def tearDown(self):
        """Clean up after each test method."""
        # Remove test database file
        if os.path.exists(self.test_db_path):
            os.remove(self.test_db_path)
    
    @patch('cold_mailer.db.models.settings')
    def test_init_db_success(self, mock_settings):
        """Test successful database initialization."""
        mock_settings.SQLITE_DB_URL = self.test_db_url
        
        # This should not raise an exception
        init_db()
        
        # Verify database file was created
        self.assertTrue(os.path.exists(self.test_db_path))
    
    @patch('cold_mailer.db.models.settings')
    def test_save_and_get_user_profile(self, mock_settings):
        """Test saving and retrieving user profile."""
        mock_settings.SQLITE_DB_URL = self.test_db_url
        
        # Initialize database
        init_db()
        
        # Test saving a new profile
        profile = save_user_profile(
            name="Test User",
            email="test@example.com",
            experience="Software Engineer",
            skills="Python, SQL"
        )
        
        # Verify profile was saved
        self.assertIsNotNone(profile)
        
        # Test retrieving the profile
        retrieved_profile = get_user_profile()
        self.assertIsNotNone(retrieved_profile)
        
        # Test updating the profile
        updated_profile = save_user_profile(
            name="Updated User",
            email="test@example.com",  # Same email
            experience="Senior Software Engineer",
            skills="Python, SQL, JavaScript"
        )
        
        # Verify profile was updated
        self.assertIsNotNone(updated_profile)
    
    @patch('cold_mailer.db.models.settings')
    def test_add_application(self, mock_settings):
        """Test adding an application."""
        mock_settings.SQLITE_DB_URL = self.test_db_url
        
        # Initialize database
        init_db()
        
        # First create a user profile
        profile = save_user_profile(
            name="Test User",
            email="test@example.com",
            experience="Software Engineer",
            skills="Python, SQL"
        )
        
        # Verify profile was created
        self.assertIsNotNone(profile)
        if profile is None:
            self.fail("Failed to create user profile")
            return
        
        # Test adding an application
        application = add_application(
            user_id=int(1),  # Convert to int to satisfy type checker
            job_url="https://example.com/job",
            company="Test Company",
            role="Software Engineer",
            recipient_email="recruiter@example.com",
            email_content="Test email content",
            status="Sent"
        )
        
        # Verify application was added
        self.assertIsNotNone(application)

if __name__ == '__main__':
    unittest.main()