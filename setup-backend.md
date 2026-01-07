# Backend Setup Guide

## Quick Start

1. **Install Python dependencies**:
```bash
cd backend
pip install -r requirements.txt
```

2. **Set up environment**:
```bash
cp .env.example .env
```

3. **Configure Hugging Face access**:
   - Go to https://huggingface.co/settings/tokens
   - Create a new token with "Read" permissions
   - Request access to `meta-llama/Llama-2-7b-chat-hf` model
   - Add your token to `.env`:
   ```
   HUGGINGFACE_TOKEN=your_token_here
   ```

4. **Ensure your CSV files exist**:
   - `dataset/holdings.csv`
   - `dataset/trades.csv`

5. **Start the backend**:
```bash
uvicorn app.main:app --reload --port 8000
```

6. **Start the frontend** (in another terminal):
```bash
npm run dev
```

## Test the Connection

Visit http://localhost:3000 and you should see:
- Green "Backend online" indicator in the top-right
- Portfolio-specific welcome message and sample questions
- Ability to ask questions about your data

## Sample Questions to Try

- "What are my top holdings by value?"
- "What is my total PnL?"
- "Show me net position per symbol"
- "What is my average buy price?"

## Troubleshooting

- **Backend offline**: Check that the FastAPI server is running on port 8000
- **Model access denied**: Ensure you've requested access to the Llama-2 model on Hugging Face
- **CSV not found**: Verify your CSV files exist in the `dataset/` folder
- **Memory issues**: The Llama-2-7b model requires ~8GB RAM

## Architecture

The system now uses:
- **Frontend**: React with TypeScript (port 3000)
- **Backend**: FastAPI with RAG pipeline (port 8000)
- **Models**: Sentence-transformers + Llama-2-7b-chat-hf
- **Vector Store**: FAISS for similarity search
- **Data**: Your CSV files converted to searchable documents