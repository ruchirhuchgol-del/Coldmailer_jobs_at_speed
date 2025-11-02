# cold_mailer/db/vector_store.py

import logging
import html
import re
from typing import List, Dict, Optional
from urllib.parse import urlparse

from cold_mailer.utils.logger import setup_logger, log_exception
from cold_mailer.utils.config import settings

logger = setup_logger(__name__)

# Try to import ChromaDB and sentence_transformers, but handle import errors gracefully
CHROMA_AVAILABLE = False
try:
    import chromadb
    from chromadb.utils import embedding_functions
    CHROMA_AVAILABLE = True
except ImportError as e:
    logging.warning(f"ChromaDB components not available: {e}")

def sanitize_text(text: str) -> str:
    """
    Sanitize text to prevent injection attacks.
    
    Args:
        text: Input text to sanitize
        
    Returns:
        Sanitized text
    """
    if not text:
        return ""
    
    # Remove any HTML tags
    text = html.escape(text)
    
    # Remove any potentially dangerous characters
    text = re.sub(r'[<>"\']', '', text)
    
    # Limit length to prevent abuse
    return text[:10000]  # Limit to 10k characters

def validate_url(url: str) -> bool:
    """
    Validate URL format and ensure it's safe to use.
    
    Args:
        url: URL to validate
        
    Returns:
        True if URL is valid, False otherwise
    """
    if not url:
        return False
        
    try:
        result = urlparse(url)
        # Check if it's a valid HTTP/HTTPS URL
        return all([result.scheme in ['http', 'https'], result.netloc])
    except Exception:
        return False

class PortfolioVectorStore:
    """
    Manages the ChromaDB vector store for portfolio items.

    This class handles the initialization of the vector database, adding new
    portfolio items, and querying for semantically similar items based on
    a given query string.
    """

    def __init__(self):
        """Initializes the ChromaDB client and collection."""
        if not CHROMA_AVAILABLE:
            logger.warning("ChromaDB components not available. Vector store functionality will be limited.")
            self.client = None
            self.collection = None
            return
            
        try:
            # Initialize the ChromaDB client with persistence
            self.client = chromadb.PersistentClient(path=settings.CHROMA_DB_PATH)
            
            # Configure the embedding function
            # This uses the all-MiniLM-L6-v2 model by default, which is fast and lightweight.
            self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )
            
            # Get or create the collection
            # If the collection doesn't exist, it will be created.
            # If it does exist, it will be loaded.
            self.collection = self.client.get_or_create_collection(
                name=settings.COLLECTION_NAME,
                embedding_function=self.embedding_function
            )
            
            logger.info("ChromaDB vector store initialized successfully.")
        except Exception as e:
            log_exception(logger, e, "Failed to initialize ChromaDB")
            logger.error("ChromaDB initialization error: The sentence_transformers python package is not installed. Please install it with `pip install sentence_transformers`")
            self.client = None
            self.collection = None

    def add_portfolio_item(self, item_id: str, content: str, metadata: Dict) -> bool:
        """
        Adds a new portfolio item to the vector store.

        Args:
            item_id: A unique identifier for the portfolio item.
            content: The text content of the portfolio item (e.g., project description).
            metadata: Additional information about the item (e.g., title, url, skills).

        Returns:
            True if the item was added successfully, False otherwise.
        """
        if not CHROMA_AVAILABLE or not self.collection:
            logger.warning("ChromaDB not available. Cannot add portfolio item.")
            return False
            
        # Validate inputs
        if not item_id or not content:
            logger.warning("Invalid input: item_id and content are required")
            return False
            
        # Sanitize inputs
        sanitized_content = sanitize_text(content)
        sanitized_metadata = {k: sanitize_text(str(v)) for k, v in metadata.items()}
        
        try:
            self.collection.add(
                documents=[sanitized_content],
                metadatas=[sanitized_metadata],
                ids=[item_id]
            )
            logger.info(f"Successfully added portfolio item with ID: {item_id}")
            return True
        except Exception as e:
            log_exception(logger, e, f"Failed to add portfolio item with ID: {item_id}")
            return False

    def query_portfolio(self, query: str, n_results: int = 3) -> List[Dict]:
        """
        Queries the vector store for portfolio items semantically similar to the query.

        Args:
            query: The query string to search for relevant portfolio items.
            n_results: The maximum number of results to return.

        Returns:
            A list of dictionaries, each representing a relevant portfolio item.
        """
        if not CHROMA_AVAILABLE or not self.collection:
            logger.warning("ChromaDB not available. Returning mock portfolio items.")
            return [
                {
                    "id": "mock_item_1",
                    "Links": "https://example.com/project1",
                    "Title": "Sample Project 1",
                    "Description": "This is a sample project description."
                }
            ]
            
        # Validate and sanitize input
        if not query:
            logger.warning("Empty query provided")
            return []
            
        sanitized_query = sanitize_text(query)
        
        try:
            if self.collection:
                results = self.collection.query(
                    query_texts=[sanitized_query],
                    n_results=n_results
                )
                
                # Format the results into a list of dictionaries
                formatted_results = []
                if results and 'ids' in results and results['ids'] and len(results['ids']) > 0 and len(results['ids'][0]) > 0:
                    for i in range(len(results['ids'][0])):
                        result = {
                            'id': results['ids'][0][i],
                            'Links': results['metadatas'][0][i].get('url', ''),
                            'Title': results['metadatas'][0][i].get('title', ''),
                            'Description': results['documents'][0][i]
                        }
                        formatted_results.append(result)
                        
                logger.info(f"Query returned {len(formatted_results)} results")
                return formatted_results
            else:
                logger.warning("Collection not available")
                return []
        except Exception as e:
            log_exception(logger, e, f"Failed to query portfolio with query: {query}")
            return []