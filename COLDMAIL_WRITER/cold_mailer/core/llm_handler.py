# cold_mailer/core/llm_handler.py

import json
import logging
import html
import re
from typing import Dict, List, Optional
from urllib.parse import urlparse

from cold_mailer.utils.config import settings
from cold_mailer.utils.logger import setup_logger, log_exception

logger = setup_logger(__name__)

# Conditional imports to handle missing dependencies gracefully
LANGCHAIN_AVAILABLE = False
try:
    from langchain_groq import ChatGroq
    from langchain_community.document_loaders import WebBaseLoader
    from langchain_core.prompts import PromptTemplate
    from langchain_core.output_parsers import JsonOutputParser
    LANGCHAIN_AVAILABLE = True
    logger.info("LangChain components successfully imported")
except ImportError as e:
    logger.warning(f"LangChain components not available: {e}")
    logger.warning("LLM functionality will be limited")

def sanitize_input(text: str) -> str:
    """
    Sanitize user input to prevent injection attacks.
    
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

class LLMHandler:
    """
    Handles all interactions with the Large Language Model (LLM).

    This class is responsible for initializing the LLM client, defining prompts,
    and providing methods to extract job information from URLs and generate
    personalized cold emails.
    """

    def __init__(self):
        """Initializes the LLM client and prompts."""
        if not LANGCHAIN_AVAILABLE:
            logger.warning("LangChain components not available. LLM functionality will be limited.")
            self.llm = None
            self._job_extractor_prompt = None
            self._email_generator_prompt = None
            return
            
        if not settings.GROQ_API_KEY:
            error_msg = "GROQ_API_KEY not found in configuration."
            logger.error(error_msg)
            raise ValueError(error_msg)
            
        try:
            self.llm = ChatGroq(
                temperature=0,  # Low temperature for consistent, factual outputs
                api_key=settings.GROQ_API_KEY,
                model="llama-3.1-70b-versatile"
            )
            
            self._job_extractor_prompt = PromptTemplate.from_template(
                """
                ### SCRAPED TEXT FROM WEBSITE:
                {pagedata}
                ### INSTRUCTION:
                The scraped text is from a career's page. Extract the job details and return them in JSON format
                containing the following keys: 'role', 'experience', 'skills', and 'description'.
                If a piece of information is not found, use "N/A" as the value.
                Only return valid JSON.
                ### VALID JSON (NO PREAMBLE):
                """
            )
            
            self._email_generator_prompt = PromptTemplate.from_template(
                """
                ### JOB DESCRIPTION:
                {job_description}

                ### USER PROFILE:
                {user_profile}

                ### INSTRUCTION:
                You are {user_name}, a professional seeking new opportunities. Write a concise and compelling cold email
                to the recruiter for the job described above.
                - Highlight how your skills and experience align with the job requirements.
                - Reference 1-2 most relevant items from this portfolio list: {portfolio_links}
                - Maintain a professional and confident tone.
                - Do not include a preamble. Start directly with the email subject line, followed by the body.

                ### EMAIL (NO PREAMBLE):
                """
            )
            logger.info("LLMHandler initialized successfully.")
        except Exception as e:
            log_exception(logger, e, "Failed to initialize LLMHandler")
            raise

    def extract_job_details(self, url: str) -> Optional[Dict]:
        """
        Scrapes a job posting URL and extracts key details using the LLM.

        Args:
            url: The URL of the job posting.

        Returns:
            A dictionary containing job details (role, experience, skills, description)
            or None if extraction fails.
        """
        if not LANGCHAIN_AVAILABLE:
            logger.warning("LangChain not available. Returning mock job details.")
            return {
                "role": "Software Engineer",
                "experience": "3-5 years",
                "skills": "Python, JavaScript, SQL",
                "description": "We are looking for a skilled software engineer to join our team.",
                "url": url
            }
            
        # Validate and sanitize input
        if not validate_url(url):
            logger.warning(f"Invalid URL provided: {url}")
            return None
            
        logger.info(f"Attempting to extract job details from URL: {url}")
        try:
            loader = WebBaseLoader(url)
            documents = loader.load()
            
            if not documents:
                logger.warning(f"No content found at URL: {url}")
                return None
                
            pagedata = documents[0].page_content
            
            # Only proceed if all components are available
            if self._job_extractor_prompt and self.llm:
                chain = self._job_extractor_prompt | self.llm | JsonOutputParser()
                job_details = chain.invoke({"pagedata": pagedata})
                
                # Add the source URL to the result for tracking
                job_details['url'] = url
                
                logger.info(f"Successfully extracted job details for role: {job_details.get('role')}")
                return job_details
            else:
                logger.error("Required components not available for job extraction")
                return None
        except Exception as e:
            log_exception(logger, e, f"Failed to extract job details from {url}")
            return None

    def generate_email(self, job_details: Dict, user_profile: Dict, portfolio_links: List[Dict]) -> Optional[str]:
        """
        Generates a personalized cold email based on job and user data.

        Args:
            job_details: A dictionary with the extracted job information.
            user_profile: A dictionary with the user's professional profile.
            portfolio_links: A list of relevant portfolio links from the vector store.

        Returns:
            A string containing the generated email, or None if generation fails.
        """
        if not LANGCHAIN_AVAILABLE:
            logger.warning("LangChain not available. Returning mock email.")
            return "Subject: Application for Software Engineer Position\n\nDear Hiring Manager,\n\nI am writing to express my interest in the Software Engineer position at your company. With my experience in Python, JavaScript, and SQL, I believe I would be a valuable addition to your team.\n\nBest regards,\n[Your Name]"
            
        role = job_details.get('role', 'Unknown')
        logger.info(f"Generating email for role: {role}")
        try:
            # Format portfolio links for the prompt
            formatted_links = [link.get('Links') for link in portfolio_links if link.get('Links')]
            
            # Filter out None values
            clean_links = [link for link in formatted_links if link is not None]
            
            # Only proceed if all components are available
            if self._email_generator_prompt and self.llm:
                chain = self._email_generator_prompt | self.llm
                email_content = chain.invoke({
                    "job_description": str(job_details),
                    "user_profile": str(user_profile),
                    "portfolio_links": "\n".join(clean_links) if clean_links else "",
                    "user_name": user_profile.get("name", "A Job Seeker")
                })
                
                logger.info(f"Email generated successfully for role: {role}")
                return str(email_content.content if hasattr(email_content, 'content') else email_content)
            else:
                logger.error("Required components not available for email generation")
                return None
        except Exception as e:
            log_exception(logger, e, f"Failed to generate email for role: {role}")
            return None