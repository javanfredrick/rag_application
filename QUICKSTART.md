# RAG Pipeline - Quick Start Guide

## 🎉 Project Complete!

Your production-ready RAG application has been successfully created with all components.

## 📊 What You Have

```
✓ Database Module        - 1000 student records in PostgreSQL
✓ RAG Pipeline          - Data ingestion, chunking, embedding, retrieval
✓ LLM Integration       - Google Gemini API integration
✓ REST API              - FastAPI with 4 endpoints
✓ CLI Application       - Interactive chat interface
✓ Docker Support        - Containerized deployment
✓ Documentation         - 4 comprehensive guides
✓ Setup Scripts         - Automated installation
```

## 🚀 Quick Start (Pick One)

### ⚡ Fastest: Use Docker

```bash
cd /home/javan/rag_pipeline

# 1. Copy and configure environment
cp .env.example .env
# Edit .env and add GEMINI_API_KEY

# 2. Start everything with Docker Compose
docker-compose up -d

# 3. Verify it's running
curl http://localhost:8000/health

# 4. Check database
curl http://localhost:8000/stats

# 5. Test retrieval
curl -X POST http://localhost:8000/retrieve \
  -H "Content-Type: application/json" \
  -d '{"query": "Computer Science students"}'
```

**Logs**: `docker-compose logs -f rag_api`

---

### 🛠️ Recommended: Virtual Environment Setup

```bash
cd /home/javan/rag_pipeline

# 1. Run automated setup
bash setup.sh

# 2. Activate environment
source .venv/bin/activate

# 3. Initialize database (creates 1000 student records)
python db_setup.py

# 4. Run the CLI application
python main.py

# Or run the API server instead:
python api.py
```

**Output**: You'll see interactive prompts and demo queries

---

### 📚 Manual Setup

```bash
cd /home/javan/rag_pipeline

# Create environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your API key

# Initialize
python db_setup.py

# Run
python main.py
```

---

## 📝 Configuration

Edit `.env` file with:

```bash
# Required: Get from https://ai.google.dev
GEMINI_API_KEY=your_key_here

# Database (use defaults or change)
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
DB_NAME=student_db

# Optional
DEBUG=False
LOG_LEVEL=INFO
CHROMA_DB_PATH=./chroma_db
```

---

## 🔌 API Examples

### Get Health Status

```bash
curl http://localhost:8000/health
```

### Get Database Statistics

```bash
curl http://localhost:8000/stats
```

**Response:**

```json
{
  "total_students": 1000,
  "database_name": "student_db",
  "status": "active"
}
```

### Retrieve Relevant Documents (Semantic Search)

```bash
curl -X POST http://localhost:8000/retrieve \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Find students from California",
    "use_context": false
  }'
```

**Response:**

```json
{
  "query": "Find students from California",
  "documents": [
    {
      "content": "Student ID: STU000001...",
      "score": 0.95,
      "metadata": {...}
    }
  ],
  "count": 5
}
```

### Query with LLM Context

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the most common majors?",
    "use_context": true
  }'
```

**Response:**

```json
{
  "query": "What are the most common majors?",
  "answer": "Based on the student data, the most common majors are...",
  "sources": [
    {
      "content": "...",
      "score": 0.92
    }
  ],
  "status": "success"
}
```

---

## 🧪 Testing the System

### Test 1: Verify Installation

```bash
python -c "
import google.generativeai
import sentence_transformers
import chromadb
import fastapi
print('✓ All imports successful!')
"
```

### Test 2: Initialize Database

```bash
python db_setup.py
# Should show: "Successfully populated database with 1000 student records"
```

### Test 3: Test RAG Pipeline

```python
from db_setup import DatabaseSetup
from rag_pipeline import RAGPipeline

db = DatabaseSetup()
rag = RAGPipeline()
rag.build_pipeline(db.get_all_students())

results = rag.query("Computer Science major")
print(f"Found {len(results)} results")
```

### Test 4: Test API

```bash
python api.py
# Then in another terminal:
curl http://localhost:8000/health
```

---

## 📂 Project Structure

```
rag_pipeline/
├── Core Modules
│   ├── config.py              (Configuration)
│   ├── db_setup.py           (PostgreSQL + 1000 records)
│   ├── rag_pipeline.py       (RAG components)
│   ├── llm_integration.py    (Gemini LLM)
│   ├── main.py               (CLI app)
│   └── api.py                (REST API)
│
├── Configuration
│   ├── .env.example          (Environment template)
│   ├── requirements.txt       (Dependencies)
│   ├── pyproject.toml        (Project metadata)
│   ├── Dockerfile            (Container image)
│   └── docker-compose.yml    (Multi-container)
│
├── Documentation
│   ├── README.md             (Main docs)
│   ├── SETUP_GUIDE.md        (Setup help)
│   ├── DEPLOYMENT.md         (Cloud deployment)
│   ├── IMPLEMENTATION_SUMMARY.md (Technical details)
│   └── QUICKSTART.md         (This file)
│
└── Scripts
    ├── setup.sh              (Automated setup)
    └── verify.sh             (Project verification)
```

---

## 🎯 Common Workflows

### Workflow 1: Data Ingestion & Embedding

```python
from db_setup import DatabaseSetup
from rag_pipeline import RAGPipeline

# Get data
db = DatabaseSetup()
students = db.get_all_students()

# Process through pipeline
rag = RAGPipeline()
rag.build_pipeline(students)

print("✓ 1000 students processed and embedded")
```

### Workflow 2: Semantic Search

```python
# Get results without LLM
results = rag.query("Biology major from Texas")

for doc in results:
    print(f"Score: {doc['score']:.2%}")
    print(f"Content: {doc['content'][:100]}")
```

### Workflow 3: Context-Aware LLM Query

```python
from llm_integration import GeminiLLM, RAGChat

llm = GeminiLLM()
chat = RAGChat(rag, llm)

response = chat.chat("Tell me about engineering students")
print(response['answer'])

# Check sources
for source in response['sources']:
    print(f"Relevance: {source['score']:.2%}")
```

### Workflow 4: Interactive Chat

```bash
python main.py
# Then type your queries
# Type 'history' to see conversation
# Type 'exit' to quit
```

---

## ⚠️ Troubleshooting

### Problem: "No module named 'google.generativeai'"

**Solution:**

```bash
source .venv/bin/activate
pip install google-generativeai==0.8.5
```

### Problem: "Connection refused" for PostgreSQL

**Solution 1 - Use Docker:**

```bash
docker-compose up -d postgres
```

**Solution 2 - Install PostgreSQL:**

```bash
# Linux
sudo apt install postgresql

# macOS
brew install postgresql
```

### Problem: "GEMINI_API_KEY not provided"

**Solution:**

1. Get key: https://ai.google.dev
2. Add to .env: `GEMINI_API_KEY=your_key`

### Problem: ChromaDB folder errors

**Solution:**

```bash
mkdir -p ./chroma_db
chmod 755 ./chroma_db
```

---

## 📈 Next Steps

### For Development

1. Modify chunking strategy in `config.py`
2. Add custom embedding models in `rag_pipeline.py`
3. Extend API endpoints in `api.py`
4. Add authentication to API

### For Production

1. Use cloud PostgreSQL (Cloud SQL, RDS, etc.)
2. Deploy API to cloud platform
3. Set up monitoring and logging
4. Configure load balancing
5. Enable API authentication

### For Cloud Deployment

- **Google Cloud**: See section in README.md
- **AWS**: See DEPLOYMENT.md
- **Azure**: See DEPLOYMENT.md

---

## 📚 Documentation

- **README.md** - Complete feature overview
- **SETUP_GUIDE.md** - Detailed setup instructions
- **DEPLOYMENT.md** - Cloud deployment guide
- **IMPLEMENTATION_SUMMARY.md** - Technical details

---

## 💡 Pro Tips

1. **Use Docker** for cleanest setup
2. **Set up env file** before running
3. **Check logs** if something fails: `tail -f logs.txt`
4. **Test API** with Postman or curl
5. **Monitor resources** with `docker stats`

---

## 🎓 Example Queries

Try these to test your system:

```bash
# Semantic search
curl -X POST http://localhost:8000/retrieve \
  -H "Content-Type: application/json" \
  -d '{"query": "Computer Science students with high GPA"}'

# With LLM
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What majors are available?"}'

# Another query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Tell me about international students"}'
```

---

## ✨ Summary

You have a **complete, production-ready RAG system** with:

- ✅ PostgreSQL database (1000 students)
- ✅ Semantic embedding and retrieval
- ✅ Google Gemini LLM integration
- ✅ REST API (FastAPI)
- ✅ CLI interface
- ✅ Docker containerization
- ✅ Cloud-ready deployment

**Start now:**

```bash
bash setup.sh
# or
docker-compose up -d
```

---

**Questions?** Check the documentation files or review the inline code comments.

**Ready to deploy?** See DEPLOYMENT.md for cloud platforms.

Happy coding! 🚀
