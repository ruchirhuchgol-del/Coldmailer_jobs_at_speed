# Cold Mailer Pro

An AI-powered cold email generation and tracking system that helps job seekers create personalized outreach emails using LLMs, store embeddings in ChromaDB for semantic retrieval, and manage their job applications through a Streamlit-based UI.

## Features

- **AI-Powered Email Generation**: Automatically generate personalized cold emails using LLMs (Groq API)
- **Portfolio Management**: Store and manage your portfolio items with semantic search capabilities
- **Email Tracking**: Track sent emails and their responses
- **Dashboard**: View application statistics and recent activity
- **Profile Management**: Store your professional profile information

## Technology Stack

- **Frontend/UI**: Streamlit
- **LLM Framework**: LangChain with Groq API
- **Vector Database**: ChromaDB
- **Embeddings Model**: sentence-transformers
- **Database ORM**: SQLAlchemy
- **Database**: SQLite

## Prerequisites

- Python 3.8+
- Groq API key
- Email account with app password (for Gmail, enable 2FA and generate an app password)

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd cold-mailer-pro
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install additional required packages:
   ```bash
   pip install sentence-transformers
   ```

## Configuration

1. Copy the example environment file:
   ```bash
   cp cold_mailer/config/.env.example cold_mailer/config/.env
   ```

2. Update the `.env` file with your credentials:
   - `GROQ_API_KEY`: Your Groq API key
   - `SENDER_EMAIL`: Your email address
   - `SENDER_PASSWORD`: Your email app password

## Usage

Run the application:
```bash
streamlit run main.py
```

Access the application through your browser at `http://localhost:8501`

## Project Structure

```
cold_mailer/
├── config/          # Configuration files
├── core/            # Business logic
├── db/              # Database models and vector store
├── ui/              # Streamlit interface
│   ├── pages/       # Individual page modules
│   └── components.py # Shared UI components
└── utils/           # Utility functions
```

## Pages

1. **Dashboard**: Overview of your applications and statistics
2. **Profile**: Manage your professional profile
3. **Portfolio**: Add and manage portfolio items
4. **Generate Email**: Create personalized cold emails
5. **Email Tracking**: Track sent emails and their status

## Development

To run tests:
```bash
python -m pytest tests/
```

## Troubleshooting

If you encounter issues with LangChain imports, try:
```bash
pip install langchain==0.1.13 langchain-core==0.1.53 langchain-community==0.0.38 langchain-groq==0.0.1
```

If you encounter issues with ChromaDB, ensure sentence-transformers is installed:
```bash
pip install sentence-transformers
```