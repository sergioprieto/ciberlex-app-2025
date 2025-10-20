# Ciberlex RAG Chatbot - Architecture Documentation

## Overview

**Ciberlex App 2025** is a Retrieval-Augmented Generation (RAG) chatbot designed for Microsoft Teams that enables users to query technical course syllabi using natural language in Spanish. The system combines document retrieval with AI-powered response generation to provide accurate, context-aware answers.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           USER INTERFACES                               │
├─────────────────────────────┬───────────────────────────────────────────┤
│   Flask REST API            │     Bot Framework Server                  │
│   (app.py)                  │     (app_teams.py)                        │
│   - Simple HTTP testing     │     - Microsoft Teams integration         │
│   - cURL/Postman            │     - Bot Framework Emulator              │
│   - Development mode        │     - Production deployment               │
└──────────────┬──────────────┴──────────────┬────────────────────────────┘
               │                              │
               └──────────────┬───────────────┘
                              ▼
               ┌──────────────────────────────┐
               │      BOT HANDLER LOGIC       │
               │      (bot_handler.py)        │
               ├──────────────────────────────┤
               │  • Message processing        │
               │  • Welcome messages          │
               │  • RAG pipeline coordinator  │
               │  • Error handling            │
               └──────────┬───────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
        ▼                 ▼                 ▼
┌───────────────┐ ┌──────────────┐ ┌──────────────────┐
│   PINECONE    │ │    OPENAI    │ │    DOCUMENT      │
│   VECTOR DB   │ │    GPT-4o    │ │   PROCESSOR      │
├───────────────┤ ├──────────────┤ ├──────────────────┤
│ • Retrieval   │ │ • Generation │ │ • Text extract   │
│ • Similarity  │ │ • Embeddings │ │ • Chunking       │
│ • Top-K docs  │ │ • Responses  │ │ • Indexing       │
└───────────────┘ └──────────────┘ └──────────────────┘
```

## Core Components

### 1. User Interface Layer

#### Flask API (`app.py`) - 102 lines
**Purpose:** Simple REST API for development and testing

**Key Features:**
- HTTP endpoint on port 3978
- JSON request/response format
- Direct RAG pipeline implementation
- Health check endpoint

**Endpoints:**
- `GET /` - Health check
- `POST /api/messages` - Process user queries

**Use Cases:**
- Quick testing with cURL or Postman
- API integration testing
- Development debugging

#### Bot Framework Server (`app_teams.py`) - 82 lines
**Purpose:** Production-ready Microsoft Teams integration

**Key Features:**
- Bot Framework Activity Protocol support
- Async HTTP framework (aiohttp)
- Authentication middleware
- Error handling and logging

**Endpoints:**
- `GET /` - Health check
- `POST /api/messages` - Bot Framework activity processor

**Use Cases:**
- Microsoft Teams deployment
- Bot Framework Emulator testing
- Production environments

### 2. Core Logic Layer

#### Bot Handler (`bot_handler.py`) - 100 lines
**Purpose:** Implements the RAG pipeline and bot intelligence

**Key Responsibilities:**
1. **Message Processing:** Handle incoming user messages
2. **Welcome Messages:** Greet new users in Spanish
3. **RAG Orchestration:** Coordinate retrieval and generation
4. **Context Management:** Prepare context from retrieved documents

**RAG Pipeline Methods:**

```python
generate_response(query)
    └─> query_pinecone(query_embedding)
        └─> Returns top-10 similar documents
    └─> prepare_context(results)
        └─> Assembles document context
    └─> generate_openai_response(context, query)
        └─> Returns GPT-4o generated response
```

**Configuration:**
- Temperature: 0.7 (balanced creativity)
- Max tokens: 1500
- Top-K results: 10
- Model: gpt-4o
- Language: Spanish

### 3. Data Layer

#### Pinecone Client (`pinecone_client.py`) - 37 lines
**Purpose:** Vector database abstraction layer

**Configuration:**
- Dimension: 1536 (matches text-embedding-3-small)
- Metric: Cosine similarity
- Cloud: AWS us-east-1
- Spec: Serverless

**Key Methods:**
```python
__init__()
    └─> Creates index if doesn't exist

upsert_vector(vector_id, embedding, metadata)
    └─> Insert/update vectors with metadata

query_vector(embedding, top_k=10)
    └─> Retrieve similar vectors by cosine similarity
```

**Vector Metadata Structure:**
```json
{
  "filename": "course_syllabus.pdf",
  "chunk_index": 5,
  "text_preview": "First 1000 characters of chunk..."
}
```

#### Document Processor (`document_processor.py`) - 127 lines
**Purpose:** Document ingestion and indexing pipeline

**Supported Formats:**
- PDF (via pypdf)
- DOCX (via python-docx)

**Processing Pipeline:**

```
Document Files (.pdf, .docx)
    │
    ▼
┌─────────────────────┐
│  Text Extraction    │
│  • PDF: pypdf       │
│  • DOCX: python-docx│
└──────────┬──────────┘
           ▼
┌─────────────────────┐
│  Text Chunking      │
│  • Size: 1024 chars │
│  • Overlap: 50 chars│
└──────────┬──────────┘
           ▼
┌─────────────────────┐
│  Embedding Gen      │
│  • Model: text-     │
│    embedding-3-small│
│  • Batch: 32 chunks │
└──────────┬──────────┘
           ▼
┌─────────────────────┐
│  Vector Upload      │
│  • Pinecone upsert  │
│  • With metadata    │
└─────────────────────┘
```

**Key Parameters:**
- `CHUNK_SIZE = 1024` characters
- `OVERLAP = 50` characters (context preservation)
- `BATCH_SIZE = 32` embeddings per API call
- `MODEL = "text-embedding-3-small"`

### 4. External Services

#### OpenAI API
**Services Used:**
1. **Embeddings:** `text-embedding-3-small`
   - Dimension: 1536
   - Used for query and document vectorization

2. **Chat Completions:** `gpt-4o`
   - Response generation
   - Spanish language support
   - Context-aware responses

#### Pinecone Vector Database
**Configuration:**
- Service: Serverless
- Region: AWS us-east-1
- Metric: Cosine similarity
- Auto-scaling enabled

## Data Flow Diagrams

### Document Indexing Flow

```
┌──────────────────────────────────────────────────────────────┐
│                    DOCUMENT INGESTION                         │
└──────────────────────────────────────────────────────────────┘

./documents/*.{pdf,docx}
        │
        ▼
    Extract Text
    (pypdf/python-docx)
        │
        ▼
    Chunk Text
    (1024 chars, 50 overlap)
        │
        ├─> Chunk 0: chars 0-1024
        ├─> Chunk 1: chars 974-1998  (50 char overlap)
        ├─> Chunk 2: chars 1948-2972
        └─> ...
        │
        ▼
    Generate Embeddings
    (OpenAI text-embedding-3-small)
        │
        ├─> Batch 1: chunks 0-31
        ├─> Batch 2: chunks 32-63
        └─> ...
        │
        ▼
    Upload to Pinecone
        │
        ├─> ID: "syllabus.pdf_chunk_0"
        │   Vector: [0.1, 0.3, ..., 0.2] (1536-dim)
        │   Metadata: {filename, chunk_index, text_preview}
        │
        ├─> ID: "syllabus.pdf_chunk_1"
        └─> ...
        │
        ▼
    Index Ready for Queries
```

### Query Processing Flow (RAG Pipeline)

```
┌──────────────────────────────────────────────────────────────┐
│                    RETRIEVAL PHASE                            │
└──────────────────────────────────────────────────────────────┘

User Query (Spanish)
"¿Cuáles son los objetivos del curso de ciberseguridad?"
        │
        ▼
    Convert to Embedding
    (OpenAI text-embedding-3-small)
        │
        ▼
    Query Pinecone
    (Cosine similarity, top-K=10)
        │
        ▼
    Retrieve Results
    [
      {score: 0.92, metadata: {...}, text: "..."},
      {score: 0.89, metadata: {...}, text: "..."},
      ...
    ]

┌──────────────────────────────────────────────────────────────┐
│                   AUGMENTATION PHASE                          │
└──────────────────────────────────────────────────────────────┘

    Prepare Context
    Format: "Documento: {filename}, Fragmento {index}: {text}"
        │
        ▼
    Assembled Context:
    """
    Documento: ciberseguridad_2025.pdf, Fragmento 0: Los objetivos...
    Documento: ciberseguridad_2025.pdf, Fragmento 5: El curso cubre...
    ...
    """

┌──────────────────────────────────────────────────────────────┐
│                    GENERATION PHASE                           │
└──────────────────────────────────────────────────────────────┘

    Build Prompt
    [
      System: "Eres un asistente especializado en cursos técnicos..."
      User: "{context}\n\nPregunta del usuario: {query}"
    ]
        │
        ▼
    Call OpenAI GPT-4o
    (temperature=0.7, max_tokens=1500)
        │
        ▼
    Response (Spanish)
    "Los objetivos del curso de ciberseguridad incluyen..."
        │
        ▼
    Return to User
```

## Technology Stack

### Programming Language
- **Python 3.x** - Core language

### Web Frameworks
- **Flask 3.1.0** - REST API framework
- **aiohttp 3.11.11** - Async HTTP server for Bot Framework

### AI/ML Services
- **OpenAI API**
  - `gpt-4o` - Language model for response generation
  - `text-embedding-3-small` - 1536-dimensional embeddings

### Vector Database
- **Pinecone 5.4.2** - Serverless vector search
  - Cosine similarity metric
  - Auto-scaling
  - 1536-dimensional vectors

### Bot Framework
- **Microsoft Bot Builder 4.17.0**
  - `botbuilder-core` - Core bot functionality
  - `botbuilder-schema` - Data models
  - `botbuilder-integration-aiohttp` - Web integration
  - `botframework-connector` - Teams connectivity

### Document Processing
- **pypdf 5.1.0** - PDF text extraction
- **python-docx 1.1.2** - Word document processing

### Utilities
- **python-dotenv 1.0.1** - Environment configuration
- **tqdm 4.67.1** - Progress bars for indexing

## Configuration

### Environment Variables

Required for all modes:
```bash
OPENAI_API_KEY=your_openai_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_INDEX_NAME=ciberlexdb
```

Required for production (Teams):
```bash
MicrosoftAppId=your_bot_app_id
MicrosoftAppPassword=your_bot_app_password
```

### Tunable Parameters

In `bot_handler.py`:
```python
# RAG Configuration
TOP_K = 10                    # Number of documents to retrieve
TEMPERATURE = 0.7             # Response creativity (0.0-1.0)
MAX_TOKENS = 1500            # Maximum response length
MODEL = "gpt-4o"             # OpenAI model

# Context Formatting
TEXT_PREVIEW_LENGTH = 1000   # Characters per document in context
```

In `document_processor.py`:
```python
# Chunking Strategy
CHUNK_SIZE = 1024            # Characters per chunk
OVERLAP = 50                 # Overlapping characters
BATCH_SIZE = 32              # Embeddings per API call
MODEL = "text-embedding-3-small"
```

In `pinecone_client.py`:
```python
# Vector Database
DIMENSION = 1536             # Embedding dimension
METRIC = "cosine"           # Similarity metric
CLOUD = "aws"               # Cloud provider
REGION = "us-east-1"        # AWS region
```

## Deployment Scenarios

### Scenario 1: Local Development with Flask
```bash
# 1. Index documents
python document_processor.py

# 2. Start Flask API
python app.py

# 3. Test with cURL
curl -X POST http://localhost:3978/api/messages \
  -H "Content-Type: application/json" \
  -d '{"text":"¿Qué temas cubre el curso?"}'
```

### Scenario 2: Teams Emulator Testing
```bash
# 1. Index documents
python document_processor.py

# 2. Start Bot Framework server
python app_teams.py

# 3. Open Bot Framework Emulator
# Configure endpoint: http://localhost:3978/api/messages
```

### Scenario 3: Production Deployment (Azure)
```bash
# 1. Deploy to Azure App Service
# 2. Configure environment variables in Azure
# 3. Register bot in Azure Bot Service
# 4. Connect to Teams channel
# 5. Index documents on server
```

## Security Considerations

### API Keys
- All sensitive credentials stored in `.env` file
- `.env` excluded from version control via `.gitignore`
- Environment-based configuration for different environments

### Authentication
- Optional Bot Framework authentication for production
- `MicrosoftAppId` and `MicrosoftAppPassword` for Teams
- Credential validation via Bot Framework Adapter

### Data Privacy
- Documents processed locally before indexing
- Vector embeddings stored in Pinecone (no raw text)
- Metadata includes text previews (consider PII implications)

## Performance Characteristics

### Document Indexing
- **Speed:** ~32 embeddings per API call
- **Time:** Depends on document count and size
- **Cost:** OpenAI API charges per token

### Query Processing
- **Latency:** ~1-3 seconds total
  - Embedding generation: ~200-500ms
  - Pinecone query: ~100-300ms
  - GPT-4o generation: ~1-2s
- **Throughput:** Limited by OpenAI rate limits
- **Cost:** Per query = embedding + completion tokens

### Optimization Strategies
1. **Batch Processing:** Documents indexed in batches of 32
2. **Chunking Overlap:** Preserves context across chunks (50 chars)
3. **Top-K Limiting:** Only retrieve 10 most relevant documents
4. **Context Truncation:** First 1000 chars per document
5. **Serverless Pinecone:** Auto-scales with query load

## Extensibility

### Adding New Document Types
```python
# In document_processor.py
def extract_text_from_newformat(file_path):
    # Implement extraction logic
    return extracted_text

# Update extract_text() to handle new format
```

### Adding New Languages
```python
# In bot_handler.py
# Update system prompt to support multiple languages
system_message = {
    "role": "system",
    "content": "You are a multilingual assistant..."
}
```

### Custom RAG Logic
```python
# In bot_handler.py
# Modify generate_response() to implement:
# - Re-ranking retrieved documents
# - Multi-step reasoning
# - Conversation history
```

## Troubleshooting

### Common Issues

**1. Index not found**
- Solution: Run `document_processor.py` to create index
- Check: `PINECONE_INDEX_NAME` matches in all files

**2. No results from Pinecone**
- Solution: Verify documents are indexed
- Check: Test Pinecone connection
- Verify: Embedding dimension matches (1536)

**3. OpenAI API errors**
- Solution: Check API key validity
- Verify: Sufficient API credits
- Check: Rate limits not exceeded

**4. Bot Framework connection issues**
- Solution: Verify port 3978 is available
- Check: Emulator endpoint configuration
- Verify: Authentication credentials (if using)

## Project Statistics

- **Total Python Code:** 448 lines
- **Components:** 5 Python modules
- **External Services:** 2 (OpenAI, Pinecone)
- **API Endpoints:** 2 (health check, messages)
- **Supported Document Types:** 2 (PDF, DOCX)
- **Documentation:** 642 lines (README.md)

## Contributing

### Code Structure Guidelines
1. Keep modules focused and single-purpose
2. Use type hints for function parameters
3. Document functions with docstrings
4. Handle errors gracefully with try/except
5. Log important events for debugging

### Testing Recommendations
1. Unit tests for each component
2. Integration tests for RAG pipeline
3. End-to-end tests with Bot Emulator
4. Load testing for production deployment

## License & Support

Refer to repository for license information and support channels.

---

**Last Updated:** Generated from codebase analysis on 2025-10-20
**Repository:** sergioprieto/ciberlex-app-2025
**Branch:** claude/describe-repo-architecture-011CUJvw9RhhsyAnZXnRBXxi
