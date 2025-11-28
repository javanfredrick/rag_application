import logging
from typing import List, Dict, Any
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import numpy as np
import os
from config import CHROMA_DB_PATH, COLLECTION_NAME, EMBEDDING_MODEL, EMBEDDING_DIMENSION, CHUNK_SIZE, CHUNK_OVERLAP, TOP_K_RESULTS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating embeddings using sentence-transformers"""
    
    def __init__(self, model_name: str = EMBEDDING_MODEL):
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.dimension = EMBEDDING_DIMENSION
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts"""
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=False)
            return [embedding.tolist() if hasattr(embedding, 'tolist') else list(embedding) 
                   for embedding in embeddings]
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise
    
    def embed_query(self, query: str) -> List[float]:
        """Generate embedding for a single query"""
        try:
            embedding = self.model.encode(query, convert_to_numpy=False)
            return embedding.tolist() if hasattr(embedding, 'tolist') else list(embedding)
        except Exception as e:
            logger.error(f"Error embedding query: {e}")
            raise


class DataIngestion:
    """Handles data ingestion from various sources"""
    
    def __init__(self):
        logger.info("Initializing DataIngestion service")
    
    def ingest_from_database(self, students: List[Any]) -> List[str]:
        """Convert database records to text documents"""
        documents = []
        try:
            for student in students:
                doc = f"""
                Student ID: {student.student_id}
                Name: {student.first_name} {student.last_name}
                Email: {student.email}
                Major: {student.major}
                GPA: {student.gpa}
                Enrollment Date: {student.enrollment_date}
                Graduation Date: {student.graduation_date}
                Phone: {student.phone}
                Address: {student.address}, {student.city}, {student.state} {student.zip_code}
                Date of Birth: {student.date_of_birth}
                Nationality: {student.nationality}
                """.strip()
                documents.append(doc)
            
            logger.info(f"Ingested {len(documents)} documents from database")
            return documents
        except Exception as e:
            logger.error(f"Error during data ingestion: {e}")
            raise


class TextChunker:
    """Handles text chunking with overlap"""
    
    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        logger.info(f"TextChunker initialized with chunk_size={chunk_size}, overlap={chunk_overlap}")
    
    def chunk_texts(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Split texts into chunks with overlap"""
        chunks = []
        chunk_id = 0
        
        try:
            for doc_id, text in enumerate(texts):
                doc_chunks = self._chunk_single_text(text, doc_id, chunk_id)
                chunks.extend(doc_chunks)
                chunk_id += len(doc_chunks)
            
            logger.info(f"Created {len(chunks)} chunks from {len(texts)} documents")
            return chunks
        except Exception as e:
            logger.error(f"Error chunking texts: {e}")
            raise
    
    def _chunk_single_text(self, text: str, doc_id: int, start_chunk_id: int) -> List[Dict[str, Any]]:
        """Chunk a single text"""
        chunks = []
        text_length = len(text)
        
        for i in range(0, text_length, self.chunk_size - self.chunk_overlap):
            chunk_text = text[i:i + self.chunk_size]
            
            if len(chunk_text.strip()) > 10:  # Only add non-trivial chunks
                chunks.append({
                    'id': f"chunk_{start_chunk_id + len(chunks)}",
                    'content': chunk_text,
                    'doc_id': doc_id,
                    'start_pos': i,
                    'end_pos': min(i + self.chunk_size, text_length)
                })
        
        return chunks


class VectorStore:
    """Manages ChromaDB vector storage"""
    
    def __init__(self, persist_path: str = CHROMA_DB_PATH, collection_name: str = COLLECTION_NAME):
        self.persist_path = persist_path
        self.collection_name = collection_name
        
        # Create directory if it doesn't exist
        os.makedirs(persist_path, exist_ok=True)
        
        # Initialize ChromaDB client with new API
        self.client = chromadb.PersistentClient(path=persist_path)
        self.collection = None
        logger.info(f"VectorStore initialized with path: {persist_path}")
    
    def create_collection(self):
        """Create or get collection"""
        try:
            # Delete existing collection if it exists
            try:
                self.client.delete_collection(name=self.collection_name)
                logger.info(f"Deleted existing collection: {self.collection_name}")
            except:
                pass
            
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            logger.info(f"Created collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error creating collection: {e}")
            raise
        except Exception as e:
            logger.error(f"Error creating collection: {e}")
            raise
    
    def add_documents(self, chunks: List[Dict[str, Any]], embeddings: List[List[float]]):
        """Add documents to vector store"""
        try:
            ids = [chunk['id'] for chunk in chunks]
            documents = [chunk['content'] for chunk in chunks]
            metadatas = [{'doc_id': chunk['doc_id'], 'start_pos': chunk['start_pos']} 
                        for chunk in chunks]
            
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas
            )
            logger.info(f"Added {len(chunks)} documents to vector store")
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {e}")
            raise
    
    def persist(self):
        """Persist vector store to disk"""
        try:
            self.client.persist()
            logger.info("Vector store persisted to disk")
        except Exception as e:
            logger.warning(f"Vector store persistence may not be fully supported: {e}")


class Retriever:
    """Retrieves relevant documents based on queries"""
    
    def __init__(self, vector_store: VectorStore, embedding_service: EmbeddingService, 
                 top_k: int = TOP_K_RESULTS):
        self.vector_store = vector_store
        self.embedding_service = embedding_service
        self.top_k = top_k
        logger.info(f"Retriever initialized with top_k={top_k}")
    
    def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve top-k most relevant documents"""
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.embed_query(query)
            
            # Search in vector store
            results = self.vector_store.collection.query(
                query_embeddings=[query_embedding],
                n_results=self.top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format results
            retrieved_docs = []
            if results and results['documents']:
                for i, doc in enumerate(results['documents'][0]):
                    retrieved_docs.append({
                        'content': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'distance': results['distances'][0][i] if results['distances'] else 0,
                        'score': 1 - (results['distances'][0][i] / 2) if results['distances'] else 0  # Convert distance to similarity
                    })
            
            logger.info(f"Retrieved {len(retrieved_docs)} documents for query: {query[:50]}")
            return retrieved_docs
        except Exception as e:
            logger.error(f"Error retrieving documents: {e}")
            raise


class RAGPipeline:
    """Main RAG pipeline orchestrator"""
    
    def __init__(self):
        self.data_ingestion = DataIngestion()
        self.text_chunker = TextChunker()
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        self.retriever = None
        logger.info("RAG Pipeline initialized")
    
    def build_pipeline(self, students: List[Any]):
        """Build the complete RAG pipeline"""
        try:
            logger.info("Starting RAG pipeline build...")
            
            # Step 1: Ingest data
            logger.info("Step 1: Data Ingestion")
            documents = self.data_ingestion.ingest_from_database(students)
            
            # Step 2: Chunk texts
            logger.info("Step 2: Text Chunking")
            chunks = self.text_chunker.chunk_texts(documents)
            
            # Step 3: Generate embeddings
            logger.info("Step 3: Embedding Generation")
            chunk_contents = [chunk['content'] for chunk in chunks]
            embeddings = self.embedding_service.embed_texts(chunk_contents)
            
            # Step 4: Store in vector database
            logger.info("Step 4: Vector Storage")
            self.vector_store.create_collection()
            self.vector_store.add_documents(chunks, embeddings)
            self.vector_store.persist()
            
            # Step 5: Initialize retriever
            logger.info("Step 5: Retriever Initialization")
            self.retriever = Retriever(self.vector_store, self.embedding_service)
            
            logger.info("RAG pipeline build completed successfully!")
            
        except Exception as e:
            logger.error(f"Error building RAG pipeline: {e}")
            raise
    
    def query(self, query: str) -> List[Dict[str, Any]]:
        """Query the RAG pipeline"""
        if self.retriever is None:
            raise ValueError("Pipeline not built. Call build_pipeline first.")
        return self.retriever.retrieve(query)
