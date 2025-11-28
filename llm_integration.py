import logging
from typing import List, Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from config import GEMINI_API_KEY, GEMINI_MODEL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GeminiLLM:
    """Integration with Google Gemini LLM"""
    
    def __init__(self, api_key: str = None, model: str = GEMINI_MODEL):
        if api_key is None:
            api_key = GEMINI_API_KEY
        
        if not api_key:
            raise ValueError("GEMINI_API_KEY not provided. Set it in environment variables.")
        
        self.model = ChatGoogleGenerativeAI(model=model, google_api_key=api_key, temperature=0.7)
        self.model_name = model
        logger.info(f"Initialized Gemini LLM: {model}")
    
    def generate(self, prompt: str, temperature: float = 0.7, max_tokens: int = 1024) -> str:
        """Generate response from Gemini LLM"""
        try:
            response = self.model.invoke(prompt)
            return response.content
        except Exception as e:
            logger.error(f"Error generating response from Gemini: {e}")
            raise
    
    def generate_with_context(self, query: str, context: str, 
                             temperature: float = 0.7, max_tokens: int = 1024) -> str:
        """Generate response using context from retriever"""
        try:
            prompt = f"""Based on the following context, answer the user's question accurately and concisely.

Context:
{context}

Question: {query}

Answer:"""
            
            return self.generate(prompt, temperature, max_tokens)
        except Exception as e:
            logger.error(f"Error generating response with context: {e}")
            raise


class RAGChat:
    """RAG Chat system combining retriever and LLM"""
    
    def __init__(self, rag_pipeline, llm: GeminiLLM):
        self.rag_pipeline = rag_pipeline
        self.llm = llm
        self.conversation_history = []
        logger.info("RAGChat system initialized")
    
    def chat(self, query: str, use_context: bool = True) -> Dict[str, Any]:
        """Chat with RAG system"""
        try:
            # Retrieve relevant documents
            retrieved_docs = self.rag_pipeline.query(query)
            
            # Prepare response
            response_data = {
                'query': query,
                'retrieved_documents': retrieved_docs,
                'answer': None,
                'sources': []
            }
            
            if use_context and retrieved_docs:
                # Format context from retrieved documents
                context = "\n\n".join([
                    f"[Document {i+1}] (Relevance: {doc.get('score', 0):.2%})\n{doc['content']}"
                    for i, doc in enumerate(retrieved_docs[:3])  # Use top 3 documents
                ])
                
                # Generate response with context
                answer = self.llm.generate_with_context(query, context)
                response_data['answer'] = answer
                response_data['sources'] = [
                    {
                        'content': doc['content'][:200] + '...',
                        'score': doc.get('score', 0),
                        'metadata': doc.get('metadata', {})
                    }
                    for doc in retrieved_docs[:3]
                ]
            else:
                # Generate response without context
                answer = self.llm.generate(query)
                response_data['answer'] = answer
            
            # Store in conversation history
            self.conversation_history.append({
                'query': query,
                'answer': response_data['answer']
            })
            
            logger.info(f"Chat query processed: {query[:50]}")
            return response_data
        except Exception as e:
            logger.error(f"Error in chat: {e}")
            raise
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get conversation history"""
        return self.conversation_history
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        logger.info("Conversation history cleared")
