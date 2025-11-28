import os
import sys
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

from db_setup import init_database, DatabaseSetup
from rag_pipeline import RAGPipeline
from llm_integration import GeminiLLM, RAGChat
from config import GEMINI_API_KEY


def initialize_app():
    """Initialize the entire application"""
    try:
        logger.info("="*60)
        logger.info("Initializing RAG Application")
        logger.info("="*60)
        
        # Step 1: Setup Database
        logger.info("\n[Step 1] Setting up PostgreSQL Database...")
        db_setup = init_database()
        student_count = db_setup.get_student_count()
        logger.info(f"✓ Database ready with {student_count} student records")
        
        # Step 2: Initialize RAG Pipeline
        logger.info("\n[Step 2] Initializing RAG Pipeline...")
        rag_pipeline = RAGPipeline()
        
        # Step 3: Build RAG Pipeline
        logger.info("\n[Step 3] Building RAG Pipeline with student data...")
        students = db_setup.get_all_students()
        rag_pipeline.build_pipeline(students)
        logger.info("✓ RAG Pipeline built successfully")
        
        # Step 4: Initialize LLM
        logger.info("\n[Step 4] Initializing Gemini LLM...")
        if not GEMINI_API_KEY:
            logger.warning("⚠ GEMINI_API_KEY not set. Set it in .env file to use LLM features")
            llm = None
        else:
            llm = GeminiLLM()
            logger.info("✓ Gemini LLM initialized")
        
        # Step 5: Initialize RAG Chat
        logger.info("\n[Step 5] Initializing RAG Chat System...")
        if llm:
            chat_system = RAGChat(rag_pipeline, llm)
            logger.info("✓ RAG Chat System ready")
        else:
            chat_system = None
        
        logger.info("\n" + "="*60)
        logger.info("✓ Application initialization complete!")
        logger.info("="*60)
        
        return {
            'rag_pipeline': rag_pipeline,
            'llm': llm,
            'chat_system': chat_system,
            'db_setup': db_setup
        }
    
    except Exception as e:
        logger.error(f"Error initializing application: {e}", exc_info=True)
        raise


def run_interactive_chat(chat_system: RAGChat):
    """Run interactive chat loop"""
    logger.info("\n" + "="*60)
    logger.info("RAG Chat System - Interactive Mode")
    logger.info("="*60)
    logger.info("Type 'exit' to quit, 'history' to see conversation history\n")
    
    while True:
        try:
            query = input("You: ").strip()
            
            if query.lower() == 'exit':
                logger.info("Exiting chat...")
                break
            
            if query.lower() == 'history':
                history = chat_system.get_conversation_history()
                if history:
                    logger.info("\n--- Conversation History ---")
                    for i, h in enumerate(history, 1):
                        logger.info(f"{i}. Q: {h['query'][:50]}...")
                        logger.info(f"   A: {h['answer'][:100]}...\n")
                else:
                    logger.info("No conversation history yet.\n")
                continue
            
            if not query:
                continue
            
            logger.info("\nProcessing query...")
            response = chat_system.chat(query)
            
            logger.info(f"\nAnswer: {response['answer']}")
            
            if response['sources']:
                logger.info("\nSources:")
                for i, source in enumerate(response['sources'], 1):
                    logger.info(f"  {i}. Relevance: {source['score']:.2%}")
                    logger.info(f"     {source['content'][:80]}...")
            
            logger.info("")
        
        except KeyboardInterrupt:
            logger.info("\nExiting chat...")
            break
        except Exception as e:
            logger.error(f"Error in chat: {e}")


def run_demo_queries(rag_pipeline: RAGPipeline, chat_system: RAGChat = None):
    """Run demo queries"""
    demo_queries = [
        "Tell me about students from California",
        "What is the average GPA mentioned in the data?",
        "Find students studying Computer Science",
        "Show me information about international students",
    ]
    
    logger.info("\n" + "="*60)
    logger.info("Running Demo Queries")
    logger.info("="*60 + "\n")
    
    for i, query in enumerate(demo_queries, 1):
        logger.info(f"Demo Query {i}: {query}")
        logger.info("-" * 40)
        
        if chat_system:
            response = chat_system.chat(query)
            logger.info(f"Answer: {response['answer'][:200]}...")
        else:
            # Just retrieve documents without LLM
            retrieved = rag_pipeline.query(query)
            logger.info(f"Retrieved {len(retrieved)} relevant documents:")
            for j, doc in enumerate(retrieved[:2], 1):
                logger.info(f"  {j}. {doc['content'][:100]}...")
        
        logger.info("")


def main():
    """Main entry point"""
    try:
        # Initialize application
        components = initialize_app()
        rag_pipeline = components['rag_pipeline']
        chat_system = components['chat_system']
        
        # Run demo queries
        run_demo_queries(rag_pipeline, chat_system)
        
        # Run interactive chat if LLM is available
        if chat_system:
            logger.info("\nStarting interactive chat...\n")
            run_interactive_chat(chat_system)
        else:
            logger.info("\nLLM not available. Skipping interactive chat.")
            logger.info("To enable chat, set GEMINI_API_KEY in .env file")
    
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
