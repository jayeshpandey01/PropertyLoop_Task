import os
import uuid
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from .schemas import ChatRequest, ChatResponse, HealthResponse, Source
from .data import DataLoader
from .rag import RAGPipeline

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables
data_loader = None
rag_pipeline = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    global data_loader, rag_pipeline
    
    # Startup
    logger.info("Starting up backend...")
    
    # Get configuration
    holdings_path = os.getenv("HOLDINGS_CSV_PATH", "../dataset/holdings.csv")
    trades_path = os.getenv("TRADES_CSV_PATH", "../dataset/trades.csv")
    embedding_model = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    llm_model = os.getenv("LLM_MODEL", "meta-llama/Llama-2-7b-chat-hf")
    hf_token = os.getenv("HUGGINGFACE_TOKEN")
    
    if not hf_token:
        logger.warning("HUGGINGFACE_TOKEN not set. You may need this for Llama-2 access.")
    
    # Initialize data loader
    data_loader = DataLoader(holdings_path, trades_path)
    if not data_loader.load_data():
        logger.error("Failed to load CSV data. Check file paths and permissions.")
        raise RuntimeError("Data loading failed")
    
    # Initialize RAG pipeline
    rag_pipeline = RAGPipeline(data_loader, embedding_model, llm_model, hf_token)
    if not rag_pipeline.initialize():
        logger.error("Failed to initialize RAG pipeline. Check model access and tokens.")
        raise RuntimeError("RAG pipeline initialization failed")
    
    logger.info("Backend startup complete!")
    
    yield
    
    # Shutdown
    logger.info("Shutting down backend...")

# Create FastAPI app
app = FastAPI(
    title="Portfolio Chat API",
    description="RAG-powered chat API for portfolio data analysis",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(status="ok")

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat endpoint with RAG"""
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Validate top_k
        if request.top_k < 1 or request.top_k > 20:
            raise HTTPException(status_code=400, detail="top_k must be between 1 and 20")
        
        # Process chat
        answer, sources_data = rag_pipeline.chat(session_id, request.message, request.top_k)
        
        # Convert sources to response format
        sources = [Source(file=src["file"], row_index=src["row_index"]) for src in sources_data]
        
        return ChatResponse(
            session_id=session_id,
            answer=answer,
            sources=sources
        )
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)