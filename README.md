# RAG Pipeline - Retrieval Augmented Generation Application

A production-ready RAG (Retrieval Augmented Generation) system with modular architecture, cloud-deployable API, and integrated Gemini LLM.

## 🎯 Features

### Core Components

- **Data Ingestion**: PostgreSQL database with 1000+ student records
- **Text Chunking**: Configurable chunking with overlap (500 chars, 100 overlap)
- **Embedding Generation**: Using sentence-transformers (all-MiniLM-L6-v2)
- **Vector Storage**: ChromaDB for semantic search and retrieval
- **LLM Integration**: Google Gemini API for context-aware generation
- **REST API**: FastAPI-based cloud-deployable endpoints

### Modular Architecture

```
config.py (Configuration Management)
    ↓
db_setup.py (PostgreSQL + 1000 Student Records)
    ↓
rag_pipeline.py (Core RAG Pipeline)
    ├─ EmbeddingService
    ├─ DataIngestion
    ├─ TextChunker
    ├─ VectorStore (ChromaDB)
    ├─ Retriever
    └─ RAGPipeline
    ↓
llm_integration.py (Gemini LLM + Chat)
    ├─ GeminiLLM
    └─ RAGChat
    ↓
api.py (FastAPI REST API)
main.py (CLI Application)
```

## ⚙️ Quick Start

### Option 1: Docker (Recommended)

```bash
cd /home/javan/rag_pipeline

# Copy environment template
cp .env.example .env

# Edit with your Gemini API key
nano .env

# Start with Docker Compose
docker-compose up -d

# Test the API
curl http://localhost:8000/health
```

### Option 2: Virtual Environment Setup

```bash
cd /home/javan/rag_pipeline

# Run setup script
bash setup.sh

# Activate virtual environment
source .venv/bin/activate

# Initialize database
python db_setup.py

# Run application
python main.py
```

### Option 3: API Server

```bash
# Activate environment (if using venv)
source .venv/bin/activate

# Start API server
python api.py
```

## 📋 Requirements

```
google-generativeai==0.8.5
python-dotenv>=1.0.0
psycopg2-binary>=2.9.0
sentence-transformers>=2.2.0
chromadb>=0.4.0
sqlalchemy>=2.0.0
numpy>=1.24.0
pydantic>=2.0.0
fastapi>=0.104.0
uvicorn>=0.24.0
gunicorn>=21.2.0
requests>=2.31.0
```

## 🚀 Usage

### 1. Initialize Database

```python
from db_setup import init_database

# Creates PostgreSQL database with 1000 student records
db_setup = init_database()
student_count = db_setup.get_student_count()  # Returns 1000
```

### 2. Build RAG Pipeline

```python
from rag_pipeline import RAGPipeline
from db_setup import DatabaseSetup

# Get data
db = DatabaseSetup()
students = db.get_all_students()

# Build pipeline
rag = RAGPipeline()
rag.build_pipeline(students)
```

### 3. Query the System

```python
# Direct retrieval (semantic search)
results = rag.query("Tell me about Computer Science students")
for doc in results:
    print(f"Score: {doc['score']:.2%}")
    print(f"Content: {doc['content']}\n")
```

### 4. Use LLM Integration

```python
from llm_integration import GeminiLLM, RAGChat

# Initialize LLM
llm = GeminiLLM(api_key="your_gemini_api_key")

# Create chat system
chat = RAGChat(rag, llm)

# Query with LLM context
response = chat.chat("What are the popular majors?")
print(response['answer'])

# View sources
for source in response['sources']:
    print(f"Relevance: {source['score']:.2%}")
```

## 🔌 API Endpoints

### Health Check

```bash
GET /health
```

Returns: System status and version

### Database Statistics

```bash
GET /stats
```

Returns: Total students, database name, status

### Retrieve Documents (Semantic Search)

```bash
POST /retrieve
Content-Type: application/json

{
  "query": "Find students studying Computer Science",
  "use_context": false
}
```

### Query with LLM

```bash
POST /query
Content-Type: application/json

{
  "query": "Tell me about international students",
  "use_context": true
}
```

## 📊 Database Schema

The application creates a `students` table with:

| Column          | Type     | Description               |
| --------------- | -------- | ------------------------- |
| id              | Integer  | Primary key               |
| student_id      | String   | Unique student identifier |
| first_name      | String   | Student's first name      |
| last_name       | String   | Student's last name       |
| email           | String   | Email address             |
| major           | String   | Field of study            |
| gpa             | Float    | Grade point average       |
| enrollment_date | Date     | Enrollment date           |
| graduation_date | Date     | Expected graduation       |
| phone           | String   | Contact phone             |
| address         | String   | Street address            |
| city            | String   | City                      |
| state           | String   | State code                |
| zip_code        | String   | ZIP code                  |
| date_of_birth   | Date     | Date of birth             |
| nationality     | String   | Nationality               |
| created_at      | DateTime | Record creation time      |

Sample data includes:

- **1000 student records** with realistic data
- **26+ different majors** (Computer Science, Engineering, Biology, etc.)
- **Random US locations** and international nationalities
- **Realistic GPAs** (2.0-4.0 range)

## ⚙️ Configuration

Edit `.env` file:

```bash
# PostgreSQL
DB_USER=postgres
DB_PASSWORD=postgres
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

## 🐳 Docker Deployment

### Build Image

```bash
docker build -t rag-pipeline:latest .
```

### Run Container

```bash
docker run -p 8000:8000 \
  -e GEMINI_API_KEY=$GEMINI_API_KEY \
  -e DB_HOST=$DB_HOST \
  rag-pipeline:latest
```

### Docker Compose

```bash
docker-compose up -d
```

## ☁️ Cloud Deployment

### Google Cloud Run

```bash
gcloud run deploy rag-pipeline \
    --source . \
    --platform managed \
    --region us-central1 \
    --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY
```

### AWS Lambda

1. Package as serverless function
2. Use AWS RDS for PostgreSQL
3. Deploy with Serverless Framework

### Azure

```bash
az container create \
    --resource-group myGroup \
    --name rag-pipeline \
    --image rag-pipeline:latest
```

See `DEPLOYMENT.md` for detailed cloud deployment instructions.

## 🔧 Development

### Project Structure

```
rag_pipeline/
├── config.py              # Central configuration
├── db_setup.py           # Database initialization
├── rag_pipeline.py       # Core RAG components
├── llm_integration.py    # Gemini LLM integration
├── main.py              # CLI interface
├── api.py               # REST API
├── requirements.txt      # Dependencies
├── pyproject.toml       # Project metadata
├── Dockerfile           # Container config
├── docker-compose.yml   # Multi-container setup
├── setup.sh            # Automated setup
├── .env.example        # Environment template
├── README.md           # This file
├── SETUP_GUIDE.md      # Detailed setup guide
└── DEPLOYMENT.md       # Deployment guide
```

### Running Tests

```bash
# Test database
python -c "from db_setup import init_database; init_database()"

# Test RAG pipeline
python -c "
from db_setup import DatabaseSetup
from rag_pipeline import RAGPipeline

db = DatabaseSetup()
rag = RAGPipeline()
rag.build_pipeline(db.get_all_students())
print('RAG Pipeline Ready!')
"

# Test API
python api.py
# Then curl: curl http://localhost:8000/health
```

## 🐛 Troubleshooting

### Import Errors

```bash
# Use virtual environment setup
bash setup.sh
source .venv/bin/activate
```

### Database Connection Issues

```bash
# Check PostgreSQL is running
psql -U postgres -h localhost

# Or use Docker
docker-compose up -d postgres
```

### ChromaDB Errors

```bash
# Ensure directory exists
mkdir -p ./chroma_db
chmod 755 ./chroma_db
```

### Gemini API Errors

- Verify API key in `.env`
- Check API is enabled: https://ai.google.dev
- Ensure valid quota/billing

## 📚 Documentation

- `README.md` - This file
- `SETUP_GUIDE.md` - Detailed setup instructions
- `DEPLOYMENT.md` - Cloud deployment guide
- `config.py` - Configuration options
- Code comments - Inline documentation

## 🔐 Security Notes

For production deployment:

1. Use secrets manager (AWS Secrets, Azure Key Vault)
2. Enable API authentication and rate limiting
3. Use HTTPS/TLS for all communications
4. Implement database access controls
5. Set up VPCs and security groups
6. Enable CloudTrail/audit logging

## 📄 License

MIT License - See LICENSE file

## 🤝 Contributing

1. Create feature branch: `git checkout -b feature/name`
2. Commit changes: `git commit -m "Add feature"`
3. Push to branch: `git push origin feature/name`
4. Open Pull Request

## 📞 Support

For issues and questions:

1. Check `SETUP_GUIDE.md` for common issues
2. Review code comments in relevant files
3. Check Gemini API documentation
4. See ChromaDB documentation for vector store issues

## 🎓 Learn More

- [Gemini API Documentation](https://ai.google.dev)
- [ChromaDB Documentation](https://docs.trychroma.com)
- [Sentence Transformers](https://www.sbert.net)
- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org)

---

Built with ❤️ for production RAG deployments
