# Email Search & Chat Agent - Development Plan

## Project Overview
A fully local email search and chat agent that combines semantic search with LLM-powered conversational queries. All processing runs locally with no cloud dependencies.

**Key Design Principle: Modular & Decoupled Architecture**
Each component is independently replaceable with clear interfaces.

---

## Requirements Summary

### Core Requirements
- **Fully local execution**: No cloud services or external APIs
- **LLM**: LM Studio for both chat and embeddings generation
- **Email data**: Parse MBOX/EML format files
- **Search capabilities**:
  - Semantic search (e.g., "ecommerce IPOs")
  - Conversational queries (e.g., "tell me about the implications of pre-IPO investing")
- **Interface**: Web application with chat UI
- **Output**: Relevant email snippets + links to full email content

### Email Fields (Extended)
- Subject, Sender, Date, Body, Recipients, CC, Attachments info

### Additional Features
- Conversation history, Filters (date range, sender)

---

## Architecture - Decoupled Components

### Component Diagram
```
┌─────────────────┐
│    Frontend     │ ← React app, communicates via REST API only
│   (React/Vite)  │ ← Can be replaced with CLI, mobile app, etc.
└────────┬────────┘
         │ HTTP/REST
         │
┌────────▼────────┐
│   API Layer     │ ← FastAPI routes, request/response models
│   (FastAPI)     │ ← Defines contract, no business logic
└────────┬────────┘
         │
┌────────▼────────────┐
│  Service Layer      │ ← Business logic (search, chat, filters)
│  (Pure Python)      │ ← Independent of API framework
└────┬────────┬───────┘
     │        │
     │        └──────────────┐
     │                       │
┌────▼──────────┐   ┌────────▼──────────┐
│  Vector Store │   │   LLM Provider    │
│  Interface    │   │   Interface       │
│  (Abstract)   │   │   (Abstract)      │
└────┬──────────┘   └────────┬──────────┘
     │                       │
┌────▼──────────┐   ┌────────▼──────────┐
│ Chroma        │   │  LM Studio        │
│ Implementation│   │  Implementation   │
└───────────────┘   └───────────────────┘
     ▲
     │
┌────┴──────────┐
│ Email Parser  │ ← Independent ingestion module
│ (MBOX/EML)    │ ← Can run standalone
└───────────────┘
```

---

## 1. Frontend Module (Independent)

### Interface Contract: REST API
The frontend **only** knows about HTTP endpoints. It has zero knowledge of:
- Vector databases
- LLM providers
- Email storage format
- Python backend implementation

### API Contract (OpenAPI spec)
```yaml
# This is the ONLY contract between frontend and backend

POST /api/search
  Request: { query: string, filters?: object }
  Response: { results: EmailSnippet[] }

POST /api/chat
  Request: { message: string, history: Message[], filters?: object }
  Response: { response: string, sources: EmailSnippet[] }

GET /api/email/{id}
  Request: { id: string }
  Response: { email: EmailFull }

POST /api/filters/search
  Request: { filters: FilterCriteria }
  Response: { results: EmailSnippet[] }

GET /api/health
  Response: { status: string, services: object }
```

### Frontend Tech Stack
- React + Vite (can be swapped for Vue, Svelte, Angular, etc.)
- Axios for API calls (can be swapped for any HTTP client)
- Tailwind CSS (can be swapped for any styling solution)

### Frontend is Replaceable With:
- CLI tool using the same API
- Mobile app (React Native, Flutter)
- Jupyter notebook
- Slack bot
- Browser extension

---

## 2. API Layer (FastAPI) - Interface Only

### Responsibility
- HTTP request/response handling
- Input validation (Pydantic models)
- Error handling and status codes
- CORS, authentication (if needed)
- **NO business logic**

### Files
```
backend/api/
├── routes.py           # Endpoint definitions only
├── models.py           # Pydantic request/response schemas
└── dependencies.py     # Dependency injection setup
```

### Example (routes.py)
```python
# API layer ONLY handles HTTP - delegates to service layer

@app.post("/api/search")
async def search_emails(request: SearchRequest):
    # Just call service layer - no logic here
    results = search_service.search(
        query=request.query,
        filters=request.filters
    )
    return SearchResponse(results=results)
```

### API Layer is Replaceable With:
- GraphQL (Strawberry, Ariadne)
- gRPC
- WebSocket server
- Flask, Django, etc.

---

## 3. Service Layer (Core Business Logic)

### Responsibility
- Search orchestration
- Chat orchestration
- Filter application
- Result ranking and formatting
- **NO knowledge of HTTP, FastAPI, or web frameworks**
- **Depends on interfaces, not implementations**

### Files
```
backend/services/
├── search_service.py      # Search logic
├── chat_service.py        # Chat orchestration
├── filter_service.py      # Filter logic
└── email_service.py       # Email retrieval
```

### Example (search_service.py)
```python
# Service layer uses INTERFACES - doesn't know about Chroma or LM Studio

class SearchService:
    def __init__(
        self,
        vector_store: VectorStoreInterface,  # Interface!
        embedder: EmbeddingInterface         # Interface!
    ):
        self.vector_store = vector_store
        self.embedder = embedder

    def search(self, query: str, filters: dict) -> list:
        # Business logic - no HTTP, no Chroma specifics
        embedding = self.embedder.embed(query)
        results = self.vector_store.search(embedding, top_k=10)
        filtered = self._apply_filters(results, filters)
        return self._format_snippets(filtered)
```

### Service Layer Can Be:
- Used by FastAPI (current)
- Used by Flask, Django, etc.
- Used by CLI tool
- Imported into Jupyter notebook
- Unit tested without any web framework

---

## 4. Vector Store Module (Abstraction + Implementation)

### Interface (Abstract Base Class)
```python
# backend/data/vector_store_interface.py

from abc import ABC, abstractmethod

class VectorStoreInterface(ABC):
    """Abstract interface - can be implemented by any vector DB"""

    @abstractmethod
    def add_documents(self, docs: list, embeddings: list, metadata: list):
        """Add documents to the store"""
        pass

    @abstractmethod
    def search(self, query_embedding: list, top_k: int, filters: dict) -> list:
        """Search for similar documents"""
        pass

    @abstractmethod
    def get_document(self, doc_id: str) -> dict:
        """Retrieve a specific document"""
        pass

    @abstractmethod
    def delete_documents(self, doc_ids: list):
        """Delete documents"""
        pass
```

### Chroma Implementation
```python
# backend/data/chroma_store.py

class ChromaVectorStore(VectorStoreInterface):
    """Chroma-specific implementation"""

    def __init__(self, persist_dir: str):
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection("emails")

    def add_documents(self, docs, embeddings, metadata):
        # Chroma-specific code here
        pass

    def search(self, query_embedding, top_k, filters):
        # Chroma-specific code here
        pass
```

### Files
```
backend/data/
├── vector_store_interface.py    # Abstract interface
├── chroma_store.py               # Chroma implementation
├── pinecone_store.py             # (Alternative) Pinecone implementation
└── weaviate_store.py             # (Alternative) Weaviate implementation
```

### Swappable Implementations
You can create implementations for:
- Pinecone (cloud)
- Weaviate (local or cloud)
- Qdrant (local or cloud)
- FAISS (local, no server)
- Milvus
- PostgreSQL with pgvector

**To switch**: Just change one line in `config.py`:
```python
# Use Chroma
vector_store = ChromaVectorStore(persist_dir="./data/chroma_db")

# Switch to Pinecone (just change one line!)
# vector_store = PineconeVectorStore(api_key="...", index_name="emails")
```

---

## 5. LLM Provider Module (Abstraction + Implementation)

### Interface (Abstract Base Class)
```python
# backend/llm/llm_interface.py

from abc import ABC, abstractmethod

class LLMInterface(ABC):
    """Abstract interface - can be implemented by any LLM provider"""

    @abstractmethod
    def chat(self, messages: list, temperature: float) -> str:
        """Send chat messages, get response"""
        pass

    @abstractmethod
    def embed(self, text: str) -> list:
        """Generate embedding for text"""
        pass

    @abstractmethod
    def embed_batch(self, texts: list) -> list:
        """Generate embeddings for multiple texts"""
        pass
```

### LM Studio Implementation
```python
# backend/llm/lm_studio_provider.py

class LMStudioProvider(LLMInterface):
    """LM Studio-specific implementation via OpenAI-compatible API"""

    def __init__(self, base_url: str, model_name: str):
        self.client = OpenAI(base_url=base_url, api_key="lm-studio")
        self.model = model_name

    def chat(self, messages, temperature=0.7):
        # LM Studio API call
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content

    def embed(self, text):
        # LM Studio embeddings API call
        response = self.client.embeddings.create(
            model=self.model,
            input=text
        )
        return response.data[0].embedding
```

### Files
```
backend/llm/
├── llm_interface.py              # Abstract interface
├── lm_studio_provider.py         # LM Studio implementation
├── ollama_provider.py            # (Alternative) Ollama
├── openai_provider.py            # (Alternative) OpenAI
└── anthropic_provider.py         # (Alternative) Claude
```

### Swappable Implementations
You can create implementations for:
- Ollama (local)
- OpenAI (cloud)
- Anthropic Claude (cloud)
- Hugging Face (local or cloud)
- vLLM (local)
- Text Generation WebUI

**To switch**: Just change one line in `config.py`:
```python
# Use LM Studio
llm_provider = LMStudioProvider(base_url="http://localhost:1234/v1", model="local")

# Switch to Ollama (just change one line!)
# llm_provider = OllamaProvider(base_url="http://localhost:11434", model="mistral")

# Switch to OpenAI (just change one line!)
# llm_provider = OpenAIProvider(api_key="sk-...", model="gpt-4")
```

---

## 6. Email Parser Module (Standalone)

### Interface
```python
# backend/ingestion/email_parser_interface.py

from abc import ABC, abstractmethod

class EmailParserInterface(ABC):
    """Abstract interface for parsing different email formats"""

    @abstractmethod
    def parse_file(self, file_path: str) -> list:
        """Parse email file, return list of email dicts"""
        pass
```

### Implementations
```python
# backend/ingestion/mbox_parser.py
class MBOXParser(EmailParserInterface):
    def parse_file(self, file_path):
        # MBOX-specific parsing
        pass

# backend/ingestion/eml_parser.py
class EMLParser(EmailParserInterface):
    def parse_file(self, file_path):
        # EML-specific parsing
        pass
```

### Files
```
backend/ingestion/
├── email_parser_interface.py    # Abstract interface
├── mbox_parser.py                # MBOX implementation
├── eml_parser.py                 # EML implementation
├── ingest.py                     # Orchestration script
└── embeddings_generator.py       # Uses LLMInterface
```

### Key Feature: Standalone Executable
The ingestion module can run **completely independently**:

```bash
# Run ingestion without starting the web app
python backend/ingestion/ingest.py \
  --data-dir ./data/emails \
  --vector-store chroma \
  --llm-provider lm-studio
```

### Swappable Email Sources
- MBOX files (Gmail export)
- EML files (individual emails)
- PST files (Outlook) - future implementation
- IMAP connection - future implementation
- Gmail API - future implementation

---

## 7. Configuration & Dependency Injection

### Central Configuration
```python
# backend/config.py

from backend.data.chroma_store import ChromaVectorStore
from backend.llm.lm_studio_provider import LMStudioProvider

class Config:
    # LLM Configuration
    LM_STUDIO_BASE_URL = os.getenv("LM_STUDIO_BASE_URL", "http://localhost:1234/v1")
    CHAT_MODEL = os.getenv("CHAT_MODEL", "local-model")

    # Vector Store Configuration
    VECTOR_STORE_TYPE = os.getenv("VECTOR_STORE_TYPE", "chroma")
    CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./data/chroma_db")

    @staticmethod
    def get_vector_store():
        """Factory method - easy to swap implementations"""
        if Config.VECTOR_STORE_TYPE == "chroma":
            return ChromaVectorStore(Config.CHROMA_PERSIST_DIR)
        elif Config.VECTOR_STORE_TYPE == "pinecone":
            return PineconeVectorStore(...)  # Future
        # Add more as needed

    @staticmethod
    def get_llm_provider():
        """Factory method - easy to swap implementations"""
        return LMStudioProvider(
            base_url=Config.LM_STUDIO_BASE_URL,
            model_name=Config.CHAT_MODEL
        )
```

### Dependency Injection in API
```python
# backend/api/dependencies.py

from backend.config import Config
from backend.services.search_service import SearchService

def get_search_service():
    """Dependency injection - service layer doesn't know about FastAPI"""
    vector_store = Config.get_vector_store()
    llm_provider = Config.get_llm_provider()
    return SearchService(vector_store, llm_provider)
```

---

## Independent Testing

### Because components are decoupled, each can be tested independently:

### 1. Test Vector Store (without LLM, without API)
```python
# tests/test_vector_store.py

def test_chroma_store():
    store = ChromaVectorStore(persist_dir="./test_data")
    store.add_documents(
        docs=["test email"],
        embeddings=[[0.1, 0.2, 0.3]],
        metadata=[{"subject": "test"}]
    )
    results = store.search(query_embedding=[0.1, 0.2, 0.3], top_k=1)
    assert len(results) == 1
```

### 2. Test LLM Provider (without Vector Store, without API)
```python
# tests/test_llm_provider.py

def test_lm_studio_chat():
    llm = LMStudioProvider(base_url="http://localhost:1234/v1", model="test")
    response = llm.chat([{"role": "user", "content": "Hello"}])
    assert isinstance(response, str)
```

### 3. Test Service Layer (with mocks, without API)
```python
# tests/test_search_service.py

def test_search_service():
    # Mock the dependencies
    mock_vector_store = MockVectorStore()
    mock_llm = MockLLMProvider()

    service = SearchService(mock_vector_store, mock_llm)
    results = service.search(query="test", filters={})

    assert len(results) > 0
    # No FastAPI, no real Chroma, no real LLM needed!
```

### 4. Test Email Parser (completely standalone)
```python
# tests/test_email_parser.py

def test_mbox_parser():
    parser = MBOXParser()
    emails = parser.parse_file("./test_data/sample.mbox")
    assert len(emails) > 0
    assert "subject" in emails[0]
```

### 5. Test API Layer (with mocked services)
```python
# tests/test_api.py

def test_search_endpoint():
    # Mock the service layer
    app.dependency_overrides[get_search_service] = lambda: MockSearchService()

    response = client.post("/api/search", json={"query": "test"})
    assert response.status_code == 200
```

---

## File Structure (Updated with Interfaces)

```
email-search-agent/
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
│
├── backend/
│   ├── main.py                    # FastAPI app initialization
│   ├── config.py                  # Configuration & factories
│   ├── requirements.txt
│   │
│   ├── api/                       # API LAYER (HTTP only)
│   │   ├── __init__.py
│   │   ├── routes.py              # Endpoint definitions
│   │   ├── models.py              # Pydantic schemas
│   │   └── dependencies.py        # Dependency injection
│   │
│   ├── services/                  # SERVICE LAYER (business logic)
│   │   ├── __init__.py
│   │   ├── search_service.py      # Search orchestration
│   │   ├── chat_service.py        # Chat orchestration
│   │   ├── filter_service.py      # Filter logic
│   │   └── email_service.py       # Email retrieval
│   │
│   ├── data/                      # VECTOR STORE MODULE
│   │   ├── __init__.py
│   │   ├── vector_store_interface.py    # Abstract interface
│   │   ├── chroma_store.py              # Chroma implementation
│   │   └── [other_store].py             # Future implementations
│   │
│   ├── llm/                       # LLM PROVIDER MODULE
│   │   ├── __init__.py
│   │   ├── llm_interface.py             # Abstract interface
│   │   ├── lm_studio_provider.py        # LM Studio implementation
│   │   └── [other_provider].py          # Future implementations
│   │
│   └── ingestion/                 # EMAIL INGESTION MODULE (standalone)
│       ├── __init__.py
│       ├── email_parser_interface.py    # Abstract interface
│       ├── mbox_parser.py               # MBOX implementation
│       ├── eml_parser.py                # EML implementation
│       ├── embeddings_generator.py      # Uses LLM interface
│       └── ingest.py                    # Main ingestion script
│
├── frontend/                      # FRONTEND MODULE (independent)
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── index.html
│   │
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       ├── App.css
│       ├── index.css
│       │
│       ├── components/
│       │   ├── ChatInterface.jsx
│       │   ├── MessageList.jsx
│       │   ├── MessageInput.jsx
│       │   ├── EmailCard.jsx
│       │   ├── EmailModal.jsx
│       │   ├── FilterSidebar.jsx
│       │   └── Header.jsx
│       │
│       ├── hooks/
│       │   ├── useChat.js
│       │   └── useSearch.js
│       │
│       ├── services/
│       │   └── api.js              # API client (only knows REST endpoints)
│       │
│       └── utils/
│           ├── dateFormatter.js
│           └── textHighlight.js
│
├── tests/                         # INDEPENDENT TESTS
│   ├── test_vector_store.py
│   ├── test_llm_provider.py
│   ├── test_search_service.py
│   ├── test_email_parser.py
│   └── test_api.py
│
└── data/
    ├── emails/                    # Input: MBOX/EML files
    └── chroma_db/                 # Output: Vector DB (auto-created)
```

---

## Decoupling Benefits Summary

### ✅ Frontend Decoupling
- Can replace React with any other framework
- Can build CLI, mobile app, or browser extension
- Only depends on REST API contract

### ✅ API Layer Decoupling
- Can replace FastAPI with Flask, Django, GraphQL, gRPC
- Service layer has zero web framework dependencies
- Easy to test API separately from business logic

### ✅ Service Layer Decoupling
- Pure Python business logic
- Can be used by any interface (web, CLI, notebook)
- Easy to unit test with mocks

### ✅ Vector Store Decoupling
- Can switch from Chroma to Pinecone/Weaviate/FAISS
- Change one line in config.py
- Service layer doesn't know which DB is used

### ✅ LLM Provider Decoupling
- Can switch from LM Studio to Ollama/OpenAI/Claude
- Change one line in config.py
- Service layer doesn't know which LLM is used

### ✅ Email Parser Decoupling
- Standalone ingestion script
- Can add new email formats easily
- Runs independently of web app

---

## Implementation Order

### Phase 1: Interfaces & Core Structure (30 min)
1. Create project structure
2. Define all interfaces (abstract classes)
3. Set up configuration and factories
4. Create skeleton implementations

### Phase 2: Data Layer (2-3 hours)
1. Implement ChromaVectorStore
2. Implement LMStudioProvider
3. Test independently (no web framework)

### Phase 3: Email Ingestion (2-3 hours)
1. Implement MBOX/EML parsers
2. Create ingestion script
3. Test standalone (without web app)

### Phase 4: Service Layer (2 hours)
1. Implement SearchService
2. Implement ChatService
3. Test with mocks (no real DB/LLM)

### Phase 5: API Layer (1 hour)
1. Create FastAPI routes
2. Set up dependency injection
3. Test endpoints with mocked services

### Phase 6: Frontend (3-4 hours)
1. Set up React + Vite + Tailwind
2. Create API client (services/api.js)
3. Build UI components
4. Connect to backend API

### Phase 7: Integration & Testing (1-2 hours)
1. End-to-end testing
2. Run with real data
3. Performance tuning

### Phase 8: Documentation (1 hour)
1. README with setup instructions
2. API documentation
3. Configuration guide

**Total: ~12-16 hours**

---

## Next Steps

1. ✅ Review decoupling architecture
2. ✅ Confirm this approach works for your needs
3. ⏭️ Proceed with implementation

Would you like to proceed with this plan?