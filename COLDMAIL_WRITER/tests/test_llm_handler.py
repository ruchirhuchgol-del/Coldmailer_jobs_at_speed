import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cold_mailer.core.llm_handler import LLMHandler

class TestLLMHandler(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        pass
    
    @patch('cold_mailer.core.llm_handler.settings')
    def test_init_missing_api_key(self, mock_settings):
        """Test LLMHandler initialization with missing API key."""
        mock_settings.GROQ_API_KEY = ""
        
        with self.assertRaises(ValueError) as context:
            LLMHandler()
        
        self.assertIn("GROQ_API_KEY not found", str(context.exception))
    
    @patch('cold_mailer.core.llm_handler.settings')
    @patch('cold_mailer.core.llm_handler.ChatGroq')
    def test_init_success(self, mock_chat_groq, mock_settings):
        """Test successful LLMHandler initialization."""
        mock_settings.GROQ_API_KEY = "test_api_key"
        mock_llm_instance = MagicMock()
        mock_chat_groq.return_value = mock_llm_instance
        
        # This should not raise an exception
        handler = LLMHandler()
        
        # Verify ChatGroq was called with correct parameters
        mock_chat_groq.assert_called_once_with(
            temperature=0,
            groq_api_key="test_api_key",
            model_name="llama-3.1-70b-versatile"
        )
        
        self.assertIsInstance(handler, LLMHandler)
    
    @patch('cold_mailer.core.llm_handler.settings')
    @patch('cold_mailer.core.llm_handler.ChatGroq')
    @patch('cold_mailer.core.llm_handler.WebBaseLoader')
    @patch('cold_mailer.core.llm_handler.JsonOutputParser')
    def test_extract_job_details_success(self, mock_json_parser, mock_web_loader, mock_chat_groq, mock_settings):
        """Test successful job details extraction."""
        mock_settings.GROQ_API_KEY = "test_api_key"
        
        # Mock the LLM chain
        mock_llm_instance = MagicMock()
        mock_chat_groq.return_value = mock_llm_instance
        
        # Mock the web loader
        mock_loader_instance = MagicMock()
        mock_document = MagicMock()
        mock_document.page_content = "Sample job content"
        mock_loader_instance.load.return_value = [mock_document]
        mock_web_loader.return_value = mock_loader_instance
        
        # Mock the parser
        mock_parser_instance = MagicMock()
        mock_parser_instance.invoke.return_value = {
            'role': 'Software Engineer',
            'experience': '3-5 years',
            'skills': 'Python, SQL',
            'description': 'Great opportunity'
        }
        mock_json_parser.return_value = mock_parser_instance
        
        # Create handler and test
        handler = LLMHandler()
        result = handler.extract_job_details("https://example.com/job")
        
        # Verify results
        self.assertIsNotNone(result)
        if result is not None:
            self.assertEqual(result['role'], 'Software Engineer')
            self.assertEqual(result['url'], 'https://example.com/job')
    
    @patch('cold_mailer.core.llm_handler.settings')
    @patch('cold_mailer.core.llm_handler.ChatGroq')
    @patch('cold_mailer.core.llm_handler.WebBaseLoader')
    def test_extract_job_details_empty_content(self, mock_web_loader, mock_chat_groq, mock_settings):
        """Test job details extraction with empty content."""
        mock_settings.GROQ_API_KEY = "test_api_key"
        
        # Mock the LLM
        mock_llm_instance = MagicMock()
        mock_chat_groq.return_value = mock_llm_instance
        
        # Mock the web loader with empty content
        mock_loader_instance = MagicMock()
        mock_loader_instance.load.return_value = []
        mock_web_loader.return_value = mock_loader_instance
        
        # Create handler and test
        handler = LLMHandler()
        result = handler.extract_job_details("https://example.com/job")
        
        # Should return None for empty content
        self.assertIsNone(result)

if __name__ == '__main__':
    unittest.main()