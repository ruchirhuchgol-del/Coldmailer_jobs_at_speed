import streamlit as st
from datetime import datetime, timedelta
from typing import List, Dict, Any

from cold_mailer.db.models import UserProfile, Application, get_db_session
from cold_mailer.utils.logger import setup_logger, log_exception

logger = setup_logger(__name__)

def show():
    """
    Display the email tracking page with sent emails and their status.
    """
    st.title("Email Tracking")
    
    # Check if user profile exists
    try:
        with get_db_session() as session:
            user_profile = session.query(UserProfile).first()
            
            if not user_profile:
                st.warning("Please set up your profile to get started.")
                st.info("Please use the sidebar to navigate to the Profile page.")
                return
            
            # Get all applications and convert to dictionaries to avoid detached instance errors
            applications = session.query(Application).filter(
                Application.user_id == user_profile.id
            ).order_by(Application.created_at.desc()).all()
            
            applications_data = []
            for app in applications:
                # Convert to dictionary with safe defaults
                app_dict = {
                    'id': app.id,
                    'company': app.company if app.company is not None else '',
                    'role': app.role if app.role is not None else '',
                    'recipient_email': app.recipient_email if app.recipient_email is not None else '',
                    'created_at': app.created_at,
                    'job_url': app.job_url if app.job_url is not None else '',
                    'status': app.status if app.status is not None else 'Sent',
                    'email_content': app.email_content if app.email_content is not None else ''
                }
                applications_data.append(app_dict)
    except Exception as e:
        st.error("Failed to load email tracking data. Please try again.")
        logger.error("Failed to load email tracking data")
        log_exception(logger, e, "Database error when loading email tracking")
        return
    
    # Filter options
    st.sidebar.subheader("Filter Options")
    
    # Status filter
    status_options = ["All", "Sent", "Opened", "Replied", "No Response"]
    selected_status = st.sidebar.selectbox("Status", status_options)
    
    # Date range filter
    date_options = ["All Time", "Last 7 Days", "Last 30 Days", "Last 90 Days"]
    selected_date = st.sidebar.selectbox("Date Range", date_options)
    
    # Apply filters
    filtered_applications: List[Dict[str, Any]] = list(applications_data)
    
    if selected_status != "All":
        filtered_applications = [app for app in filtered_applications if app['status'] == selected_status]
    
    if selected_date != "All Time":
        days = {
            "Last 7 Days": 7,
            "Last 30 Days": 30,
            "Last 90 Days": 90
        }
        cutoff_date = datetime.utcnow() - timedelta(days=days[selected_date])
        # Filter by date
        filtered_applications = [app for app in filtered_applications if app['created_at'] and app['created_at'] >= cutoff_date]
    
    # Display applications
    if not filtered_applications:
        st.info("No emails found matching your filters.")
    else:
        st.write(f"Showing {len(filtered_applications)} emails")
        
        # Summary statistics
        total_emails = len(filtered_applications)
        replied_count = len([app for app in filtered_applications if app['status'] == "Replied"])
        reply_rate = (replied_count / total_emails * 100) if total_emails > 0 else 0
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Emails", total_emails)
        with col2:
            st.metric("Replies", replied_count)
        with col3:
            st.metric("Reply Rate", f"{reply_rate:.1f}%")
        
        st.markdown("---")
        
        for app in filtered_applications:
            # Format the date for display
            formatted_date = app['created_at'].strftime('%Y-%m-%d') if app['created_at'] else 'Unknown'
            formatted_datetime = app['created_at'].strftime('%Y-%m-%d %H:%M') if app['created_at'] else 'Unknown'
            
            with st.expander(f"{app['company']} - {app['role']} ({formatted_date})"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Sent to:** {app['recipient_email']}")
                    st.write(f"**Date:** {formatted_datetime}")
                    
                    # Check if job_url exists and is not None
                    if app['job_url']:
                        st.write(f"**Job URL:** [{app['job_url']}]({app['job_url']})")
                
                with col2:
                    st.write(f"**Status:** {app['status']}")
                    
                    # Update status button
                    status_list = ["Sent", "Opened", "Replied", "No Response"]
                    current_status = app['status'] if app['status'] else "Sent"
                    # Ensure current status is in the list
                    if current_status not in status_list:
                        current_status = "Sent"
                    current_index = status_list.index(current_status)
                    
                    new_status = st.selectbox(
                        "Update Status",
                        status_list,
                        index=current_index,
                        key=f"status_{app['id']}"
                    )
                    
                    if new_status != current_status:
                        if st.button("Save", key=f"save_{app['id']}"):
                            try:
                                with get_db_session() as update_session:
                                    # Use update query instead of modifying the object directly
                                    update_session.query(Application).filter(
                                        Application.id == app['id']
                                    ).update({"status": new_status})
                                    update_session.commit()
                                    st.success("Status updated successfully!")
                                    st.rerun()
                            except Exception as e:
                                logger.error(f"Error updating application status: {e}")
                                st.error(f"Failed to update status: {e}")
                
                # Email content
                st.subheader("Email Content")
                st.text_area("", app['email_content'] or "", height=200, key=f"content_{app['id']}", disabled=True)
    
    # Add information about navigation
    st.sidebar.info("Use the sidebar to navigate to other pages")