import datetime
import contextlib
import os
import html
import re
from typing import Generator, Optional
from functools import lru_cache
from urllib.parse import urlparse

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import declarative_base, relationship, Session
from sqlalchemy.exc import SQLAlchemyError

from cold_mailer.utils.config import settings
from cold_mailer.utils.logger import setup_logger, log_exception

logger = setup_logger(__name__)

# The base class for our ORM models
Base = declarative_base()

def sanitize_text(text: str) -> str:
    """
    Sanitize text input to prevent injection attacks.
    
    Args:
        text: Text to sanitize
        
    Returns:
        Sanitized text
    """
    if not text:
        return ""
    
    # Remove any HTML tags
    text = html.escape(text)
    
    # Remove any potentially dangerous characters
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
    
    # Limit length to prevent abuse
    return text[:10000]  # Limit to 10k characters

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

def validate_url(url: str) -> bool:
    """
    Validate URL format.
    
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

# Create engine with connection pooling for better performance
@lru_cache(maxsize=1)
def get_engine():
    """Create and cache the database engine with connection pooling."""
    engine = create_engine(
        settings.SQLITE_DB_URL, 
        connect_args={"check_same_thread": False},
        pool_pre_ping=True,  # Verify connections before use
        pool_recycle=3600,   # Recycle connections every hour
        echo=False  # Set to True for SQL debugging
    )
    return engine

class UserProfile(Base):
    """Represents a user's professional profile."""
    __tablename__ = 'user_profiles'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    experience = Column(Text)
    skills = Column(Text)
    
    # One-to-many relationship with Application
    applications = relationship("Application", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<UserProfile(name='{self.name}', email='{self.email}')>"

class Application(Base):
    """Represents a job application sent through the app."""
    __tablename__ = 'applications'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('user_profiles.id'), nullable=False)
    job_url = Column(Text)
    company = Column(String)
    role = Column(String)
    recipient_email = Column(String, nullable=False)
    email_content = Column(Text, nullable=False)
    status = Column(String, default="Sent") # e.g., "Sent", "Draft", "Replied"
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Many-to-one relationship with UserProfile
    user = relationship("UserProfile", back_populates="applications")

    def __repr__(self):
        return f"<Application(role='{self.role}', company='{self.company}', status='{self.status}')>"

def init_db() -> None:
    """
    Initializes the database and creates all tables.
    This function is idempotent and can be called multiple times.
    """
    try:
        # Ensure the data directory exists
        data_dir = os.path.dirname(settings.SQLITE_DB_URL.replace("sqlite:///", ""))
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
            logger.info(f"Created data directory: {data_dir}")
            
        engine = get_engine()
        Base.metadata.create_all(bind=engine)
        logger.info(f"Database initialized successfully at {settings.SQLITE_DB_URL}")
    except SQLAlchemyError as e:
        logger.error(f"Failed to initialize database due to SQLAlchemy error: {e}")
        log_exception(logger, e, "SQLAlchemy error during database initialization")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during database initialization: {e}")
        log_exception(logger, e, "Unexpected error during database initialization")
        raise

@contextlib.contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """
    Provides a transactional scope for database operations.
    
    Yields:
        Session: A SQLAlchemy session object.
    
    Usage:
        with get_db_session() as session:
            user = session.query(UserProfile).first()
            # ... do stuff with user
    """
    engine = get_engine()
    session = Session(engine)
    try:
        yield session
        session.commit()
    except Exception as e:
        logger.error(f"Database transaction failed: {e}")
        log_exception(logger, e, "Database transaction error")
        session.rollback()
        raise
    finally:
        session.close()

# Helper functions to be used by the core/UI layer
@lru_cache(maxsize=1)
def get_user_profile() -> Optional[UserProfile]:
    """Retrieves the single user profile from the database with caching."""
    try:
        with get_db_session() as session:
            return session.query(UserProfile).first()
    except Exception as e:
        logger.error(f"Failed to retrieve user profile: {e}")
        log_exception(logger, e, "Error retrieving user profile")
        return None

def save_user_profile(name: str, email: str, experience: str, skills: str) -> Optional[UserProfile]:
    """Saves or updates the user profile."""
    # Validate inputs
    if not name.strip():
        logger.error("Name cannot be empty")
        return None
        
    if not email.strip():
        logger.error("Email cannot be empty")
        return None
        
    if not validate_email_address(email):
        logger.error(f"Invalid email address: {email}")
        return None
    
    # Sanitize inputs
    sanitized_name = sanitize_text(name)
    sanitized_email = sanitize_text(email)
    sanitized_experience = sanitize_text(experience)
    sanitized_skills = sanitize_text(skills)

    try:
        with get_db_session() as session:
            profile = session.query(UserProfile).first()
            if profile:
                # Update existing profile
                profile.name = sanitized_name
                profile.email = sanitized_email
                profile.experience = sanitized_experience
                profile.skills = sanitized_skills
                session.merge(profile)  # Use merge instead of add for updates
                logger.info(f"Updated user profile for {sanitized_email}")
            else:
                # Create new profile
                profile = UserProfile(
                    name=sanitized_name, 
                    email=sanitized_email, 
                    experience=sanitized_experience, 
                    skills=sanitized_skills
                )
                session.add(profile)
                logger.info(f"Created new user profile for {sanitized_email}")
            # Clear cache since we've updated the profile
            get_user_profile.cache_clear()
            return profile
    except Exception as e:
        logger.error(f"Failed to save user profile: {e}")
        log_exception(logger, e, "Error saving user profile")
        return None

def add_application(user_id: int, job_url: str, company: str, role: str, recipient_email: str, email_content: str, status: str = "Sent") -> Optional[Application]:
    """Adds a new application record to the database."""
    # Validate inputs
    if not validate_email_address(recipient_email):
        logger.error(f"Invalid recipient email address: {recipient_email}")
        return None
        
    # Sanitize inputs
    sanitized_job_url = sanitize_text(job_url) if job_url else ""
    sanitized_company = sanitize_text(company)
    sanitized_role = sanitize_text(role)
    sanitized_email_content = sanitize_text(email_content)
    sanitized_status = sanitize_text(status)

    try:
        with get_db_session() as session:
            application = Application(
                user_id=user_id,
                job_url=sanitized_job_url if sanitized_job_url else None,
                company=sanitized_company,
                role=sanitized_role,
                recipient_email=recipient_email,  # Email is already validated
                email_content=sanitized_email_content,
                status=sanitized_status
            )
            session.add(application)
            logger.info(f"Added new application for role: {sanitized_role} at {sanitized_company}")
            return application
    except Exception as e:
        logger.error(f"Failed to add application: {e}")
        log_exception(logger, e, "Error adding application")
        return None