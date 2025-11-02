import streamlit as st
import re
from cold_mailer.db.models import UserProfile, get_db_session, save_user_profile
from cold_mailer.utils.logger import setup_logger, log_exception

logger = setup_logger(__name__)

def show():
    """
    Display and manage the user profile page.
    """
    st.title("Your Professional Profile")
    st.write("Set up your professional profile to personalize your cold emails.")
    
    # Get existing profile if available
    name_value = ""
    email_value = ""
    experience_value = ""
    skills_value = ""
    
    try:
        with get_db_session() as session:
            profile = session.query(UserProfile).first()
            if profile:
                # Access all attributes within the session context
                name_value = profile.name or ""
                email_value = profile.email or ""
                experience_value = profile.experience or ""
                skills_value = profile.skills or ""
    except Exception as e:
        st.error("Failed to load existing profile. Please try again.")
        logger.error("Failed to load user profile")
        log_exception(logger, e, "Database error when loading profile")
        return
    
    # Create form for profile data
    with st.form("profile_form"):
        name = st.text_input("Full Name", value=name_value)
        email = st.text_input("Email Address", value=email_value)
        experience = st.text_area("Professional Experience (Summary)", 
                                value=experience_value,
                                help="Briefly describe your work experience, roles, and achievements.")
        skills = st.text_area("Skills", 
                            value=skills_value,
                            help="List your technical and soft skills, separated by commas.")
        
        submitted = st.form_submit_button("Save Profile")
        
        if submitted:
            # Validate inputs
            name_str = name or ""
            email_str = email or ""
            experience_str = experience or ""
            skills_str = skills or ""
            
            if not name_str.strip():
                st.error("Name is required.")
                return
                
            if not email_str.strip():
                st.error("Email is required.")
                return
                
            # Validate email format
            if not re.match(r"[^@]+@[^@]+\.[^@]+", email_str):
                st.error("Please enter a valid email address.")
                return
            
            try:
                # Save profile using the helper function
                profile = save_user_profile(
                    name=name_str.strip(),
                    email=email_str.strip(),
                    experience=experience_str.strip(),
                    skills=skills_str.strip()
                )
                
                if profile:
                    st.success("Profile saved successfully!")
                    logger.info(f"Profile saved for user: {name_str}")
                else:
                    st.error("Failed to save profile. Please try again.")
            except Exception as e:
                st.error("Error saving profile. Please try again.")
                logger.error("Error saving user profile")
                log_exception(logger, e, "Error saving profile")