"""
API module for cloud deployment using FastAPI
This can be deployed to cloud platforms like Google Cloud, AWS, Azure, etc.
"""

import logging
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
import uvicorn

from db_setup import DatabaseSetup
from rag_pipeline import RAGPipeline
from llm_integration import GeminiLLM, RAGChat
from config import GEMINI_API_KEY, LOG_LEVEL

logging.basicConfig(level=LOG_LEVEL)
logger = logging.getLogger(__name__)

# Global application state
app_state = {
    'rag_pipeline': None,
    'chat_system': None,
    'db_setup': None,
    'initialized': False
}


# Pydantic models for API
class QueryRequest(BaseModel):
    """Request model for query endpoint"""
    query: str
    use_context: bool = True


class QueryResponse(BaseModel):
    """Response model for query endpoint"""
    query: str
    answer: str
    sources: List[Dict[str, Any]]
    status: str


class RetrievalResult(BaseModel):
    """Response model for retrieval endpoint"""
    query: str
    documents: List[Dict[str, Any]]
    count: int


class DatabaseStatsResponse(BaseModel):
    """Response model for database stats endpoint"""
    total_students: int
    database_name: str
    status: str


# Initialize FastAPI app
app = FastAPI(
    title="RAG Pipeline API",
    description="Retrieval Augmented Generation API for Student Information",
    version="1.0.0"
)


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    try:
        logger.info("Starting RAG Pipeline API...")
        
        # Initialize database
        db_setup = DatabaseSetup()
        db_setup.create_database()
        db_setup.populate_database()
        app_state['db_setup'] = db_setup
        
        # Initialize RAG pipeline
        rag_pipeline = RAGPipeline()
        students = db_setup.get_all_students()
        rag_pipeline.build_pipeline(students)
        app_state['rag_pipeline'] = rag_pipeline
        
        # Initialize LLM and Chat
        if GEMINI_API_KEY:
            llm = GeminiLLM()
            chat_system = RAGChat(rag_pipeline, llm)
            app_state['chat_system'] = chat_system
            logger.info("Chat system initialized")
        else:
            logger.warning("GEMINI_API_KEY not set. Chat system disabled.")
        
        app_state['initialized'] = True
        logger.info("RAG Pipeline API started successfully")
    
    except Exception as e:
        logger.error(f"Error during startup: {e}")
        raise


@app.get("/health")
async def health_check() -> Dict[str, Any]:
    """Health check endpoint"""
    return {
        "status": "healthy" if app_state['initialized'] else "initializing",
        "version": "1.0.0",
        "chat_enabled": app_state['chat_system'] is not None
    }


@app.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest) -> QueryResponse:
    """Query the RAG system with LLM integration"""
    if not app_state['initialized']:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    if not app_state['chat_system']:
        raise HTTPException(status_code=503, detail="Chat system not available")
    
    try:
        response = app_state['chat_system'].chat(request.query, request.use_context)
        return QueryResponse(
            query=request.query,
            answer=response['answer'],
            sources=response['sources'],
            status="success"
        )
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/retrieve", response_model=RetrievalResult)
async def retrieve_endpoint(request: QueryRequest) -> RetrievalResult:
    """Retrieve relevant documents without LLM"""
    if not app_state['initialized']:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    try:
        documents = app_state['rag_pipeline'].query(request.query)
        return RetrievalResult(
            query=request.query,
            documents=documents,
            count=len(documents)
        )
    except Exception as e:
        logger.error(f"Error retrieving documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats", response_model=DatabaseStatsResponse)
async def database_stats() -> DatabaseStatsResponse:
    """Get database statistics"""
    if not app_state['initialized']:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    try:
        db_setup = app_state['db_setup']
        total_students = db_setup.get_student_count()
        
        return DatabaseStatsResponse(
            total_students=total_students,
            database_name="student_db",
            status="active"
        )
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    """Root endpoint with API info"""
    return {
        "name": "RAG Pipeline API",
        "version": "1.0.0",
        "endpoints": {
            "GET /health": "Health check",
            "GET /stats": "Database statistics",
            "POST /retrieve": "Retrieve relevant documents",
            "POST /query": "Query with LLM integration"
        },
        "docs": "/docs"
    }


def run_api(host: str = "0.0.0.0", port: int = 8000, debug: bool = False):
    """Run the API server

    If `debug` is True we start uvicorn with reload enabled and pass the
    application as an import string so the reloader can work. For normal
    runs we pass the app object directly.
    """
    if debug:
        # Use module import string so uvicorn can spawn a reloader subprocess.
        uvicorn.run(
            "api:app",
            host=host,
            port=port,
            reload=True,
            log_level=LOG_LEVEL.lower()
        )
    else:
        uvicorn.run(
            app,
            host=host,
            port=port,
            log_level=LOG_LEVEL.lower()
        )


if __name__ == "__main__":
    # Local development: start with uvicorn
    # Start without auto-reload to avoid repeated restarts when the
    # application writes files (models, caches).
    run_api(debug=False)

# Vercel/production serverless: the `app` object is imported and used directly.
# No __main__ block runs in serverless environments.
