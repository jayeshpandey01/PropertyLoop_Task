# Portfolio Analytics Chat Application

<div align="center">
  <h3>🤖 AI-Powered Portfolio Analytics Platform</h3>
  <p>A modern, full-stack application combining React/Next.js frontend with FastAPI backend featuring RAG (Retrieval-Augmented Generation) capabilities</p>
  
  [![Next.js](https://img.shields.io/badge/Next.js-16-black?style=flat-square&logo=next.js)](https://nextjs.org/)
  [![React](https://img.shields.io/badge/React-19-blue?style=flat-square&logo=react)](https://reactjs.org/)
  [![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-green?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com/)
  [![Python](https://img.shields.io/badge/Python-3.8+-yellow?style=flat-square&logo=python)](https://python.org/)
  [![TypeScript](https://img.shields.io/badge/TypeScript-5-blue?style=flat-square&logo=typescript)](https://typescriptlang.org/)
</div>

---

## 📋 Table of Contents

- [📸 Demo](#-demo)
- [🎯 Overview](#-overview)
- [✨ Key Features](#-key-features)
- [🏗️ Architecture](#️-architecture)
- [📋 Project Structure](#-project-structure)
- [🚀 Getting Started](#-getting-started)
- [📊 Data Format](#-data-format)
- [🔌 API Endpoints](#-api-endpoints)
- [💡 Example Queries](#-example-queries)
- [🔧 Configuration](#-configuration)
- [🐛 Troubleshooting](#-troubleshooting)
- [📚 Technologies Used](#-technologies-used)

---

## 📸 Demo

### Application Screenshot
<div align="center">
  <img src="docs/media/app-screenshot.png" alt="Portfolio Analytics Chat Interface" width="800"/>
</div>

### 🎥 Video Demo
<div align="center">
  
  **[📹 Watch Demo Video](docs/media/demo-video.mp4)**
  
  *Click the link above to download and view the full demo video*
</div>

> **Note**: The video demonstrates the full functionality of the portfolio analytics chat interface, including natural language queries, real-time responses, and data visualization.

## 🎯 Overview

This application enables portfolio managers and investors to interact with their portfolio data through a conversational AI interface. Ask natural language questions about your portfolio data and receive beautifully formatted, data-driven insights.

The system analyzes holdings and trades data from CSV files, providing intelligent responses to complex portfolio queries using a combination of:

<table>
<tr>
<td align="center"><strong>🔍 Semantic Search</strong><br/>Sentence transformers for document embeddings</td>
<td align="center"><strong>🗄️ Vector Database</strong><br/>FAISS for fast similarity search</td>
</tr>
<tr>
<td align="center"><strong>🤖 Large Language Model</strong><br/>Llama-2-7b-chat-hf for natural language generation</td>
<td align="center"><strong>📊 Direct Analytics</strong><br/>Pandas-based aggregations for precise calculations</td>
</tr>
</table>

## ✨ Key Features

### 🤖 Intelligent Query Processing
- **RAG Pipeline**: Retrieves relevant data and generates contextual answers
- **Aggregation Queries**: Direct pandas computations for accurate metrics
- **Session Management**: Maintains chat history for contextual conversations
- **Multi-source Analysis**: Analyzes both holdings and trades data

### 📊 Portfolio Analytics
- **Fund Performance Analysis**: Rank funds by YTD P&L with return percentages
- **Holdings Analysis**: View top holdings by market value
- **PnL Tracking**: Track profit/loss across multiple time periods (DTD, QTD, MTD, YTD)
- **Trade Summary**: Analyze trading activity and volumes
- **Diversification Analysis**: Portfolio allocation breakdown by fund
- **Net Position Calculation**: Aggregate positions by security

### 💬 Conversational Interface
- **Natural Language Queries**: Ask questions in plain English
- **Beautiful Formatting**: Responses include formatted tables and analysis
- **Source Attribution**: See which data rows support each answer
- **Multi-turn Conversations**: Maintain context across multiple questions
- **Real-time Backend Status**: Visual indicator of backend connectivity

### 🎨 Modern UI/UX
- **Dark Theme**: Professional dark interface with gradient accents
- **Responsive Design**: Works seamlessly on desktop and tablet
- **Smooth Animations**: Polished transitions and loading states
- **Sidebar Navigation**: Easy chat management and history
- **Sample Questions**: Quick-start suggestions for new users

## 🏗️ Architecture

### Frontend Stack
<div align="center">

```mermaid
graph TD
    A[Next.js 16] --> B[React 19]
    B --> C[TypeScript]
    C --> D[Tailwind CSS]
    D --> E[Radix UI Components]
    E --> F[React Hook Form]
    F --> G[Zod Validation]
    G --> H[Recharts]
```

</div>

**Key Frontend Components:**
- `app/page.tsx` - Main chatbot interface
- `components/chatbot/` - Chat UI components (chat-area, sidebar, message-list)
- `hooks/use-chat.ts` - Chat state management and API communication
- `types/chat.ts` - TypeScript interfaces for chat data

### Backend Stack
<div align="center">

```mermaid
graph TD
    A[FastAPI 0.104.1] --> B[Python 3.x]
    B --> C[Sentence Transformers]
    C --> D[Llama-2-7b-chat-hf]
    D --> E[FAISS Vector Store]
    E --> F[Pandas]
    F --> G[Uvicorn ASGI Server]
```

</div>

**Key Backend Modules:**
- `backend/app/main.py` - FastAPI application and endpoints
- `backend/app/rag.py` - RAG pipeline implementation
- `backend/app/data.py` - CSV loading and data processing
- `backend/app/schemas.py` - Pydantic models for request/response

### Data Flow
<div align="center">

```mermaid
flowchart TD
    A[User Query] --> B[Frontend Next.js]
    B --> C[API Request HTTP POST]
    C --> D[Backend FastAPI]
    D --> E{Query Type?}
    E -->|Aggregation| F[Direct Pandas Computation]
    E -->|RAG| G[RAG Pipeline]
    G --> H[Embed Query Sentence Transformers]
    H --> I[Search FAISS Index]
    I --> J[Retrieve Top-K Documents]
    J --> K[Generate Answer Llama-2]
    F --> L[API Response JSON]
    K --> L
    L --> M[Frontend Display]
    M --> N[Formatted Answer + Sources]
```

</div>

## 📋 Project Structure

```
.
├── app/                          # Next.js app directory
│   ├── page.tsx                 # Main chatbot page
│   ├── layout.tsx               # Root layout
│   └── globals.css              # Global styles
├── components/
│   ├── chatbot/                 # Chat UI components
│   │   ├── chat-area.tsx        # Main chat interface
│   │   ├── chat-item.tsx        # Chat list item
│   │   ├── message-list.tsx     # Message display
│   │   ├── quick-actions.tsx    # Quick action buttons
│   │   └── sidebar.tsx          # Navigation sidebar
│   ├── ui/                      # Shadcn UI components (50+ components)
│   └── theme-provider.tsx       # Theme configuration
├── hooks/
│   ├── use-chat.ts              # Chat logic and API calls
│   ├── use-mobile.ts            # Mobile detection
│   └── use-toast.ts             # Toast notifications
├── types/
│   └── chat.ts                  # TypeScript interfaces
├── lib/
│   └── utils.ts                 # Utility functions
├── docs/
│   └── media/                   # Documentation media files
│       ├── app-screenshot.png   # Application screenshot
│       └── demo-video.mp4       # Demo video
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── rag.py               # RAG pipeline
│   │   ├── data.py              # Data loading & processing
│   │   ├── schemas.py           # Pydantic models
│   │   └── __init__.py
│   ├── requirements.txt         # Python dependencies
│   ├── .env.example             # Environment template
│   └── README.md                # Backend documentation
├── dataset/
│   ├── holdings.csv             # Portfolio holdings data
│   └── trades.csv               # Trading activity data
├── public/                      # Static assets
├── package.json                 # Frontend dependencies
├── tsconfig.json                # TypeScript configuration
├── next.config.mjs              # Next.js configuration
└── README.md                    # This file
```

## 🚀 Getting Started

### Prerequisites
<div align="center">

| Requirement | Version | Purpose |
|-------------|---------|---------|
| **Node.js** | 18+ | Frontend development |
| **Python** | 3.8+ | Backend development |
| **Hugging Face Account** | - | Llama-2 model access |
| **Git** | - | Version control |

</div>

### 🎯 Quick Start

<details>
<summary><strong>📱 Frontend Setup</strong></summary>

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Start development server:**
   ```bash
   npm run dev
   ```

3. **Access the application:**
   - Open http://localhost:3000 in your browser
   - You should see the Portfolio Analytics Chat interface

</details>

<details>
<summary><strong>🔧 Backend Setup</strong></summary>

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment:**
   ```bash
   cp .env.example .env
   ```

5. **Set up Hugging Face access:**
   - Go to https://huggingface.co/settings/tokens
   - Create a new token with "Read" permissions
   - Request access to `meta-llama/Llama-2-7b-chat-hf` model
   - Add your token to `.env`:
     ```bash
     HUGGINGFACE_TOKEN=your_token_here
     ```

6. **Verify data files:**
   - Ensure `dataset/holdings.csv` exists
   - Ensure `dataset/trades.csv` exists
   - Update paths in `.env` if needed

7. **Start the backend server:**
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

8. **Verify backend is running:**
   - Check http://localhost:8000/docs for API documentation
   - Check http://localhost:8000/health for health status

</details>

### 🚀 Full Stack Startup

<details>
<summary><strong>Complete Setup Commands</strong></summary>

**Terminal 1 - Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Hugging Face token
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
npm run dev
```

**Access the application:**
- 🌐 Frontend: http://localhost:3000
- 🔧 Backend API: http://localhost:8000
- 📚 API Docs: http://localhost:8000/docs

</details>

## 📊 Data Format

### Holdings CSV (`dataset/holdings.csv`)
Portfolio holdings data with the following columns:
- `AsOfDate` - Date of the record
- `PortfolioName` - Fund/portfolio name
- `SecName` - Security name
- `Qty` - Quantity held
- `Price` - Current price
- `MV_Base` - Market value in base currency
- `PL_DTD`, `PL_QTD`, `PL_MTD`, `PL_YTD` - Profit/loss for different periods
- Additional fields: Strategy, Custodian, Direction, Security Type, etc.

### Trades CSV (`dataset/trades.csv`)
Trading activity data with columns like:
- `TradeTypeName` - Buy or Sell
- `Name` - Security name
- `Quantity` - Trade quantity
- `Price` - Trade price
- Additional trade metadata

## 🔌 API Endpoints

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

### Chat Endpoint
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

## 💡 Example Queries

The system supports various types of queries:

### Fund Performance Analysis
- "Which funds performed better based on yearly profit and loss?"
- "Show me top performing funds"
- "What are the worst performing funds?"
- "Analyze portfolio diversification"

### Holdings Analysis
- "What are my top holdings by value?"
- "What is my total market value?"
- "Show me holdings by portfolio"

### PnL Analysis
- "What is my total PnL?"
- "Show me PnL breakdown by period"
- "Which funds have positive returns?"

### Trading Analysis
- "Show me trade summary"
- "What is my net position per symbol?"
- "What is the average buy price?"
- "How many trades have I made?"

## 🔧 Configuration

### Environment Variables (`.env`)

```bash
# Hugging Face Configuration
HUGGINGFACE_TOKEN=your_token_here

# Data Paths
HOLDINGS_CSV_PATH=../dataset/holdings.csv
TRADES_CSV_PATH=../dataset/trades.csv

# Model Settings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
LLM_MODEL=meta-llama/Llama-2-7b-chat-hf
MAX_CHAT_HISTORY=10
DEFAULT_TOP_K=5
```

### Frontend Configuration
- **API Base URL**: `http://localhost:8000` (configured in `hooks/use-chat.ts`)
- **Storage**: LocalStorage for chat history (key: `resumate-chats`)
- **Theme**: Dark mode with gradient accents

## 🎨 UI Components

The application uses **Shadcn UI** with **Radix UI** primitives and **Tailwind CSS**:

- **50+ Pre-built Components**: Button, Input, Dialog, Card, Table, etc.
- **Responsive Design**: Mobile-first approach with Tailwind breakpoints
- **Dark Theme**: Professional dark interface with CSS variables
- **Animations**: Smooth transitions and loading states
- **Icons**: Lucide React icons throughout

## 🔐 Security Considerations

1. **CORS Configuration**: Backend allows requests from `http://localhost:3000`
2. **Environment Variables**: Sensitive tokens stored in `.env` (not committed)
3. **Input Validation**: Pydantic models validate all API requests
4. **Error Handling**: Graceful error messages without exposing internals

## 📈 Performance Notes

- **First Startup**: May take 5-10 minutes to download models (~7GB)
- **Subsequent Starts**: Faster with cached models
- **Memory Requirements**: ~8GB RAM recommended for Llama-2-7b
- **Vector Search**: FAISS provides fast similarity search
- **Aggregation Queries**: Direct pandas operations for instant results

## 🐛 Troubleshooting

### Backend Won't Start
- Check Python version: `python --version` (need 3.8+)
- Verify dependencies: `pip install -r requirements.txt`
- Check Hugging Face token: Ensure `HUGGINGFACE_TOKEN` is set
- Check file paths: Verify CSV files exist at specified paths

### "Backend Offline" Message
- Ensure backend is running: `uvicorn app.main:app --reload --port 8000`
- Check port 8000 is not in use: `lsof -i :8000`
- Verify CORS configuration in `backend/app/main.py`

### Model Access Denied
- Request access to Llama-2 model on Hugging Face
- Verify token has "Read" permissions
- Ensure token is correctly set in `.env`

### Out of Memory
- Close other applications
- Consider using smaller model: `Llama-2-7b-chat-hf` (already configured)
- Increase system swap space

### CSV Not Found
- Verify file paths in `.env`
- Check file permissions
- Ensure CSV files are in correct format

## 📚 Technologies Used

### Frontend
- **Next.js 16** - React framework with SSR
- **React 19** - UI library
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first CSS
- **Shadcn UI** - Component library
- **Radix UI** - Accessible components
- **React Hook Form** - Form management
- **Zod** - Schema validation
- **Recharts** - Data visualization
- **Lucide React** - Icons
- **Vercel Analytics** - Usage tracking

### Backend
- **FastAPI 0.104.1** - Modern Python web framework
- **Uvicorn** - ASGI server
- **Sentence Transformers** - Embedding model
- **Transformers** - Hugging Face models
- **Torch** - Deep learning framework
- **FAISS** - Vector similarity search
- **Pandas** - Data manipulation
- **Python-dotenv** - Environment configuration
- **Pydantic** - Data validation

## 📝 Development

### Build for Production
```bash
npm run build
npm start
```

### Linting
```bash
npm run lint
```

### Backend API Documentation
Visit http://localhost:8000/docs for interactive Swagger UI

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## 📄 License

This project is provided as-is for portfolio analysis purposes.

## 🙏 Acknowledgments

- Built with [Next.js](https://nextjs.org/)
- UI components from [Shadcn UI](https://ui.shadcn.com/)
- Icons from [Lucide React](https://lucide.dev/)
- Backend powered by [FastAPI](https://fastapi.tiangolo.com/)
- Models from [Hugging Face](https://huggingface.co/)
- Vector search with [FAISS](https://github.com/facebookresearch/faiss)

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review backend logs: `backend/app/main.py`
3. Check frontend console: Browser DevTools
4. Verify API documentation: http://localhost:8000/docs

---

