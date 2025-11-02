import streamlit as st
import logging
from typing import List, Dict, Callable, Any

# --- Core Application Imports ---
# Import the page components from the UI module
from cold_mailer.ui.pages import (
    Portfolio,
    GenerateEmail
)
from cold_mailer.ui.pages import Dashboard, Profile, email_tracking

# Import utility functions for setup
from cold_mailer.utils.logger import setup_logger
from cold_mailer.db import init_db

# --- Application Initialization ---

# 1. Setup the root logger for the entire application
# This ensures all log messages are formatted consistently.
logger = setup_logger(__name__)
logger.info("Starting Cold Mailer Pro application...")

# 2. Configure the Streamlit page
# This must be the first Streamlit command called in the script.
st.set_page_config(
    page_title="Cold Mailer Pro",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 3. Initialize the database
# This creates the database file and tables if they don't exist.
# It's safe to run this every time the app starts.
try:
    init_db()
    logger.info("Database initialized successfully.")
except Exception as e:
    # If the database fails to initialize, we cannot proceed.
    # Display a critical error to the user and log the full exception.
    st.error("Fatal Error: Could not initialize the application database. Please check the logs for details.")
    logger.critical("Database initialization failed on startup.", exc_info=True)
    st.stop() # Halt the execution of the script


# --- Multi-Page Application Logic ---

class MultiApp:
    """
    A class to manage a multi-page Streamlit application.

    This class provides a simple way to add pages and render a navigation
    menu in the sidebar. Each page is a separate Python module with a `show()` function.
    """

    def __init__(self):
        """Initializes the MultiApp with an empty list of apps."""
        self.apps: List[Dict[str, Any]] = []

    def add_app(self, title: str, func: Callable[[], None]) -> None:
        """
        Adds a new page to the application.

        Args:
            title: The title of the page to be displayed in the sidebar.
            func: The function to be executed to render the page (e.g., `Dashboard.show`).
        """
        self.apps.append({"title": title, "function": func})

    def run(self) -> None:
        """
        Renders the sidebar navigation and runs the selected page's function.
        """
        # Add a title and some info to the sidebar
        st.sidebar.title("Cold Mailer Pro")
        st.sidebar.markdown("Navigate your job application toolkit.")
        st.sidebar.markdown("---")

        # Create the selectbox for navigation
        # The format_func extracts the 'title' from the app dictionary for display.
        app = st.sidebar.selectbox(
            "Go to",
            self.apps,
            format_func=lambda app: app['title']
        )

        # Execute the selected page's function
        app['function']()


# --- Application Assembly and Execution ---

# Create an instance of our MultiApp
app = MultiApp()

# Add all your application pages here.
# The order in which they are added will be the order in the sidebar.
app.add_app("🏠 Dashboard", Dashboard.show)
app.add_app("👤 Profile", Profile.show)
app.add_app("💼 Portfolio", Portfolio.show)
app.add_app("✉️ Generate Email", GenerateEmail.show)
app.add_app("📊 Email Tracking", email_tracking.show)

# Run the main application
app.run()