import os
import logging
from typing import List, Dict, Tuple
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import torch
from .data import DataLoader

logger = logging.getLogger(__name__)

class RAGPipeline:
    def __init__(self, data_loader: DataLoader, embedding_model: str, llm_model: str, hf_token: str):
        self.data_loader = data_loader
        self.embedding_model_name = embedding_model
        self.llm_model_name = llm_model
        self.hf_token = hf_token
        
        # Initialize models
        self.embedding_model = None
        self.llm_pipeline = None
        self.tokenizer = None
        self.index = None
        
        # Chat sessions
        self.chat_sessions = {}
        self.max_history = int(os.getenv("MAX_CHAT_HISTORY", "10"))
    
    def initialize(self) -> bool:
        """Initialize embedding model, LLM, and vector store"""
        try:
            # Load embedding model
            logger.info(f"Loading embedding model: {self.embedding_model_name}")
            self.embedding_model = SentenceTransformer(self.embedding_model_name)
            
            # Create embeddings for documents
            logger.info("Creating document embeddings...")
            embeddings = self.embedding_model.encode(self.data_loader.documents)
            
            # Build FAISS index
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dimension)  # Inner product for similarity
            
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embeddings)
            self.index.add(embeddings.astype('float32'))
            
            logger.info(f"Built FAISS index with {self.index.ntotal} vectors")
            
            # Load LLM
            logger.info(f"Loading LLM: {self.llm_model_name}")
            
            # Set up authentication
            if self.hf_token:
                os.environ["HUGGINGFACE_HUB_TOKEN"] = self.hf_token
            
            # Load tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.llm_model_name,
                token=self.hf_token,
                trust_remote_code=True
            )
            
            model = AutoModelForCausalLM.from_pretrained(
                self.llm_model_name,
                token=self.hf_token,
                torch_dtype=torch.float16,
                device_map="auto",
                trust_remote_code=True
            )
            
            # Create pipeline
            self.llm_pipeline = pipeline(
                "text-generation",
                model=model,
                tokenizer=self.tokenizer,
                torch_dtype=torch.float16,
                device_map="auto"
            )
            
            logger.info("RAG pipeline initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error initializing RAG pipeline: {str(e)}")
            return False
    
    def retrieve(self, query: str, top_k: int = 5) -> Tuple[List[str], List[Dict]]:
        """Retrieve most relevant documents"""
        try:
            # Encode query
            query_embedding = self.embedding_model.encode([query])
            faiss.normalize_L2(query_embedding)
            
            # Search
            scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
            
            # Get documents and metadata
            retrieved_docs = []
            retrieved_metadata = []
            
            for idx in indices[0]:
                if idx < len(self.data_loader.documents):
                    retrieved_docs.append(self.data_loader.documents[idx])
                    retrieved_metadata.append(self.data_loader.metadata[idx])
            
            return retrieved_docs, retrieved_metadata
            
        except Exception as e:
            logger.error(f"Error during retrieval: {str(e)}")
            return [], []
    
    def generate_answer(self, query: str, context_docs: List[str], chat_history: List[Dict] = None) -> str:
        """Generate answer using LLM"""
        try:
            # Build context
            context = "\n".join([f"Document {i+1}: {doc}" for i, doc in enumerate(context_docs)])
            
            # Build chat history context
            history_context = ""
            if chat_history:
                for msg in chat_history[-4:]:  # Last 4 messages
                    history_context += f"{msg['role'].title()}: {msg['content']}\n"
            
            # Create prompt
            prompt = f"""<s>[INST] You are a helpful assistant that answers questions based strictly on the provided data context. 

{history_context}

Context from CSV data:
{context}

Question: {query}

Rules:
1. Answer ONLY based on the provided context
2. If the answer is not supported by the context, say "I don't know based on the data"
3. Never invent numbers or information
4. Be concise and accurate
5. Reference specific data points when possible

Answer: [/INST]"""

            # Generate response
            response = self.llm_pipeline(
                prompt,
                max_new_tokens=256,
                temperature=0.1,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            # Extract generated text
            generated_text = response[0]['generated_text']
            answer = generated_text.split("[/INST]")[-1].strip()
            
            return answer
            
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            return "I apologize, but I encountered an error while processing your question."
    
    def chat(self, session_id: str, message: str, top_k: int = 5) -> Tuple[str, List[Dict]]:
        """Main chat function"""
        try:
            # Check for aggregation queries first
            agg_result, agg_sources = self.data_loader.compute_aggregation(message)
            if agg_result:
                # Update chat history
                self._update_chat_history(session_id, message, agg_result)
                return agg_result, agg_sources
            
            # Regular RAG flow
            retrieved_docs, retrieved_metadata = self.retrieve(message, top_k)
            
            if not retrieved_docs:
                answer = "I don't know based on the data."
                sources = []
            else:
                # Get chat history
                chat_history = self.chat_sessions.get(session_id, [])
                
                # Generate answer
                answer = self.generate_answer(message, retrieved_docs, chat_history)
                sources = retrieved_metadata
            
            # Update chat history
            self._update_chat_history(session_id, message, answer)
            
            return answer, sources
            
        except Exception as e:
            logger.error(f"Error in chat: {str(e)}")
            return "I apologize, but I encountered an error while processing your question.", []
    
    def _update_chat_history(self, session_id: str, user_message: str, assistant_message: str):
        """Update chat history for session"""
        if session_id not in self.chat_sessions:
            self.chat_sessions[session_id] = []
        
        history = self.chat_sessions[session_id]
        history.append({"role": "user", "content": user_message})
        history.append({"role": "assistant", "content": assistant_message})
        
        # Keep only last N messages
        if len(history) > self.max_history * 2:  # *2 because each turn has user + assistant
            history = history[-(self.max_history * 2):]
            self.chat_sessions[session_id] = history