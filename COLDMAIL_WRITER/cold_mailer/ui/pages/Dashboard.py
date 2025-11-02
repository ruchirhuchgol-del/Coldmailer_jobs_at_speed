import streamlit as st
from datetime import datetime, timedelta

from cold_mailer.db.models import UserProfile, Application, get_db_session
from cold_mailer.utils.logger import setup_logger, log_exception

logger = setup_logger(__name__)

def show():
    """
    Display the dashboard with application history and statistics.
    """
    st.title("Cold Mailer Dashboard")
    
    # Check if user profile exists
    try:
        with get_db_session() as session:
            user_profile = session.query(UserProfile).first()
            
            if not user_profile:
                st.warning("Please set up your profile to get started.")
                st.info("Please use the sidebar to navigate to the Profile page.")
                return
            
            # Get application statistics
            total_applications = session.query(Application).filter(
                Application.user_id == user_profile.id
            ).count()
            
            # Get recent applications (last 7 days)
            one_week_ago = datetime.utcnow() - timedelta(days=7)
            recent_applications = session.query(Application).filter(
                Application.user_id == user_profile.id,
                Application.created_at >= one_week_ago
            ).count()
            
            # Get applications by status
            status_counts = {}
            for status in ["Sent", "Draft", "Replied", "No Response"]:
                count = session.query(Application).filter(
                    Application.user_id == user_profile.id,
                    Application.status == status
                ).count()
                status_counts[status] = count
            
            # Get the 5 most recent applications and convert to dictionaries
            recent_apps_db = session.query(Application).filter(
                Application.user_id == user_profile.id
            ).order_by(Application.created_at.desc()).limit(5).all()
            
            recent_apps = []
            for app in recent_apps_db:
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
                recent_apps.append(app_dict)
    except Exception as e:
        st.error("Failed to load dashboard data. Please try again.")
        logger.error("Failed to load dashboard data")
        log_exception(logger, e, "Database error when loading dashboard")
        return
    
    # Display statistics
    st.subheader("Your Application Stats")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Applications", total_applications)
    with col2:
        st.metric("This Week", recent_applications)
    with col3:
        st.metric("Replies", status_counts.get("Replied", 0))
    with col4:
        reply_rate = (status_counts.get("Replied", 0) / total_applications * 100) if total_applications > 0 else 0
        st.metric("Reply Rate", f"{reply_rate:.1f}%")
    
    # Quick actions
    st.subheader("Quick Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📝 Update Profile"):
            st.session_state.selected_page = "Profile"
            st.rerun()
    
    with col2:
        if st.button("💼 Manage Portfolio"):
            st.session_state.selected_page = "Portfolio"
            st.rerun()
    
    with col3:
        if st.button("✉️ Generate Email"):
            st.session_state.selected_page = "Generate Email"
            st.rerun()
    
    # Status breakdown
    st.subheader("Application Status")
    status_data = list(status_counts.values())
    status_labels = list(status_counts.keys())
    
    # Only show chart if there are applications
    if total_applications > 0:
        st.bar_chart(dict(zip(status_labels, status_data)))
    else:
        st.info("No applications yet. Generate your first cold email to get started!")
    
    # Recent applications
    st.subheader("Recent Applications")
    
    if not recent_apps:
        st.info("You haven't sent any applications yet. Generate your first cold email to get started!")
    else:
        for app in recent_apps:
            # Format the date for display
            formatted_datetime = app['created_at'].strftime('%Y-%m-%d %H:%M') if app['created_at'] else 'Unknown'
            
            with st.expander(f"{app['company']} - {app['role']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Sent to:** {app['recipient_email']}")
                    st.write(f"**Date:** {formatted_datetime}")
                    
                    # Check if job_url exists and is not None
                    if app['job_url']:
                        st.write(f"**Job URL:** [{app['job_url']}]({app['job_url']})")
                
                with col2:
                    st.write(f"**Status:** {app['status']}")
                
                # Email content preview
                st.text_area("Email Content", app['email_content'] or "", height=150, key=f"content_{app['id']}")