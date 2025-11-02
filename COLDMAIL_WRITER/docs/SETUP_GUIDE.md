# Cold Mailer Pro - Setup Guide

## System Requirements

- Windows 10/11 or compatible OS
- Python 3.8 or higher
- At least 4GB RAM
- Internet connection for API access

## Prerequisites Installation

1. **Python Installation**
   - Download Python 3.8+ from python.org
   - Ensure pip is installed and updated:
     ```bash
     python -m pip install --upgrade pip
     ```

2. **Required Accounts**
   - Groq API account (https://console.groq.com/)
   - Email account with app password support (Gmail recommended)

## Installation Steps

### 1. Clone or Download the Repository
```bash
git clone <repository-url>
cd cold-mailer-pro
```

### 2. Create Virtual Environment (Recommended)
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install Core Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Additional Packages
```bash
pip install sentence-transformers
```

### 5. Environment Configuration
1. Navigate to `cold_mailer/config/`
2. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
3. Edit `.env` with your credentials:
   ```env
   # LLM Configuration
   GROQ_API_KEY=your_groq_api_key_here

   # Email Configuration
   SENDER_EMAIL=your_email@gmail.com
   SENDER_PASSWORD=your_app_password_here
   ```

## API Key Setup

### Groq API Key
1. Visit https://console.groq.com/
2. Sign up or log in to your account
3. Navigate to "API Keys"
4. Create a new API key
5. Copy the key to your `.env` file

### Email Configuration (Gmail)
1. Enable 2-Factor Authentication on your Google account
2. Go to https://myaccount.google.com/apppasswords
3. Generate an app password for "Cold Mailer Pro"
4. Use this app password in your `.env` file

## Running the Application

### First Run
```bash
streamlit run main.py
```

### Accessing the Application
- Open your browser and navigate to: http://localhost:8501
- The application will automatically open in your default browser

## Troubleshooting Common Issues

### 1. LangChain Import Errors
If you see errors like "cannot import name 'content' from 'langchain_core.messages'":
```bash
pip install langchain==0.1.13 langchain-core==0.1.53 langchain-community==0.0.38 langchain-groq==0.0.1
```

### 2. ChromaDB Initialization Errors
If you see errors related to sentence-transformers:
```bash
pip install sentence-transformers
```

### 3. Port Conflicts
If the application fails to start due to port conflicts:
- Kill existing Python processes:
  ```bash
  taskkill /f /im python.exe
  ```
- Or specify a different port:
  ```bash
  streamlit run main.py --server.port 8502
  ```

### 4. Database Issues
If you encounter database errors:
1. Delete the existing database file: `data/portfolio.db`
2. Restart the application to recreate the database

## Application Pages

### 1. Dashboard
- Overview of your job applications
- Statistics and recent activity
- Quick navigation to other pages

### 2. Profile
- Set up your professional profile
- Enter your name, email, experience, and skills
- This information is used to personalize emails

### 3. Portfolio
- Add portfolio items (projects, achievements)
- These items are used to personalize your emails
- Semantic search capabilities powered by ChromaDB

### 4. Generate Email
- Enter job URLs to scrape job details
- AI-powered email generation based on job requirements
- Personalized content using your profile and portfolio

### 5. Email Tracking
- View all sent applications
- Track email status (Sent, Opened, Replied, No Response)
- Update application status manually

## Data Management

### Database Location
- SQLite database: `data/portfolio.db`
- ChromaDB vector store: `data/chroma/`

### Backup
To backup your data:
1. Copy the entire `data/` directory
2. Store in a safe location

### Reset
To reset the application:
1. Delete `data/portfolio.db`
2. Delete the contents of `data/chroma/`
3. Restart the application

## Security Considerations

1. **API Keys**: Never commit `.env` files to version control
2. **Email Credentials**: Use app passwords, not your main password
3. **Data Storage**: All data is stored locally on your machine
4. **Network Security**: The application runs locally and doesn't send data to external servers (except for LLM processing)

## Updating the Application

### Pull Latest Changes
```bash
git pull origin main
```

### Update Dependencies
```bash
pip install -r requirements.txt --upgrade
```

## Support

For issues not covered in this guide:
1. Check the error logs in the console
2. Refer to PROJECT_ERROR_LOG.txt for known issues
3. Ensure all dependencies are correctly installed
4. Verify your API keys and credentials are correct

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request