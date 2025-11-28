# Cloud Deployment Configuration Guide

## Prerequisites

- Python 3.8+
- PostgreSQL database (local or cloud)
- Google Gemini API key

## Local Development

### 1. Install Dependencies

```bash
pip install -r requirements.txt
# or with uv
uv add -r requirements.txt --active
```

### 2. Setup Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 3. Initialize Database

```bash
python db_setup.py
```

### 4. Run Application

```bash
python main.py
```

### 5. Run API Server

```bash
python api.py
```

## Docker Deployment

### Build Docker Image

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "api.py"]
```

### Build and Run

```bash
docker build -t rag-pipeline:latest .
docker run -p 8000:8000 --env-file .env rag-pipeline:latest
```

## Google Cloud Deployment

### Option 1: Cloud Run

```bash
# Deploy to Cloud Run
gcloud run deploy rag-pipeline \
    --source . \
    --platform managed \
    --region us-central1 \
    --set-env-vars GEMINI_API_KEY=$GEMINI_API_KEY,DB_HOST=$DB_HOST
```

### Option 2: App Engine

```bash
# Create app.yaml
runtime: python311

env: standard
entrypoint: gunicorn -w 4 -b :$PORT api:app

env_variables:
  GEMINI_API_KEY: "your-key"
```

## AWS Deployment

### Option 1: Lambda + RDS

- Package as serverless function
- Use AWS RDS for PostgreSQL
- Deploy with Serverless Framework or SAM

### Option 2: EC2

- Launch EC2 instance with Python
- Install PostgreSQL
- Run as systemd service

## Azure Deployment

### Option 1: Azure Container Instances

```bash
az container create \
    --resource-group myResourceGroup \
    --name rag-pipeline \
    --image rag-pipeline:latest
```

### Option 2: Azure App Service

```bash
az appservice plan create -g myResourceGroup -n myAppServicePlan
az webapp create -g myResourceGroup -p myAppServicePlan -n rag-pipeline
```

## Environment Variables

For cloud deployment, set these environment variables:

```
DB_USER=cloud_db_user
DB_PASSWORD=secure_password
DB_HOST=cloud_db_host
DB_PORT=5432
DB_NAME=student_db
GEMINI_API_KEY=your_api_key
CHROMA_DB_PATH=/tmp/chroma_db  # Use /tmp for temporary storage
DEBUG=False
LOG_LEVEL=INFO
```

## Scaling Considerations

1. **Database**: Use managed database services (Cloud SQL, RDS, Azure Database)
2. **Storage**: Store ChromaDB in persistent storage or cloud storage
3. **Caching**: Implement caching for frequently retrieved documents
4. **Load Balancing**: Use load balancers for multiple instances
5. **Monitoring**: Setup CloudWatch, Stackdriver, or Azure Monitor

## Security Best Practices

1. Use environment variables for sensitive data
2. Implement API authentication (API keys, OAuth)
3. Use HTTPS for all communications
4. Implement rate limiting
5. Set up VPCs for database access
6. Use managed security groups/firewalls
