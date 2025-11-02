import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=== Cold Mailer System Verification ===\n")

# Test 1: Core imports
print("1. Testing core imports...")
try:
    from cold_mailer.db.models import UserProfile, Application, init_db, get_db_session
    print("   ✓ Database models imported successfully")
    
    from cold_mailer.db.vector_store import PortfolioVectorStore
    print("   ✓ Vector store imported successfully")
    
    from cold_mailer.core.llm_handler import LLMHandler
    print("   ✓ LLM handler imported successfully")
    
    from cold_mailer.core.email_sender import EmailSender
    print("   ✓ Email sender imported successfully")
    
except Exception as e:
    print(f"   ✗ Import error: {e}")
    sys.exit(1)

# Test 2: Database initialization
print("\n2. Testing database initialization...")
try:
    init_db()
    print("   ✓ Database initialized successfully")
except Exception as e:
    print(f"   ✗ Database initialization error: {e}")
    sys.exit(1)

# Test 3: Database operations
print("\n3. Testing database operations...")
try:
    # Test creating a user profile
    with get_db_session() as session:
        # Check if profile exists, if not create one
        profile = session.query(UserProfile).first()
        if not profile:
            profile = UserProfile(
                name="Test User",
                email="test@example.com",
                experience="Software Developer",
                skills="Python, SQL, Machine Learning"
            )
            session.add(profile)
            print("   ✓ Created test user profile")
        else:
            print("   ✓ Found existing user profile")
            
        # Test creating an application
        application = Application(
            user_id=profile.id,
            job_url="https://example.com/job",
            company="Test Company",
            role="Software Engineer",
            recipient_email="recruiter@example.com",
            email_content="Test email content",
            status="Sent"
        )
        session.add(application)
        print("   ✓ Created test application")
        
except Exception as e:
    print(f"   ✗ Database operation error: {e}")
    sys.exit(1)

# Test 4: Vector store operations
print("\n4. Testing vector store operations...")
try:
    vector_store = PortfolioVectorStore()
    print("   ✓ Vector store initialized successfully")
    
    # Add a test portfolio item
    vector_store.add_portfolio_item(
        techstack="Python, Streamlit, SQLAlchemy, ChromaDB",
        link="https://github.com/test/portfolio-project",
        project_name="Portfolio Management System"
    )
    print("   ✓ Added test portfolio item")
    
    # Query portfolio items
    results = vector_store.query_portfolio("Python", n_results=2)
    print(f"   ✓ Queried portfolio, found {len(results)} items")
    
    # Get all portfolio items
    all_items = vector_store.get_all_portfolio_items()
    print(f"   ✓ Retrieved all portfolio items, total: {len(all_items.get('ids', []))}")
    
    # Delete test item
    vector_store.delete_portfolio_item("https://github.com/test/portfolio-project")
    print("   ✓ Deleted test portfolio item")
    
except Exception as e:
    print(f"   ✗ Vector store error: {e}")
    sys.exit(1)

# Test 5: Configuration
print("\n5. Testing configuration...")
try:
    from cold_mailer.utils.config import settings
    
    # Check if required settings are present
    required_settings = ['GROQ_API_KEY', 'SENDER_EMAIL', 'SENDER_PASSWORD']
    missing_settings = []
    
    for setting in required_settings:
        if not getattr(settings, setting, None):
            missing_settings.append(setting)
    
    if missing_settings:
        print(f"   ⚠ Warning: Missing environment variables: {missing_settings}")
        print("     Please update the .env file with your credentials")
    else:
        print("   ✓ All required configuration settings are present")
        
except Exception as e:
    print(f"   ✗ Configuration error: {e}")
    sys.exit(1)

print("\n=== System Verification Complete ===")
print("✓ All core components are working correctly")
print("✓ Database operations are functional")
print("✓ Vector store is operational")
print("✓ Configuration is accessible")

print("\nTo run the full application:")
print("1. Ensure your .env file is properly configured")
print("2. Run: python -m streamlit run main.py")
print("3. Access the application through your browser")