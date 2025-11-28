# RAG Pipeline - Vercel Deployment Guide

## Overview

This guide walks you through deploying your RAG Pipeline API to Vercel as a serverless Python function. The API will be backed by a cloud PostgreSQL database.

---

## 🚀 Quick Start (5 minutes)

### Prerequisites

1. **Vercel Account**: Sign up at https://vercel.com
2. **Git Repository**: Push your project to GitHub, GitLab, or Bitbucket
3. **PostgreSQL Database**: Set up a cloud-hosted database (e.g., AWS RDS, Railway, Supabase, or Azure Database for PostgreSQL)
4. **Gemini API Key**: From https://ai.google.dev

### Step 1: Prepare Your Project

Ensure the following files are in your project root:

```
vercel.json          ← Configuration for Vercel Python runtime
requirements.txt     ← All Python dependencies
api.py              ← FastAPI application (exports `app`)
config.py           ← Configuration with env vars
db_setup.py         ← Database initialization
rag_pipeline.py     ← RAG pipeline
llm_integration.py  ← Gemini LLM integration
```

**Note**: `wsgi.py` is included but not required for Vercel's native Python/ASGI support.

### Step 2: Update `requirements.txt` for Production

Ensure your `requirements.txt` includes all dependencies and is optimized for production:

```bash
pip freeze > requirements.txt
```

Key packages needed:

- `fastapi>=0.104.0`
- `uvicorn>=0.24.0`
- `google-generativeai` (or `langchain-google-genai`)
- `chromadb>=0.4.0`
- `sentence-transformers>=2.2.0`
- `psycopg2-binary>=2.9.0`
- `sqlalchemy>=2.0.0`
- `python-dotenv>=1.0.0`

### Step 3: Set Up PostgreSQL Database

Choose one of the following:

**Option A: Railway.app (Recommended for quick setup)**

1. Go to https://railway.app
2. Create a new PostgreSQL database
3. Copy the connection string (looks like `postgresql://user:pass@host:port/dbname`)

**Option B: AWS RDS**

1. Create an RDS PostgreSQL instance
2. Get the endpoint, user, password, and database name

**Option C: Supabase**

1. Create a new Supabase project
2. Go to Database settings → Connection string
3. Copy the PostgreSQL connection URL

### Step 4: Create Vercel Project

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy from your project directory
vercel
```

When prompted:

- Scope: Select your account
- Project name: `rag-pipeline` (or your choice)
- Framework: Choose "Other" or leave blank
- Deploy: Yes

### Step 5: Set Environment Variables in Vercel

Go to your Vercel project dashboard:

1. Click **Settings** → **Environment Variables**
2. Add the following variables:

| Variable         | Value               | Example                |
| ---------------- | ------------------- | ---------------------- |
| `DB_USER`        | PostgreSQL username | `postgres`             |
| `DB_PASSWORD`    | PostgreSQL password | `your_secure_password` |
| `DB_HOST`        | PostgreSQL host     | `db.railway.app`       |
| `DB_PORT`        | PostgreSQL port     | `5432`                 |
| `DB_NAME`        | Database name       | `student_db`           |
| `GEMINI_API_KEY` | Your Gemini API key | `AIza...`              |
| `LOG_LEVEL`      | Logging level       | `INFO`                 |

3. Click **Save** for each variable

### Step 6: Deploy

```bash
# Redeploy to apply environment variables
vercel --prod
```

Your API is now live! You'll get a URL like:

```
https://rag-pipeline.vercel.app
```

---

## 🧪 Test Your Deployment

Once deployed, test the endpoints:

### Health Check

```bash
curl https://rag-pipeline.vercel.app/health
```

Expected response:

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "chat_enabled": true
}
```

### Database Stats

```bash
curl https://rag-pipeline.vercel.app/stats
```

### Retrieve Documents

```bash
curl -X POST https://rag-pipeline.vercel.app/retrieve \
  -H "Content-Type: application/json" \
  -d '{"query": "Computer Science students", "use_context": false}'
```

### Query with LLM

```bash
curl -X POST https://rag-pipeline.vercel.app/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Tell me about engineering students", "use_context": true}'
```

### API Documentation

Open in your browser:

```
https://rag-pipeline.vercel.app/docs
```

---

## ⚙️ Configuration Details

### `vercel.json`

```json
{
  "version": 2,
  "builds": [
    {
      "src": "api.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "api.py"
    }
  ]
}
```

This tells Vercel to:

1. Build a Python environment with your dependencies
2. Route all requests to `api.py`
3. The FastAPI `app` object is automatically detected

### Environment Variables

Vercel injects environment variables into your serverless functions. Your `config.py` reads them:

```python
from dotenv import load_dotenv
import os

load_dotenv()

DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "student_db")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
```

---

## 🔄 CI/CD & Auto-Deployment

Vercel automatically deploys when you push to your repository:

1. **Connect GitHub/GitLab**: In Vercel dashboard, connect your repo
2. **Branch Deployments**:
   - `main` branch → Production (https://rag-pipeline.vercel.app)
   - Other branches → Preview URLs
3. **Auto-Deploy**: Every push triggers a new deployment

---

## 📊 Cold Starts & Performance

**Cold Start**: When a serverless function hasn't been called recently, it needs to start up. This can take 5-30 seconds the first time.

**Performance Tips**:

1. Use connection pooling for PostgreSQL (set `pool_pre_ping=True` in SQLAlchemy)
2. Cache embeddings after first startup
3. Warm up your API periodically with health checks
4. Consider increasing memory allocation for embedding tasks

### Example: Increase Memory

In `vercel.json`:

```json
{
  "builds": [
    {
      "src": "api.py",
      "use": "@vercel/python",
      "config": {
        "maxLambdaSize": "500mb"
      }
    }
  ]
}
```

---

## 🛡️ Security Best Practices

1. **API Keys**: Use Vercel's environment variables (encrypted at rest)
2. **Database**: Use VPC/private networks if supported by your DB provider
3. **CORS**: Add CORS middleware if needed:

   ```python
   from fastapi.middleware.cors import CORSMiddleware

   app.add_middleware(
       CORSMiddleware,
       allow_origins=["*"],  # Restrict in production
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```

4. **Rate Limiting**: Consider adding rate limiting middleware
5. **Secrets**: Never commit `.env` file or API keys to version control

---

## 🐛 Debugging

### View Logs

```bash
# Using Vercel CLI
vercel logs <deployment-url>

# Or in the dashboard: Settings → Deployments → [Deployment] → Logs
```

### Common Issues

**Problem**: `ModuleNotFoundError: No module named 'chromadb'`

- **Solution**: Ensure all dependencies are in `requirements.txt` and commit it to git

**Problem**: Database connection timeout

- **Solution**:
  - Check DB credentials in environment variables
  - Verify firewall/security group allows Vercel IPs
  - Ensure PostgreSQL database is running and accessible

**Problem**: Cold start too long

- **Solution**:
  - Increase lambda size in `vercel.json`
  - Use Railway or Supabase for faster database responses
  - Pre-warm embeddings cache

**Problem**: Out of memory during embedding

- **Solution**:
  - Reduce `TOP_K_RESULTS` in `config.py`
  - Use smaller embedding model
  - Increase lambda size to 512MB or 1GB

---

## 📈 Scaling & Limits

Vercel's Free Plan:

- Max 12 serverless functions per project
- Cold starts included
- Good for testing and low traffic

Vercel Pro Plan:

- Higher limits
- Faster deployments
- Priority support

For production with high traffic:

- Consider AWS Lambda, Google Cloud Run, or Azure Functions directly
- Use dedicated databases with auto-scaling

---

## 🚀 Next Steps

1. Deploy to Vercel (follow Quick Start above)
2. Test all endpoints
3. Set up custom domain (optional)
4. Monitor performance and logs
5. Scale or optimize as needed

---

## 📚 Additional Resources

- [Vercel Python Docs](https://vercel.com/docs/functions/serverless-functions/python)
- [FastAPI on Vercel](https://github.com/vercel/examples/tree/main/python/fastapi)
- [Railway PostgreSQL](https://railway.app/template/postgreSQL)
- [Supabase PostgreSQL](https://supabase.com)
- [Gemini API Docs](https://ai.google.dev)

---

## 🎯 Summary

Your RAG Pipeline is now deployed to Vercel! Key points:

✅ Serverless Python FastAPI app  
✅ Cloud PostgreSQL database  
✅ Environment variables for secrets  
✅ Auto-deploys on git push  
✅ Global edge network via Vercel  
✅ API docs at `/docs`

Ready to scale and serve millions of requests! 🎉
