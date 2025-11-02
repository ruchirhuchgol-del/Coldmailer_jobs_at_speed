# cold_mailer/ui/components.py

import streamlit as st

def show_message(message: str, type: str = "info"):
    """
    Displays a standardized message in the Streamlit app.

    Args:
        message (str): The message to display.
        type (str): The type of message. Can be "success", "error", "warning", or "info".
    """
    if type == "success":
        st.success(f"✅ {message}")
    elif type == "error":
        st.error(f"❌ {message}")
    elif type == "warning":
        st.warning(f"⚠️ {message}")
    else:
        st.info(f"ℹ️ {message}")

def display_profile_warning():
    """Displays a standard warning if the user profile is not set up."""
    show_message(
        "No profile found. Please set up your profile to get started.",
        type="warning"
    )
    st.page_link("cold_mailer/ui/pages/2_👤_Profile.py", label="➡️ Go to Profile Setup", icon=":material/person:")