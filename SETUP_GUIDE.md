# RAG Pipeline - Complete Setup Guide

## Problem Summary

There's a workspace-level dependency conflict between:

- **rag-pipeline**: requires `google-generativeai==0.8.5`
- **crew-ai** (another workspace member): requires `langchain-google-genai>=3.0.3`

These have incompatible transitive dependencies on `google-ai-generativelanguage` packages.

## Solution 1: Use Docker (Recommended for Cloud Deployment)

### Setup with Docker Compose

```bash
cd /home/javan/rag_pipeline

# Copy and configure environment
cp .env.example .env
# Edit .env with your settings:
# - Set GEMINI_API_KEY
# - Set DB credentials if needed

# Start with Docker Compose
docker-compose up -d
```

This will:

1. Start a PostgreSQL container
2. Build and run the RAG API server
3. Initialize database with 1000 student records
4. Expose API on http://localhost:8000

### Test the API

```bash
# Health check
curl http://localhost:8000/health

# Get database stats
curl http://localhost:8000/stats

# Retrieve documents
curl -X POST http://localhost:8000/retrieve \
  -H "Content-Type: application/json" \
  -d '{"query": "Tell me about Computer Science students"}'

# Query with LLM
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What majors are popular?", "use_context": true}'
```

## Solution 2: Use Python Virtual Environment (Local Development)

### Step 1: Create Isolated Virtual Environment

```bash
# Create a fresh virtual environment
python3.13 -m venv /tmp/rag_env
source /tmp/rag_env/bin/activate

# Upgrade pip
pip install --upgrade pip
```

### Step 2: Install Requirements

```bash
cd /home/javan/rag_pipeline
pip install -r requirements.txt
```

### Step 3: Setup Environment Variables

```bash
cp .env.example .env
# Edit .env with your API keys and database config
```

### Step 4: Initialize Database

```bash
python db_setup.py
```

You should see:

```
INFO:__main__:Generating 1000 student records...
INFO:__main__:Successfully populated database with 1000 student records
INFO:__main__:Database initialization complete!
```

### Step 5: Run Main Application

```bash
python main.py
```

### Step 6: Run API Server

```bash
# In another terminal with activated venv
python api.py
```

## Solution 3: Direct pip Install (If workspace conflicts exist)

```bash
# Create a clean environment
python3.13 -m venv rag_clean
source rag_clean/bin/activate

# Install from requirements.txt directly
pip install -r requirements.txt

# Run the app
python main.py
```

## Cloud Deployment Options

### Google Cloud Run

```bash
gcloud run deploy rag-pipeline \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY,DB_HOST=$CLOUD_SQL_INSTANCE
```

### AWS Lambda + RDS

1. Package as serverless function
2. Use AWS RDS for PostgreSQL
3. Deploy with Serverless Framework

### Azure Container Instances

```bash
az container create \
    --resource-group myResourceGroup \
    --name rag-pipeline \
    --image rag-pipeline:latest \
    --environment-variables GEMINI_API_KEY=$GEMINI_API_KEY
```

## Project Structure

```
rag_pipeline/
├── config.py              # Configuration management
├── db_setup.py           # PostgreSQL setup with 1000 student records
├── rag_pipeline.py       # Core RAG classes:
│                         #  - EmbeddingService (sentence-transformers)
│                         #  - DataIngestion
│                         #  - TextChunker
│                         #  - VectorStore (ChromaDB)
│                         #  - Retriever
│                         #  - RAGPipeline
├── llm_integration.py    # Gemini LLM integration:
│                         #  - GeminiLLM
│                         #  - RAGChat
├── main.py              # CLI application with interactive chat
├── api.py               # FastAPI REST API for cloud deployment
├── requirements.txt      # Python dependencies
├── Dockerfile           # Container configuration
├── docker-compose.yml   # Multi-container orchestration
├── .env.example         # Environment variable template
└── DEPLOYMENT.md        # Deployment guide
```

## Features

### Data Pipeline

- **Data Ingestion**: Reads from PostgreSQL database
- **Chunking**: Splits documents with configurable overlap (500 chars, 100 overlap)
- **Embeddings**: Uses sentence-transformers (all-MiniLM-L6-v2 model)
- **Vector Storage**: ChromaDB with persistent storage

### Retrieval

- Semantic similarity search using embeddings
- Top-K retrieval with configurable results (default: 5)
- Relevance scoring (0-1 scale)

### LLM Integration

- Google Gemini API integration
- Context-aware generation
- Conversation history tracking

### API Endpoints

- `GET /health` - Health check
- `GET /stats` - Database statistics
- `POST /retrieve` - Retrieve documents without LLM
- `POST /query` - Query with LLM context integration

## Environment Variables

```bash
# Database Configuration
DB_USER=postgres
DB_PASSWORD=secure_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=student_db

# Gemini API
GEMINI_API_KEY=your_api_key_here

# Application
DEBUG=False
LOG_LEVEL=INFO
CHROMA_DB_PATH=./chroma_db
```

## Database Schema

The application creates a `students` table with 1000 random records including:

- Student ID, Name, Email
- Major, GPA, Enrollment/Graduation Dates
- Contact Info (Phone, Address, City, State, ZIP)
- Personal Info (DOB, Nationality)
- Timestamps

## Testing the Application

### Test Data Retrieval

```python
from rag_pipeline import RAGPipeline
from db_setup import DatabaseSetup

db = DatabaseSetup()
students = db.get_all_students()
print(f"Total students: {len(students)}")

rag = RAGPipeline()
rag.build_pipeline(students)

results = rag.query("students from California")
for doc in results[:3]:
    print(f"Score: {doc['score']:.2%}")
    print(f"Content: {doc['content'][:100]}\n")
```

### Test LLM Integration

```python
from llm_integration import GeminiLLM, RAGChat

llm = GeminiLLM(api_key="your_key")
chat = RAGChat(rag, llm)

response = chat.chat("Tell me about Computer Science majors")
print(response['answer'])
```

## Troubleshooting

### ImportError: No module named 'google.generativeai'

```bash
# Activate virtual environment
source rag_clean/bin/activate
# Or if using Docker, build and run docker-compose
```

### PostgreSQL Connection Error

```bash
# Check if PostgreSQL is running
psql -U postgres -h localhost

# Or use Docker:
docker-compose up -d postgres
```

### ChromaDB Directory Error

```bash
# Ensure directory exists and has permissions
mkdir -p ./chroma_db
chmod 755 ./chroma_db
```

## Next Steps

1. **Set up PostgreSQL** (local or cloud)
2. **Get Gemini API key** from https://ai.google.dev
3. **Choose deployment method** (Docker recommended)
4. **Configure .env file**
5. **Deploy and test**

For more details, see DEPLOYMENT.md
