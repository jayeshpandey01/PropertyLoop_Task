# Portfolio Chat Backend

A FastAPI backend with RAG (Retrieval-Augmented Generation) capabilities for analyzing portfolio data from CSV files using local open-source models.

## Features

- **RAG Pipeline**: Uses sentence-transformers for embeddings and Llama-2 for text generation
- **Local Vector Store**: FAISS for fast similarity search
- **CSV Data Integration**: Loads holdings.csv and trades.csv into searchable documents
- **Aggregation Queries**: Direct pandas computations for totals, averages, and groupings
- **Session Management**: In-memory chat history per session
- **CORS Enabled**: Ready for React frontend integration

## Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Edit `.env` with your settings:
- `HUGGINGFACE_TOKEN`: Required for Llama-2 access (get from https://huggingface.co/settings/tokens)
- CSV file paths (default: `../dataset/holdings.csv` and `../dataset/trades.csv`)

### 3. Hugging Face Setup

1. Create account at https://huggingface.co/
2. Generate access token at https://huggingface.co/settings/tokens
3. Request access to `meta-llama/Llama-2-7b-chat-hf` model
4. Add token to `.env` file

### 4. Data Requirements

Ensure your CSV files exist at the specified paths:
- `dataset/holdings.csv`
- `dataset/trades.csv`

The system will automatically convert each row into searchable documents.

## Running the Server

```bash
# From the backend directory
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Health Check
```bash
GET /health
```

Response:
```json
{
  "status": "ok"
}
```

### Chat
```bash
POST /chat
```

Request:
```json
{
  "session_id": "optional-session-id",
  "message": "What are my top holdings?",
  "top_k": 5
}
```

Response:
```json
{
  "session_id": "generated-or-provided-id",
  "answer": "Based on your data...",
  "sources": [
    {"file": "holdings.csv", "row_index": 0},
    {"file": "trades.csv", "row_index": 15}
  ]
}
```

## Example Usage

```bash
# Health check
curl http://localhost:8000/health

# Chat query
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is my total PnL?",
    "top_k": 5
  }'
```

## Supported Query Types

### RAG Queries
- General questions about your data
- Specific row lookups
- Contextual analysis

### Aggregation Queries (Direct Pandas)
- "top holdings by value"
- "net position per symbol"
- "total PnL"
- "total quantity"
- "average buy price"

## Architecture

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app and endpoints
│   ├── rag.py           # RAG pipeline with FAISS + Llama-2
│   ├── data.py          # CSV loading and pandas operations
│   └── schemas.py       # Pydantic models
├── requirements.txt     # Python dependencies
├── .env.example        # Environment template
└── README.md           # This file
```

## Error Handling

- Missing CSV files: Clear error messages on startup
- Invalid queries: Graceful fallback responses
- Model loading issues: Detailed logging for troubleshooting
- Authentication errors: Clear guidance for Hugging Face setup

## Performance Notes

- First startup may take several minutes to download models
- Subsequent starts are faster with cached models
- Memory usage: ~8GB RAM recommended for Llama-2-7b
- Consider using smaller models for development (e.g., Llama-2-7b-chat-hf)

## Development

```bash
# Install in development mode
pip install -e .

# Run with auto-reload
uvicorn app.main:app --reload --port 8000

# View API docs
open http://localhost:8000/docs
```