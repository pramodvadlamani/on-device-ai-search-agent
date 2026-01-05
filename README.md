# Email Search & Chat Agent

A fully local email search and conversational AI assistant that combines semantic search with LLM-powered queries. Search through your emails naturally and ask questions about their content - all running locally with no cloud dependencies.

## Features

- **Semantic Search**: Find emails by meaning, not just keywords
- **Conversational AI**: Ask natural language questions about your emails
- **Smart Filters**: Filter by sender, recipient, date range, and attachments
- **Conversation History**: Multi-turn conversations with context
- **Full Email View**: Click any result to see the complete email
- **100% Local**: All processing happens on your machine
- **Modular Architecture**: Easy to swap components (vector DB, LLM, etc.)

## Architecture

### Decoupled Components

```
Frontend (React) ←→ REST API ←→ Service Layer ←→ Vector Store (Chroma)
                                       ↓
                                  LLM Provider (LM Studio)
```

Each component is independently replaceable:
- **Frontend**: React, but could be CLI, mobile app, etc.
- **Vector Store**: Chroma, but could be Pinecone, Weaviate, FAISS, etc.
- **LLM Provider**: LM Studio, but could be Ollama, OpenAI, Claude, etc.
- **Email Format**: MBOX/EML, can add PST, IMAP, Gmail API, etc.

## Prerequisites

Before you begin, ensure you have:

1. **Python 3.9+** installed
2. **Node.js 18+** and npm installed
3. **LM Studio** installed and running
   - Download from: https://lmstudio.ai/
   - Load a model (e.g., Mistral 7B Instruct, Llama 2 13B Chat)
   - Start the local server (default: http://localhost:1234)
4. **Email data** in MBOX or EML format

## Installation

### 1. Clone or Navigate to Project

```bash
cd email-search-agent
```

### 2. Backend Setup

```bash
# Install Python dependencies
pip install -r backend/requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env with your settings (if needed)
# Default settings work for standard LM Studio setup
```

### 3. Frontend Setup

```bash
cd frontend
npm install
cd ..
```

## LM Studio Configuration

### 1. Install and Start LM Studio

1. Download LM Studio from https://lmstudio.ai/
2. Install and open the application

### 2. Load a Model

Recommended models:
- **For Chat**: Mistral 7B Instruct, Llama 2 13B Chat, or similar instruction-tuned models
- **For Embeddings**: Same model can be used if it supports embeddings API

To load a model:
1. Go to the "Discover" tab in LM Studio
2. Search for "Mistral 7B Instruct" or your preferred model
3. Download the model
4. Load it in the "Chat" tab

### 3. Start Local Server

1. Click on the "Local Server" tab in LM Studio
2. Click "Start Server"
3. Verify it's running at `http://localhost:1234`
4. Note: Keep LM Studio running while using the email agent

### 4. Test Connection (Optional)

```bash
# Test that LM Studio is accessible
curl http://localhost:1234/v1/models
```

## Email Data Preparation

### Exporting Emails

#### From Gmail:
1. Go to Google Takeout: https://takeout.google.com/
2. Select "Mail" only
3. Choose MBOX format
4. Download and extract the archive

#### From Apple Mail:
1. Select mailboxes to export
2. Mailbox → Export Mailbox
3. Saves as .mbox files

#### From Outlook:
- Export to PST, then use tools to convert to MBOX/EML
- Or export individual emails as .eml files

### Placing Email Files

```bash
# Place your email files in the data directory
mkdir -p data/emails

# Copy your MBOX or EML files
cp /path/to/your/emails/*.mbox data/emails/
# or
cp /path/to/your/emails/*.eml data/emails/
```

## Usage

### Quick Start (After Initial Setup)

If you've already set up the application and just need to restart it:

```bash
# Terminal 1: Start backend
./start-backend.sh

# Terminal 2: Start frontend
./start-frontend.sh
```

**Prerequisites for Quick Start:**
1. LM Studio must be running on http://localhost:1234
2. Both chat model and embedding model (text-embedding-nomic-embed-text-v1.5) must be loaded
3. Emails must already be ingested (see Step 1 below for first-time setup)

Then open http://localhost:5173 in your browser.

---

### First-Time Setup

### Step 1: Ingest Email Data

Before you can search, you need to load your emails into the vector database:

```bash
# Make sure LM Studio is running!

# Ingest from a directory (recommended)
python backend/ingestion/ingest.py --data-dir ./data/emails

# Or ingest a single file
python backend/ingestion/ingest.py --file ./data/emails/sample.mbox

# Check ingestion stats
python backend/ingestion/ingest.py --stats

# Clear all data (if needed)
python backend/ingestion/ingest.py --clear
```

**Note**: Ingestion generates embeddings using LM Studio, so it may take a few minutes depending on the number of emails.

### Step 2: Start Backend Server

**Option 1 - Using startup script (recommended):**
```bash
./start-backend.sh
```

**Option 2 - Manual start:**
```bash
# From project root
python backend/main.py

# Or with uvicorn directly
uvicorn backend.main:app --reload --host localhost --port 8000
```

The backend API will be available at http://localhost:8000

### Step 3: Start Frontend Development Server

Open a **new terminal window**.

**Option 1 - Using startup script (recommended):**
```bash
./start-frontend.sh
```

**Option 2 - Manual start:**
```bash
cd frontend
npm run dev
```

The web application will be available at http://localhost:5173

### Step 4: Use the Application

Open your browser to http://localhost:5173

#### Chat Mode:
- Ask natural language questions about your emails
- Examples:
  - "What emails did I receive about the Q4 project?"
  - "Summarize my conversations with john@example.com"
  - "Tell me about the implications of the merger proposal"
  - "What meetings do I have scheduled next week?"

#### Search Mode:
- Enter search queries to find relevant emails
- Use filters in the sidebar to narrow results
- Click any email to view the full content

## Configuration

### Environment Variables

Edit the `.env` file to customize settings:

```bash
# LM Studio Configuration
LM_STUDIO_BASE_URL=http://localhost:1234/v1
CHAT_MODEL_NAME=local-model
EMBEDDING_MODEL_NAME=local-model

# Vector Store
CHROMA_PERSIST_DIR=./data/chroma_db
COLLECTION_NAME=email_embeddings

# Search Settings
TOP_K_RESULTS=10
SIMILARITY_THRESHOLD=0.7
MAX_SNIPPET_LENGTH=500

# Server
BACKEND_PORT=8000
FRONTEND_PORT=5173
```

### Switching Components

#### Use a Different LLM (e.g., Ollama):

1. Create a new provider in `backend/llm/ollama_provider.py`
2. Implement the `LLMInterface`
3. Update `backend/config.py` to use it:

```python
def get_llm_provider():
    from backend.llm.ollama_provider import OllamaProvider
    return OllamaProvider(...)
```

#### Use a Different Vector Store (e.g., Pinecone):

1. Create implementation in `backend/data/pinecone_store.py`
2. Implement the `VectorStoreInterface`
3. Update `backend/config.py`

## Project Structure

```
email-search-agent/
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
│
├── backend/
│   ├── main.py                 # FastAPI app
│   ├── config.py               # Configuration & factories
│   ├── requirements.txt
│   │
│   ├── api/                    # API Layer (HTTP only)
│   │   ├── routes.py
│   │   ├── models.py
│   │   └── dependencies.py
│   │
│   ├── services/               # Business Logic
│   │   ├── search_service.py
│   │   ├── chat_service.py
│   │   └── filter_service.py
│   │
│   ├── data/                   # Vector Store Module
│   │   ├── vector_store_interface.py
│   │   └── chroma_store.py
│   │
│   ├── llm/                    # LLM Provider Module
│   │   ├── llm_interface.py
│   │   └── lm_studio_provider.py
│   │
│   └── ingestion/              # Email Ingestion (standalone)
│       ├── email_parser_interface.py
│       ├── mbox_parser.py
│       ├── eml_parser.py
│       └── ingest.py
│
├── frontend/                   # React Frontend
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       ├── components/
│       ├── hooks/
│       ├── services/
│       │   └── api.js          # API client
│       └── utils/
│
└── data/
    ├── emails/                 # Place MBOX/EML files here
    └── chroma_db/              # Vector DB (auto-created)
```

## API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

- `POST /api/search` - Semantic email search
- `POST /api/chat` - Conversational queries
- `GET /api/email/{id}` - Get full email
- `GET /api/health` - Health check

## Troubleshooting

### "Failed to get response from LM Studio"

- Ensure LM Studio is running
- Check that the server is started on port 1234
- Verify a model is loaded
- Test with: `curl http://localhost:1234/v1/models`

### "No emails found" after ingestion

- Check ingestion logs for errors
- Verify email files are in `data/emails/`
- Run `python backend/ingestion/ingest.py --stats` to check count
- Try clearing and re-ingesting: `--clear` then `--data-dir`

### Frontend can't connect to backend

- Ensure backend is running on port 8000
- Check CORS settings in `.env`
- Verify no firewall blocking localhost connections

### Slow search/chat responses

- Embeddings generation takes time for the first query
- Larger models are slower but more accurate
- Consider using a smaller/faster model in LM Studio
- Check your hardware (LLMs need decent CPU/GPU)

### "ModuleNotFoundError" in Python

- Ensure you've installed requirements: `pip install -r backend/requirements.txt`
- Activate virtual environment if using one
- Check Python version (3.9+ required)

## Development

### Running Tests

```bash
# Backend tests (when implemented)
pytest backend/tests/

# Frontend tests (when implemented)
cd frontend
npm test
```

### Code Structure

The project follows a **modular, decoupled architecture**:

- **Interfaces**: Abstract base classes define contracts
- **Implementations**: Concrete classes can be swapped
- **Dependency Injection**: Components receive dependencies
- **Service Layer**: Business logic independent of API/framework

This makes it easy to:
- Test components in isolation
- Replace implementations (swap LM Studio for OpenAI)
- Add new features (new email parsers, vector stores)
- Use components in different contexts (CLI, API, notebook)

## Future Enhancements

- [ ] Email threading/conversation grouping
- [ ] Attachment content search (PDF, DOCX)
- [ ] Multi-language support
- [ ] Fine-tuning on email data
- [ ] Export chat history
- [ ] Saved searches
- [ ] Email archiving strategy
- [ ] IMAP integration
- [ ] Gmail API integration
- [ ] Mobile app (React Native)

## Privacy & Security

- **100% Local**: All processing happens on your machine
- **No Cloud**: No data sent to external servers
- **Offline Capable**: Works without internet (after model download)
- **Your Data**: Emails never leave your computer

## Performance

- **Chroma**: Efficient for millions of vectors
- **Batch Processing**: Embeddings generated in batches
- **Caching**: LLM provider instance is cached
- **Metadata Indexing**: Fast filtering by date, sender, etc.

For large email datasets (100k+ emails):
- Consider batch ingestion
- Monitor disk space (vector embeddings)
- May need to shard by date/sender

## License

MIT License - feel free to use and modify as needed.

## Contributing

Contributions welcome! This project uses:
- Black for Python formatting
- ESLint/Prettier for JavaScript
- Type hints in Python
- JSDoc comments in JavaScript

## Support

For issues or questions:
1. Check this README and troubleshooting section
2. Review LM Studio documentation
3. Check application logs (backend console, browser console)
4. Open an issue on the project repository

## Acknowledgments

- **LM Studio** for making local LLMs accessible
- **Chroma** for excellent local vector database
- **FastAPI** for modern Python API framework
- **React** and **Vite** for frontend development
