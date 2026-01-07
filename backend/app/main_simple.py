import os
import uuid
import logging
import pandas as pd
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from .schemas import ChatRequest, ChatResponse, HealthResponse, Source
from .data import DataLoader

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables
data_loader = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    global data_loader
    
    # Startup
    logger.info("Starting up simple backend...")
    
    # Get configuration
    holdings_path = os.getenv("HOLDINGS_CSV_PATH", "../dataset/holdings.csv")
    trades_path = os.getenv("TRADES_CSV_PATH", "../dataset/trades.csv")
    
    # Initialize data loader
    data_loader = DataLoader(holdings_path, trades_path)
    if not data_loader.load_data():
        logger.error("Failed to load CSV data. Check file paths and permissions.")
        raise RuntimeError("Data loading failed")
    
    logger.info("Simple backend startup complete!")
    
    yield
    
    # Shutdown
    logger.info("Shutting down simple backend...")

# Create FastAPI app
app = FastAPI(
    title="Portfolio Chat API (Simple)",
    description="Simple RAG-powered chat API for portfolio data analysis",
    version="1.0.0-simple",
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
    """Simple chat endpoint without LLM - provides data analysis with intelligent fallbacks"""
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Validate top_k
        if request.top_k < 1 or request.top_k > 20:
            raise HTTPException(status_code=400, detail="top_k must be between 1 and 20")
        
        # Check for aggregation queries first
        agg_result, agg_sources = data_loader.compute_aggregation(request.message)
        if agg_result:
            sources = [Source(file=src["file"], row_index=src["row_index"]) for src in agg_sources]
            return ChatResponse(
                session_id=session_id,
                answer=agg_result,
                sources=sources
            )
        
        # Try to provide relevant data based on keywords in the query
        query_lower = request.message.lower()
        
        # Portfolio/Fund related queries
        if any(word in query_lower for word in ["portfolio", "fund", "performance", "return", "profit", "loss"]):
            if "PortfolioName" in data_loader.holdings_df.columns and "PL_YTD" in data_loader.holdings_df.columns:
                # Show basic fund overview
                fund_summary = data_loader.holdings_df.groupby("PortfolioName").agg({
                    "MV_Base": "sum",
                    "PL_YTD": "sum"
                }).round(2).head(5)
                fund_summary = fund_summary.reset_index()
                fund_summary.columns = ["Fund Name", "Market Value", "YTD P&L"]
                
                # Format the data
                for idx, row in fund_summary.iterrows():
                    if pd.notna(row["Market Value"]):
                        fund_summary.at[idx, "Market Value"] = data_loader.format_currency(row["Market Value"])
                    if pd.notna(row["YTD P&L"]):
                        fund_summary.at[idx, "YTD P&L"] = data_loader.format_currency(row["YTD P&L"])
                
                table_md = data_loader.create_table_markdown(fund_summary, "Fund Overview")
                sources = [Source(file="holdings.csv", row_index=0)]
                
                answer = f"{table_md}\n\n*For detailed fund performance analysis, try asking: 'Which funds performed better based on yearly profit and loss?'*"
            else:
                answer = "I don't have sufficient fund performance data to answer your question. Please check if the required columns (PortfolioName, PL_YTD) are available in your holdings data."
                sources = []
        
        # Holdings related queries
        elif any(word in query_lower for word in ["holding", "position", "security", "stock", "bond"]):
            if "SecName" in data_loader.holdings_df.columns and "MV_Base" in data_loader.holdings_df.columns:
                holdings_sample = data_loader.holdings_df.head(5)[["SecName", "MV_Base", "Qty", "PortfolioName"]].copy()
                holdings_sample.columns = ["Security Name", "Market Value", "Quantity", "Fund"]
                
                # Format the data
                for idx, row in holdings_sample.iterrows():
                    if pd.notna(row["Market Value"]):
                        holdings_sample.at[idx, "Market Value"] = data_loader.format_currency(row["Market Value"])
                    if pd.notna(row["Quantity"]):
                        holdings_sample.at[idx, "Quantity"] = data_loader.format_number(row["Quantity"])
                
                table_md = data_loader.create_table_markdown(holdings_sample, "Sample Holdings")
                sources = [Source(file="holdings.csv", row_index=i) for i in range(min(5, len(data_loader.holdings_df)))]
                
                answer = f"{table_md}\n\n*Showing 5 of {len(data_loader.holdings_df)} total holdings. For top holdings by value, ask: 'What are my top holdings by value?'*"
            else:
                answer = "I don't have sufficient holdings data to answer your question. Please check if the required columns are available in your data."
                sources = []
        
        # Trading related queries
        elif any(word in query_lower for word in ["trade", "trading", "buy", "sell", "transaction"]):
            if "Name" in data_loader.trades_df.columns and "TradeTypeName" in data_loader.trades_df.columns:
                trades_sample = data_loader.trades_df.head(5)[["Name", "TradeTypeName", "Quantity", "Price", "TradeDate"]].copy()
                trades_sample.columns = ["Security", "Type", "Quantity", "Price", "Date"]
                
                # Format the data
                for idx, row in trades_sample.iterrows():
                    if pd.notna(row["Price"]):
                        trades_sample.at[idx, "Price"] = f"${row['Price']:,.2f}"
                    if pd.notna(row["Quantity"]):
                        trades_sample.at[idx, "Quantity"] = data_loader.format_number(row["Quantity"])
                
                table_md = data_loader.create_table_markdown(trades_sample, "Recent Trades")
                sources = [Source(file="trades.csv", row_index=i) for i in range(min(5, len(data_loader.trades_df)))]
                
                answer = f"{table_md}\n\n*Showing 5 of {len(data_loader.trades_df)} total trades. For detailed trade analysis, ask: 'Show me trade summary'*"
            else:
                answer = "I don't have sufficient trading data to answer your question. Please check if the required columns are available in your trades data."
                sources = []
        
        # PnL related queries
        elif any(word in query_lower for word in ["pnl", "p&l", "profit", "loss", "gain"]):
            pnl_columns = ["PL_DTD", "PL_QTD", "PL_MTD", "PL_YTD"]
            available_pnl = [col for col in pnl_columns if col in data_loader.holdings_df.columns]
            
            if available_pnl:
                answer = f"I can help you analyze P&L data. Available periods: {', '.join([col.replace('PL_', '') for col in available_pnl])}.\n\nTry asking: 'What is my total PnL?' for a detailed breakdown."
                sources = []
            else:
                answer = "I don't have P&L data available in your holdings. Please check if P&L columns (PL_DTD, PL_QTD, PL_MTD, PL_YTD) are present in your data."
                sources = []
        
        # Value/Market Value queries
        elif any(word in query_lower for word in ["value", "worth", "market value", "total"]):
            if "MV_Base" in data_loader.holdings_df.columns:
                total_mv = data_loader.holdings_df["MV_Base"].sum()
                formatted_mv = data_loader.format_currency(total_mv)
                answer = f"Your total portfolio market value is **{formatted_mv}**.\n\nFor detailed breakdown by portfolio, ask: 'What is my total market value?'"
                sources = [Source(file="holdings.csv", row_index=0)]
            else:
                answer = "I don't have market value data available. Please check if the MV_Base column is present in your holdings data."
                sources = []
        
        # General data overview
        elif any(word in query_lower for word in ["overview", "summary", "data", "what do you have"]):
            total_holdings = len(data_loader.holdings_df)
            total_trades = len(data_loader.trades_df)
            total_mv = data_loader.holdings_df["MV_Base"].sum() if "MV_Base" in data_loader.holdings_df.columns else 0
            
            overview_data = [
                {"Metric": "Total Holdings", "Value": f"{total_holdings:,}"},
                {"Metric": "Total Trades", "Value": f"{total_trades:,}"},
                {"Metric": "Total Market Value", "Value": data_loader.format_currency(total_mv) if total_mv > 0 else "Not Available"}
            ]
            overview_df = pd.DataFrame(overview_data)
            
            table_md = data_loader.create_table_markdown(overview_df, "Portfolio Overview")
            
            answer = f"{table_md}\n\n**Available Analysis:**\n- Fund performance and rankings\n- Holdings analysis by value\n- Trading activity summaries\n- P&L breakdowns by period\n\n*Try asking specific questions about your portfolio data!*"
            sources = []
        
        # Fallback for unrecognized queries
        else:
            # Check if the query seems to be asking for specific data that might not be available
            if any(word in query_lower for word in ["show", "what", "which", "how", "when", "where"]):
                answer = f"""Sorry, I cannot find a specific answer to your question based on the available data.

**I can help you with:**
- 📊 Fund performance analysis: *"Which funds performed better?"*
- 💰 P&L breakdowns: *"What is my total PnL?"*
- 🏦 Portfolio values: *"What is my total market value?"*
- 📈 Holdings analysis: *"Show me top holdings by value"*
- 📋 Trading summaries: *"Show me trade summary"*

**Available Data:**
- Holdings: {len(data_loader.holdings_df):,} records
- Trades: {len(data_loader.trades_df):,} records

Please try asking a more specific question about your portfolio data."""
            else:
                answer = f"""I'm not sure how to help with that question. 

**I specialize in portfolio data analysis. Try asking:**
- "Which funds performed better based on yearly profit and loss?"
- "What are my top holdings by value?"
- "What is my total PnL?"
- "Show me trade summary"

**Your Data:** {len(data_loader.holdings_df):,} holdings, {len(data_loader.trades_df):,} trades available for analysis."""
            
            sources = []
        
        return ChatResponse(
            session_id=session_id,
            answer=answer,
            sources=sources
        )
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        return ChatResponse(
            session_id=request.session_id or str(uuid.uuid4()),
            answer="Sorry, I encountered an error while processing your question. Please try asking a different question about your portfolio data.",
            sources=[]
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)