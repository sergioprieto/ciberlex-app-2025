# Ciberlex App 2025 - RAG Chatbot for MS Teams

A production-ready Retrieval-Augmented Generation (RAG) chatbot for Microsoft Teams, built with the latest 2025 technologies. This bot helps users query technical course syllabi using natural language in Spanish.

## 🏗️ Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│  ┌────────────────────┐           ┌──────────────────────────┐  │
│  │  Flask API (cURL)  │           │  Bot Framework Emulator  │  │
│  │    app.py          │           │     app_teams.py         │  │
│  └─────────┬──────────┘           └───────────┬──────────────┘  │
└────────────┼────────────────────────────────────┼────────────────┘
             │                                    │
             └────────────┬───────────────────────┘
                          ▼
             ┌────────────────────────┐
             │   Bot Handler Logic    │
             │   (bot_handler.py)     │
             │  - Process messages    │
             │  - RAG pipeline        │
             └──────────┬─────────────┘
                        │
        ┌───────────────┼────────────────┐
        ▼               ▼                ▼
┌──────────────┐  ┌──────────┐  ┌──────────────┐
│   Pinecone   │  │  OpenAI  │  │  Document    │
│   Vector DB  │  │   GPT-4o │  │  Processor   │
│  (Retrieval) │  │(Generate)│  │  (Indexing)  │
└──────────────┘  └──────────┘  └──────────────┘
```

### File Structure

```
ciberlex_app_2025/
├── app.py                  # Flask API for simple HTTP testing
├── app_teams.py           # Bot Framework server for Teams Emulator
├── bot_handler.py         # Core bot logic with RAG pipeline
├── pinecone_client.py     # Vector database client
├── document_processor.py  # Document ingestion & indexing
├── requirements.txt       # Python dependencies (2025 versions)
├── .env                   # API keys and configuration
├── .env.example          # Template for environment variables
├── documents/            # Place your PDF/DOCX files here
└── README.md            # This file
```

### Component Details

#### 1. **app.py** - Simple Flask API
- **Purpose**: Quick testing with cURL or Postman
- **Port**: 3978
- **Protocol**: Simple JSON REST API
- **Use Case**: Development, debugging, API testing

#### 2. **app_teams.py** - Bot Framework Server
- **Purpose**: Full Bot Framework compatibility
- **Port**: 3978
- **Protocol**: Bot Framework Activity Protocol
- **Use Case**: Teams Emulator, MS Teams deployment
- **Features**:
  - Bot Framework Adapter
  - Activity deserialization
  - Error handling
  - Authentication support (for production)

#### 3. **bot_handler.py** - RAG Logic
- **Purpose**: Core bot intelligence
- **Features**:
  - Message processing
  - Welcome messages
  - RAG pipeline execution
  - Error handling
- **RAG Steps**:
  1. Convert query to embedding
  2. Search Pinecone for relevant docs
  3. Prepare context from results
  4. Generate response with GPT-4o

#### 4. **pinecone_client.py** - Vector Database
- **Purpose**: Manage vector storage and retrieval
- **Operations**:
  - Auto-create index if needed
  - Upsert vectors with metadata
  - Query for similar vectors
  - Return top-k matches

#### 5. **document_processor.py** - Indexing Pipeline
- **Purpose**: Convert documents to searchable vectors
- **Supports**: PDF, DOCX files
- **Process**:
  1. Extract text from documents
  2. Chunk into 1024-char segments (50-char overlap)
  3. Generate embeddings via OpenAI
  4. Upload to Pinecone with metadata

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key
- Pinecone API key
- (Optional) Bot Framework Emulator for Teams testing

### Installation

```bash
# Clone or navigate to the directory
cd ciberlex_app_2025

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Create a `.env` file with your API keys:

```bash
cp .env.example .env
```

Edit `.env`:
```env
# OpenAI Configuration
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx

# Pinecone Configuration
PINECONE_API_KEY=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
PINECONE_INDEX_NAME=ciberlexdb
```

---

## 📚 Indexing Documents to Pinecone

### Step 1: Prepare Your Documents

Place PDF or DOCX files in the `documents/` folder:

```bash
documents/
├── curso_python.pdf
├── curso_powerbi.docx
├── curso_dotnet.pdf
└── ...
```

### Step 2: Run the Document Processor

```bash
python document_processor.py
```

**What happens:**

1. **Text Extraction**
   - PDF files: Extracts text from all pages using `pypdf`
   - DOCX files: Extracts paragraphs using `python-docx`

2. **Text Chunking**
   - Splits text into 1024-character chunks
   - 50-character overlap between chunks (preserves context)
   - Example: A 10,000-char document → ~10 chunks

3. **Embedding Generation**
   - Converts each chunk to a 1536-dimensional vector
   - Uses OpenAI's `text-embedding-3-small` model
   - Batch size: 32 chunks at a time (rate limit safe)

4. **Pinecone Upload**
   - Each chunk stored with unique ID: `{filename}_chunk_{index}`
   - Metadata includes:
     - `filename`: Original document name
     - `chunk_index`: Position in document
     - `text`: First 1000 chars of chunk

**Output Example:**
```
Processing curso_python.pdf...
Created 15 chunks.
Generating embeddings...
Generated 15 embeddings.
Upserting to Pinecone...
Upserted chunk 1/15
Upserted chunk 2/15
...
Indexed 15 chunks from curso_python.pdf
Indexing complete!
```

### Step 3: Verify Index

```bash
python -c "from pinecone_client import PineconeClient; client = PineconeClient(); print(client.index.describe_index_stats())"
```

### Customizing the Processor

Edit `document_processor.py` to adjust:

```python
MODEL = "text-embedding-3-small"  # Embedding model
CHUNK_SIZE = 1024                  # Characters per chunk
OVERLAP = 50                       # Overlap between chunks
BATCH_SIZE = 32                    # Embeddings per API call
```

### Re-indexing

To update documents:
1. Delete old vectors (manually via Pinecone console)
2. Run `python document_processor.py` again

Or process specific documents by modifying line 126:
```python
if __name__ == "__main__":
    documents_folder = "./documents"
    # OR process single file:
    # index = create_or_update_index()
    # process_document("./documents/specific_file.pdf", index)
```

---

## 🧪 Testing with Flask API

### Start the Flask Server

```bash
python app.py
```

**Expected output:**
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://0.0.0.0:3978
```

### Test 1: Health Check

```bash
curl http://localhost:3978/
```

**Response:**
```
Ciberlex Teams Bot Emulator - Local Testing Environment
```

### Test 2: Send a Query

```bash
curl -X POST http://localhost:3978/api/messages \
  -H "Content-Type: application/json" \
  -d '{"text":"¿Qué cursos técnicos están disponibles?"}'
```

**Expected Response:**
```json
{
  "type": "message",
  "text": "Ofrezco información sobre varios cursos técnicos. Aquí tienes algunos de los cursos disponibles:\n\n1. Visual Studio 2022 .NET Core Developer (DSVS-20234):\n   - Categoría: Desarrollo de Software\n   - Horas cronológicas: 60 horas\n   ...\n"
}
```

### Test 3: More Specific Queries

```bash
# Ask about a specific course
curl -X POST http://localhost:3978/api/messages \
  -H "Content-Type: application/json" \
  -d '{"text":"Cuéntame sobre el curso de Power BI"}'

# Ask about course duration
curl -X POST http://localhost:3978/api/messages \
  -H "Content-Type: application/json" \
  -d '{"text":"¿Cuántas horas tiene el curso de Python?"}'

# Ask about prerequisites
curl -X POST http://localhost:3978/api/messages \
  -H "Content-Type: application/json" \
  -d '{"text":"¿Qué requisitos necesito para el curso de .NET?"}'
```

### API Reference

#### Endpoint: `POST /api/messages`

**Request:**
```json
{
  "text": "User message as string"
}
```

**Success Response (200 OK):**
```json
{
  "type": "message",
  "text": "Bot response generated via RAG pipeline"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "No message provided"
}
```

**Error Response (500 Internal Server Error):**
```json
{
  "error": "Error details here"
}
```

### Using Postman

1. Create new POST request
2. URL: `http://localhost:3978/api/messages`
3. Headers: `Content-Type: application/json`
4. Body (raw JSON):
   ```json
   {
     "text": "¿Qué cursos ofreces?"
   }
   ```
5. Click Send

---

## 🤖 Testing with Bot Framework Emulator

### Step 1: Install Bot Framework Emulator

**macOS:**
```bash
# Option 1: Homebrew
brew install --cask botframework-emulator

# Option 2: Direct Download
# Visit: https://github.com/microsoft/BotFramework-Emulator/releases
# Download: botframework-emulator-X.X.X-mac.dmg
```

**Windows:**
```bash
# Download from GitHub releases
# Install: BotFramework-Emulator-X.X.X-windows-setup.exe
```

**Linux:**
```bash
# Download AppImage from GitHub releases
chmod +x BotFramework-Emulator-X.X.X-linux-x86_64.AppImage
./BotFramework-Emulator-X.X.X-linux-x86_64.AppImage
```

### Step 2: Start Bot in Teams Mode

```bash
python app_teams.py
```

**Expected output:**
```
============================================================
🤖 Ciberlex Bot - MS Teams Emulator Mode
============================================================
📍 Bot endpoint: http://localhost:3978/api/messages
🔧 Use Bot Framework Emulator to connect
📝 Leave App ID and Password empty for local testing
============================================================
======== Running on http://localhost:3978 ========
(Press CTRL+C to quit)
```

### Step 3: Configure Bot Emulator

1. **Launch Bot Framework Emulator**

2. **Click "Open Bot"** (or File → Open Bot)

3. **Enter Bot Configuration:**
   ```
   Bot URL: http://localhost:3978/api/messages
   Microsoft App ID: (leave empty)
   Microsoft App Password: (leave empty)
   ```

4. **Click "Connect"**

### Step 4: Start Chatting

The emulator provides a Teams-like interface where you can:

- **Send messages** in natural language (Spanish)
- **View bot responses** with formatting
- **Inspect traffic** in the right panel
- **See JSON payloads** for debugging
- **Test welcome messages** (automatically triggered on connection)

**Example Conversation:**

```
You: Hola
Bot: ¡Bienvenido a Ciberlex! Soy tu asistente para consultas
     sobre cursos técnicos. ¿En qué puedo ayudarte?

You: ¿Qué cursos ofreces?
Bot: [Lists all available courses with details]

You: Cuéntame más sobre el curso de Python
Bot: [Detailed information about Python course]
```

### Step 5: Debugging with Emulator

**Traffic Inspector (Right Panel):**
- Shows all HTTP requests/responses
- View Activity JSON payloads
- Check response times
- See error details

**Useful Features:**
- **Restart Conversation**: Click 🔄 to clear history
- **Inspect in Detail**: Click any message to see JSON
- **Log Panel**: View console.log output from bot
- **Ngrok Inspector**: Test with remote URLs (advanced)

### Common Issues & Solutions

**Issue**: "Unable to connect to bot"
- **Solution**: Make sure `app_teams.py` is running
- Check port 3978 is not in use: `lsof -i :3978`

**Issue**: Bot responds with error message
- **Solution**: Check `.env` file has valid API keys
- Verify Pinecone index exists and has data

**Issue**: No response from bot
- **Solution**: Check terminal for Python errors
- Ensure OpenAI API key has credits

**Issue**: Empty/generic responses
- **Solution**: Index your documents first (see Indexing section)
- Check Pinecone has vectors: run verify command

---

## 🔧 Configuration & Customization

### Adjusting RAG Parameters

Edit `bot_handler.py` or `app.py`:

```python
# Change number of retrieved documents
results = pinecone_client.query_vector(query_embedding, top_k=10)  # Default: 10

# Adjust GPT-4 parameters
response = openai_client.chat.completions.create(
    model="gpt-4o",
    messages=[...],
    temperature=0.7,      # 0.0 = deterministic, 1.0 = creative
    max_tokens=1500       # Maximum response length
)
```

### Changing System Prompt

Edit the system message in `bot_handler.py` line 52:

```python
{
    "role": "system",
    "content": (
        "Eres un especialista en educación y tienes a disposición "
        "unos sílabos sobre unos cursos técnicos. "
        "Debes apoyar al usuario de la mejor manera posible "
        "respondiendo a sus preguntas."
    )
}
```

### Switching Embedding Models

To use a different OpenAI embedding model:

**In `document_processor.py`:**
```python
MODEL = "text-embedding-3-small"  # Change to: text-embedding-3-large
```

**In `bot_handler.py` and `app.py`:**
```python
query_embedding = openai_client.embeddings.create(
    input=[query],
    model="text-embedding-3-small"  # Match the model used for indexing
).data[0].embedding
```

**Important**: If you change the embedding model, you must:
1. Re-index all documents
2. Update Pinecone index dimension if needed

### Changing GPT Model

In `bot_handler.py` or `app.py`, line 82:

```python
response = openai_client.chat.completions.create(
    model="gpt-4o",              # Options: gpt-4o, gpt-4-turbo, gpt-3.5-turbo
    messages=[...],
)
```

---

## 📊 Technology Stack (2025)

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Web Framework** | Flask | 3.1.0 | Simple API server |
| **Bot Framework** | aiohttp | 3.11.11 | Async web framework |
| | botbuilder-core | 4.17.0 | Bot Framework SDK |
| | botframework-connector | 4.17.0 | Teams integration |
| **Vector Database** | Pinecone | 5.4.2 | Similarity search |
| **LLM** | OpenAI GPT-4o | API | Response generation |
| **Embeddings** | text-embedding-3-small | API | Vector conversion |
| **Document Processing** | pypdf | 5.1.0 | PDF extraction |
| | python-docx | 1.1.2 | DOCX extraction |
| **Environment** | python-dotenv | 1.0.1 | Config management |
| **Progress** | tqdm | 4.67.1 | Indexing progress |

### Why These Versions?

- **OpenAI 1.59.5**: Latest SDK with improved error handling
- **Pinecone 5.4.2**: Latest with better serverless performance
- **pypdf 5.1.0**: Successor to deprecated PyPDF2
- **Bot Framework 4.17.0**: Latest release (May 2025), full Teams support
- **text-embedding-3-small**: Better performance, 5x cheaper than ada-002

---

## 🚀 Deployment to Production

### Prerequisites

1. **Azure Bot Service Registration**
   - Create a Bot Channel Registration in Azure
   - Get Microsoft App ID and Password

2. **Update `.env` for Production:**
   ```env
   MicrosoftAppId=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
   MicrosoftAppPassword=your-app-password
   ```

3. **Deploy to Hosting Platform:**
   - Azure App Service (recommended)
   - AWS EC2 / Elastic Beanstalk
   - Google Cloud Run
   - Heroku

### Deployment Steps (Azure)

```bash
# 1. Create Azure App Service
az webapp create --resource-group myResourceGroup \
  --plan myAppServicePlan --name ciberlex-bot \
  --runtime "PYTHON|3.11"

# 2. Configure environment variables
az webapp config appsettings set --resource-group myResourceGroup \
  --name ciberlex-bot --settings \
  OPENAI_API_KEY="your-key" \
  PINECONE_API_KEY="your-key" \
  PINECONE_INDEX_NAME="ciberlexdb" \
  MicrosoftAppId="your-app-id" \
  MicrosoftAppPassword="your-app-password"

# 3. Deploy code
az webapp deployment source config-zip \
  --resource-group myResourceGroup \
  --name ciberlex-bot --src deploy.zip
```

### Post-Deployment

1. **Configure Bot Channels** in Azure Portal:
   - Add Microsoft Teams channel
   - Configure messaging endpoint: `https://your-app.azurewebsites.net/api/messages`

2. **Test in Teams**:
   - Install bot in Teams via App Studio
   - Send test messages

---

## 🤝 Contributing

To extend this bot:

1. **Add new document types**: Edit `extract_text()` in `document_processor.py`
2. **Add API endpoints**: Add routes in `app.py`
3. **Customize bot behavior**: Modify `bot_handler.py`
4. **Change UI responses**: Update system prompts

---

## 📝 License

Proprietary - Ciberlex Educational Platform

---

## 🆘 Support

For issues or questions:
- Check the [Troubleshooting](#common-issues--solutions) section
- Review application logs in terminal
- Verify API keys and Pinecone index

---

**Built with ❤️ for Ciberlex - 2025 Edition**
