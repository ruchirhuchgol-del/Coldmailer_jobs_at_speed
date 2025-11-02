import streamlit as st
import re
from datetime import datetime

from cold_mailer.core.llm_handler import LLMHandler
from cold_mailer.core.email_sender import EmailSender
from cold_mailer.db.models import UserProfile, Application, get_db_session
from cold_mailer.db.vector_store import PortfolioVectorStore
from cold_mailer.utils.logger import setup_logger, log_exception

logger = setup_logger(__name__)

def show():
    """
    Display the email generation page.
    """
    st.title("Generate Cold Email")
    st.write("Generate a personalized cold email based on a job posting URL.")
    
    # Check if user profile exists
    try:
        with get_db_session() as session:
            user_profile = session.query(UserProfile).first()
    except Exception as e:
        st.error("Failed to load user profile. Please try again later.")
        logger.error("Failed to load user profile from database")
        log_exception(logger, e, "Database error when loading user profile")
        return
    
    if not user_profile:
        st.warning("Please set up your profile first before generating emails.")
        st.info("Please use the sidebar to navigate to the Profile page.")
        return
    
    # Initialize components
    try:
        llm_handler = LLMHandler()
        email_sender = EmailSender()
        vector_store = PortfolioVectorStore()
    except Exception as e:
        st.error("Error initializing application components. Please check your configuration.")
        logger.error("Component initialization failed")
        log_exception(logger, e, "Component initialization error")
        return
    
    # Form for job details
    with st.form("job_details_form"):
        job_url = st.text_input("Job Posting URL", 
                               help="Paste the full URL of the job posting")
        recipient_email = st.text_input("Recipient's Email",
                                      help="Email address of the recruiter or hiring manager")
        company_name = st.text_input("Company Name (Optional)",
                                   help="Will be extracted from the job posting if left blank")
        
        generate_button = st.form_submit_button("Generate Email")
    
    # Handle email generation
    if generate_button and job_url and recipient_email:
        with st.spinner("Extracting job details and generating email..."):
            try:
                # Validate URL format
                if not job_url.startswith(("http://", "https://")):
                    st.error("Please enter a valid URL starting with http:// or https://")
                    return
                    
                # Validate email format
                if not re.match(r"[^@]+@[^@]+\.[^@]+", recipient_email):
                    st.error("Please enter a valid email address.")
                    return
                
                # Extract job details
                job_details = llm_handler.extract_job_details(job_url)
                
                if not job_details:
                    st.error("Failed to extract job details. Please check the URL and try again.")
                    logger.warning(f"Failed to extract job details from URL: {job_url}")
                    return
                
                # If company name was provided, add it to job details
                if company_name:
                    job_details['company'] = company_name
                
                # Find relevant portfolio items
                skills_text = job_details.get('skills', '') + ' ' + job_details.get('description', '')
                portfolio_links = vector_store.query_portfolio(skills_text, n_results=2)
                
                # Generate email
                email_content = llm_handler.generate_email(
                    job_details=job_details,
                    user_profile={
                        "name": user_profile.name,
                        "email": user_profile.email,
                        "experience": user_profile.experience or "",
                        "skills": user_profile.skills or ""
                    },
                    portfolio_links=portfolio_links
                )
                
                if not email_content:
                    st.error("Failed to generate email. Please try again.")
                    logger.warning(f"Failed to generate email for job: {job_url}")
                    return
                
                # Extract subject line (assuming it's the first line of the generated email)
                lines = email_content.strip().split('\n')
                subject_line = lines[0].replace("Subject:", "").strip()
                email_body = '\n'.join(lines[1:]).strip()
                
                # Display the generated email
                st.subheader("Generated Email")
                st.text_area("Subject", subject_line, height=50, key="email_subject")
                st.text_area("Email Body", email_body, height=300, key="email_body")
                
                # Store in session state for sending
                st.session_state.email_data = {
                    "recipient": recipient_email,
                    "subject": subject_line,
                    "body": email_body,
                    "job_url": job_url,
                    "company": job_details.get('company', company_name or "Unknown"),
                    "role": job_details.get('role', "Unknown Position")
                }
                
                # Show send button
                if st.button("Send Email"):
                    send_email()
            
            except Exception as e:
                st.error("An unexpected error occurred. Please try again later.")
                logger.error("Email generation failed")
                log_exception(logger, e, "Email generation error")

def send_email():
    """Helper function to send the generated email."""
    if not st.session_state.get("email_data"):
        st.error("No email data found. Please generate an email first.")
        return
    
    email_data = st.session_state.email_data
    
    try:
        # Initialize email sender
        email_sender = EmailSender()
        
        # Send the email
        success = email_sender.send_email(
            recipient_email=email_data["recipient"],
            subject=email_data["subject"],
            body=email_data["body"]
        )
        
        if success:
            st.success("Email sent successfully!")
            
            # Save to application history
            try:
                with get_db_session() as session:
                    user = session.query(UserProfile).first()
                    
                    if user:
                        application = Application(
                            user_id=user.id,
                            job_url=email_data["job_url"],
                            company=email_data["company"],
                            role=email_data["role"],
                            recipient_email=email_data["recipient"],
                            email_content=email_data["body"],
                            status="Sent",
                            created_at=datetime.utcnow()
                        )
                        session.add(application)
                        session.commit()  # Make sure to commit the transaction
                        logger.info(f"Application saved to history: {email_data['company']} - {email_data['role']}")
                
                # Clear the session state
                if "email_data" in st.session_state:
                    del st.session_state.email_data
            except Exception as e:
                logger.error("Failed to save application to history")
                log_exception(logger, e, "Error saving application to history")
                st.warning("Email was sent but failed to save to history.")
        else:
            st.error("Failed to send email. Please check your email configuration.")
    
    except Exception as e:
        st.error("Error sending email. Please try again later.")
        logger.error("Email sending failed")
        log_exception(logger, e, "Email sending error")