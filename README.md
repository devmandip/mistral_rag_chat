# Mistral RAG Chat

A secure, production-ready RAG (Retrieval-Augmented Generation) chat application powered by Mistral LLM and FastAPI.

## Features

- 🤖 **Mistral LLM Integration**: Streaming chat responses with context awareness
- 📄 **Document Ingestion**: Upload and process PDF documents for RAG
- 🔍 **Vector Search**: FAISS-powered semantic search for relevant context
- 🌐 **Web UI**: Modern, responsive chat interface with real-time streaming
- 🚀 **FastAPI Backend**: High-performance async API with automatic documentation
- 🔒 **Secure Architecture**: CORS-enabled, input validation, and error handling

## Project Structure

```
mistral_rag_chat/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app
│   │   ├── config.py            # Global config
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── chat.py          # Streaming chat endpoint
│   │   │   └── ingest.py        # PDF ingestion endpoint
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── llm_service.py   # Ollama streaming
│   │   │   └── rag_service.py   # RAG pipeline
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── chat.py
│   │   │   └── ingest.py
│   │   ├── core/
│   │   │   └── logging.py
│   │   └── db/
│   │       ├── __init__.py
│   │       └── vector_store.py  # FAISS DB
│   └── run.py
│
├── data/
│   ├── documents/               # Uploaded PDFs
│   └── vector_store/            # FAISS index (created automatically)
│
├── ui/
│   └── index.html               # Streaming chat UI
│
├── venv/                        # Python virtual environment
├── requirements.txt
├── test_config.py              # Configuration test script
├── test_pdf_upload.py          # PDF upload test script
└── README.md
```

## Prerequisites

### Required Software
- **Python 3.9+** (check with `python --version`)
- **macOS/Linux/Windows** (tested on macOS)

### Required Models & Services
- **[Ollama](https://ollama.ai/)** - Local LLM runtime
- **Mistral Model** - Downloaded via Ollama

## Quick Start Installation

### Step 1: Install Ollama (Required First)
```bash
# On macOS
brew install ollama

# Alternative: Download from website
# Visit https://ollama.ai/download and download the macOS installer

# Start Ollama service
ollama serve

# In another terminal, download the Mistral model
ollama pull mistral
```

### Step 2: Setup Python Environment
```bash
# Navigate to project directory
cd /path/to/mistral_rag_chat

# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
# venv\Scripts\activate    # On Windows

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Verify Installation
```bash
# Test configuration
python test_config.py

# Test PDF upload components
python test_pdf_upload.py
```

### Step 4: Start the Application
```bash
# Make sure Ollama is running in another terminal
ollama serve

# Start the backend server
cd backend
python run.py
```

### Step 5: Access the Application
- **Web Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Configuration

### Default Configuration
The application uses sensible defaults and works out-of-the-box. Key settings:

- **API Host**: `0.0.0.0` (accessible from any network interface)
- **API Port**: `8000`
- **Ollama URL**: `http://localhost:11434` (default Ollama port)
- **Model**: `mistral` (7B parameter model)
- **Documents Path**: `../data/documents` (relative to backend directory)
- **Vector Store Path**: `./data/vector_store` (relative to backend directory)

### Optional: Custom Configuration
Create a `.env` file in the backend directory to override defaults:

```env
# Server Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
MODEL_NAME=mistral

# Data Paths (relative to backend directory)
VECTOR_STORE_PATH=./data/vector_store
DOCUMENTS_PATH=../data/documents

# Processing Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Logging
LOG_LEVEL=INFO
```

### Troubleshooting Configuration
If you encounter path issues:
1. Run `python test_config.py` to verify paths are correct
2. Check that directories exist: `ls -la data/`
3. Ensure backend runs from the correct directory

## Running the Application

1. **Start the FastAPI backend**:
   ```bash
   cd backend
   python run.py
   ```

2. **Open your browser** and navigate to `http://localhost:8000`

The API documentation will be available at `http://localhost:8000/docs`

## Usage Guide

### Web Interface (Recommended)

1. **Open Browser**: Navigate to http://localhost:8000
2. **Upload Documents**:
   - Click "📄 Upload PDF Documents"
   - Select one or more PDF files
   - Wait for confirmation message
3. **Start Chatting**:
   - Type your question in the input field
   - The AI will use uploaded documents as context
   - Responses stream in real-time

### API Usage Examples

#### Health Check
```bash
curl http://localhost:8000/health
# Response: {"status": "healthy", "service": "mistral-rag-chat"}
```

#### Upload PDF Documents
```bash
# Single file
curl -X POST "http://localhost:8000/api/ingest/documents" \
  -F "files=@/path/to/your/document.pdf"

# Multiple files
curl -X POST "http://localhost:8000/api/ingest/documents" \
  -F "files=@document1.pdf" \
  -F "files=@document2.pdf"

# Expected response:
# {"message": "Successfully ingested 2 documents", "files_ingested": ["document1.pdf", "document2.pdf"]}
```

#### List Uploaded Documents
```bash
curl http://localhost:8000/api/ingest/documents
# Response: {"documents": ["document1.pdf", "document2.pdf"]}
```

#### Chat with Context (Streaming)
```bash
curl -X POST "http://localhost:8000/api/chat/stream" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the main points in the document?",
    "conversation_history": []
  }'
```

#### Chat without Streaming
```bash
curl -X POST "http://localhost:8000/api/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Summarize the key findings",
    "conversation_history": []
  }'
```

#### Delete Document
```bash
curl -X DELETE "http://localhost:8000/api/ingest/documents/document1.pdf"
# Response: {"message": "Document document1.pdf deleted successfully"}
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serve the web UI |
| `GET` | `/health` | Health check endpoint |
| `GET` | `/docs` | Interactive API documentation (Swagger UI) |
| `POST` | `/api/chat/stream` | Streaming chat with RAG context |
| `POST` | `/api/chat/` | Non-streaming chat with RAG context |
| `POST` | `/api/ingest/documents` | Upload PDF documents |
| `GET` | `/api/ingest/documents` | List all uploaded documents |
| `DELETE` | `/api/ingest/documents/{filename}` | Delete a specific document |

## Troubleshooting

### Common Issues & Solutions

#### 1. "Connection refused" to Ollama
```
Error: Cannot connect to host localhost:11434
```
**Solution**:
```bash
# Start Ollama
ollama serve

# In another terminal, verify it's running
curl http://localhost:11434/api/tags
```

#### 2. PDF Upload Returns 500 Error
```
"detail": "[Errno 2] No such file or directory: './data/documents/...'"
```
**Solution**: Backend path configuration issue (already fixed in current version)

#### 3. "Address already in use" Error
```
ERROR: [Errno 48] Address already in use
```
**Solution**:
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or find and kill the process
ps aux | grep "python run.py" | grep -v grep | awk '{print $2}' | xargs kill -9
```

#### 4. Sentence Transformer Model Download Issues
If embeddings fail to load, the system falls back to hash-based embeddings with a warning.

#### 5. Test Scripts
Run diagnostic scripts:
```bash
# Test configuration
python test_config.py

# Test PDF processing components
python test_pdf_upload.py
```

#### 6. Clear Cache (if code changes don't take effect)
```bash
# Clear Python bytecode cache
find . -name "*.pyc" -delete
find . -name "__pycache__" -type d -exec rm -rf {} +

# Restart the backend
cd backend && python run.py
```

### Performance Notes
- **First run**: Model downloads may take time
- **Memory usage**: Mistral 7B requires ~4GB RAM
- **Storage**: Vector store grows with uploaded documents
- **PDF processing**: Large PDFs may take longer to process

## Development & Testing

### Running Tests
```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_chat.py
```

### Diagnostic Scripts
```bash
# Test configuration and paths
python test_config.py

# Test PDF upload components
python test_pdf_upload.py
```

### Code Formatting
```bash
# Format Python code
black .

# Sort imports
isort .

# Type checking (if mypy configured)
mypy .
```

### API Documentation
When the server is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

### Manual Testing
```bash
# Test health endpoint
curl http://localhost:8000/health

# Test document upload
curl -X POST "http://localhost:8000/api/ingest/documents" \
  -F "files=@sample.pdf"

# Test chat (after uploading documents)
curl -X POST "http://localhost:8000/api/chat/stream" \
  -H "Content-Type: application/json" \
  -d '{"message": "What is this document about?", "conversation_history": []}'
```

## Architecture Overview

### Core Components

- **FastAPI**: High-performance async web framework
- **Ollama**: Local LLM runtime for Mistral model
- **FAISS**: Efficient vector similarity search and indexing
- **Sentence Transformers**: Text embedding generation (`all-MiniLM-L6-v2`)
- **PDF Processing**: `pdfplumber` (preferred) or `PyPDF2` for text extraction

### Data Flow Architecture

#### Document Processing Pipeline
```
PDF Upload → Text Extraction → Text Chunking → Embedding Generation → FAISS Index → Storage
```

#### Query Processing Pipeline
```
User Query → Query Embedding → FAISS Search → Context Retrieval → LLM Generation → Streaming Response
```

### RAG Pipeline Details

1. **Document Ingestion**:
   - PDF files uploaded via API/web interface
   - Text extracted using pdfplumber/PyPDF2
   - Text split into overlapping chunks (1000 chars, 200 overlap)

2. **Embedding Generation**:
   - Text chunks converted to 384-dimensional vectors
   - Uses `sentence-transformers` with `all-MiniLM-L6-v2` model
   - Fallback to hash-based embeddings if model unavailable

3. **Vector Storage**:
   - Embeddings stored in FAISS index for fast similarity search
   - Index persisted to disk (`backend/data/vector_store/`)
   - Supports incremental additions and deletions

4. **Query Processing**:
   - User queries embedded using same model
   - FAISS performs cosine similarity search
   - Top-k most relevant chunks retrieved (default k=5)

5. **Context Retrieval**:
   - Relevant document chunks combined with metadata
   - Context formatted with source document information

6. **Response Generation**:
   - Context + query sent to Mistral via Ollama
   - Streaming responses supported for real-time UX
   - Conversation history maintained for context

### Directory Structure Details

```
data/
├── documents/          # Raw PDF files
│   └── *.pdf
└── vector_store/       # FAISS index (backend-relative)
    ├── faiss_index.idx
    └── store.json      # Document metadata
```

### Error Handling & Resilience

- **PDF Processing**: Graceful fallback between libraries
- **Model Loading**: Fallback embeddings if transformers unavailable
- **Network Issues**: Connection retry logic for Ollama
- **File Operations**: Comprehensive error handling for I/O operations

## Security & Production Notes

### Security Features
- Input validation using Pydantic models
- CORS configuration (restrict origins in production)
- File type validation for PDF uploads only
- Error handling without exposing sensitive information
- Request/response logging for monitoring

### Production Deployment Checklist
- [ ] Set secure environment variables
- [ ] Configure CORS for specific domains
- [ ] Add rate limiting and authentication
- [ ] Use reverse proxy (nginx/Caddy)
- [ ] Enable HTTPS/TLS
- [ ] Set up monitoring and alerts
- [ ] Configure log aggregation
- [ ] Set up backups for vector store

### Environment Variables for Production
```env
# Security
API_HOST=127.0.0.1  # Bind to localhost behind reverse proxy
CORS_ORIGINS=https://yourdomain.com

# Performance
CHUNK_SIZE=500     # Smaller chunks for better retrieval
CHUNK_OVERLAP=100

# Monitoring
LOG_LEVEL=WARNING  # Reduce log verbosity
```

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes and add tests
4. Run tests: `pytest`
5. Format code: `black . && isort .`
6. Commit changes: `git commit -am 'Add new feature'`
7. Push to branch: `git push origin feature/your-feature`
8. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support & Issues

- **Documentation**: Check this README and API docs at `/docs`
- **Issues**: Report bugs or request features on GitHub
- **Discussions**: Join community discussions for help and ideas

---

**Happy chatting with your documents! 🤖📄**
