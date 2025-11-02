import streamlit as st
import re
from cold_mailer.db.vector_store import PortfolioVectorStore
from cold_mailer.utils.logger import setup_logger, log_exception

logger = setup_logger(__name__)

def show():
    """
    Display and manage the portfolio page.
    """
    st.title("Your Project Portfolio")
    st.write("Add your projects to help the AI reference your most relevant work in cold emails.")
    
    # Initialize vector store
    try:
        vector_store = PortfolioVectorStore()
    except Exception as e:
        st.error("Failed to connect to the portfolio database. Please check your configuration.")
        logger.error("Vector store initialization failed")
        log_exception(logger, e, "Vector store initialization error")
        return
    
    # Form for adding new projects
    with st.form("add_project_form"):
        st.subheader("Add New Project")
        project_name = st.text_input("Project Name")
        tech_stack = st.text_area("Technologies & Description", 
                                help="Describe the technologies, frameworks, and skills used in this project.")
        project_link = st.text_input("Project Link", 
                                    help="URL to your project (e.g., GitHub, portfolio website)")
        
        submitted = st.form_submit_button("Add Project")
        
        if submitted:
            # Validate inputs
            tech_stack_str = tech_stack or ""
            project_link_str = project_link or ""
            project_name_str = project_name or ""
            
            if not tech_stack_str.strip():
                st.error("Technologies and Description are required.")
                return
                
            if not project_link_str.strip():
                st.error("Project Link is required.")
                return
                
            # Validate URL format
            if not re.match(r"^https?://.+", project_link_str.strip()):
                st.error("Please enter a valid URL starting with http:// or https://")
                return
            
            try:
                vector_store.add_portfolio_item(
                    techstack=tech_stack_str.strip(),
                    link=project_link_str.strip(),
                    project_name=project_name_str.strip()
                )
                st.success(f"Project '{project_name_str}' added successfully!")
                logger.info(f"Added project to portfolio: {project_name_str}")
                st.rerun()  # Refresh the page to show the new project
            except Exception as e:
                st.error("Error adding project. Please try again.")
                logger.error("Error adding project to portfolio")
                log_exception(logger, e, "Error adding project")
    
    # Display existing projects
    st.subheader("Your Projects")
    
    try:
        # Get all projects
        all_projects = vector_store.get_all_portfolio_items()
        projects = []
        
        # Convert to the format expected by the UI
        if all_projects.get('metadatas'):
            projects = all_projects['metadatas']
        
        if not projects:
            st.info("You haven't added any projects yet. Add your first project above!")
        else:
            for i, project in enumerate(projects):
                with st.container():
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        project_name = project.get("ProjectName", "Unnamed Project")
                        project_link = project.get("Links", "")
                        st.markdown(f"**{project_name}**")
                        if project_link:
                            st.markdown(f"[{project_link}]({project_link})")
                        else:
                            st.markdown("No link provided")
                    
                    with col2:
                        # Add delete functionality
                        if st.button("Delete", key=f"delete_{i}"):
                            try:
                                if project_link:
                                    # Use the proper delete method from the vector store
                                    vector_store.delete_portfolio_item(project_link)
                                    st.success(f"Project '{project_name}' deleted!")
                                    st.rerun()  # Refresh the page to reflect the deletion
                                else:
                                    st.error("Cannot delete project: No link available")
                            except Exception as e:
                                st.error("Error deleting project. Please try again.")
                                logger.error("Error deleting project")
                                log_exception(logger, e, "Error deleting project")
                    
                    st.markdown("---")
    except Exception as e:
        st.error("Error loading projects. Please try again.")
        logger.error("Error loading projects from vector store")
        log_exception(logger, e, "Error loading projects")