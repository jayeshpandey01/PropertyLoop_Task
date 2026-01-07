import pandas as pd
import os
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

class DataLoader:
    def __init__(self, holdings_path: str, trades_path: str):
        self.holdings_path = holdings_path
        self.trades_path = trades_path
        self.holdings_df = None
        self.trades_df = None
        self.documents = []
        self.metadata = []
    
    def load_data(self) -> bool:
        """Load and validate CSV files"""
        try:
            # Check if files exist
            if not os.path.exists(self.holdings_path):
                logger.error(f"Holdings CSV not found at: {self.holdings_path}")
                return False
            
            if not os.path.exists(self.trades_path):
                logger.error(f"Trades CSV not found at: {self.trades_path}")
                return False
            
            # Load CSVs
            self.holdings_df = pd.read_csv(self.holdings_path)
            self.trades_df = pd.read_csv(self.trades_path)
            
            logger.info(f"Loaded holdings: {len(self.holdings_df)} rows")
            logger.info(f"Loaded trades: {len(self.trades_df)} rows")
            
            # Convert to documents
            self._create_documents()
            
            return True
            
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            return False
    
    def _create_documents(self):
        """Convert CSV rows to document strings with metadata"""
        self.documents = []
        self.metadata = []
        
        # Process holdings
        for idx, row in self.holdings_df.iterrows():
            doc_parts = [f"FILE: holdings.csv", f"ROW: {idx}"]
            for col, val in row.items():
                doc_parts.append(f"{col}={val}")
            
            document = " | ".join(doc_parts)
            self.documents.append(document)
            self.metadata.append({"file": "holdings.csv", "row_index": idx})
        
        # Process trades
        for idx, row in self.trades_df.iterrows():
            doc_parts = [f"FILE: trades.csv", f"ROW: {idx}"]
            for col, val in row.items():
                doc_parts.append(f"{col}={val}")
            
            document = " | ".join(doc_parts)
            self.documents.append(document)
            self.metadata.append({"file": "trades.csv", "row_index": idx})
        
        logger.info(f"Created {len(self.documents)} documents")
    
    def validate_data_availability(self, required_columns: List[str], df_name: str = "holdings") -> Tuple[bool, str]:
        """Validate if required columns are available in the specified dataframe"""
        df = self.holdings_df if df_name == "holdings" else self.trades_df
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            available_columns = list(df.columns)
            error_msg = f"Missing required columns in {df_name} data: {missing_columns}. Available columns: {available_columns}"
            return False, error_msg
        
        return True, ""

    def get_helpful_suggestions(self, query: str) -> str:
        """Provide helpful suggestions based on available data"""
        suggestions = []
        
        # Check what data is available and suggest relevant queries
        if "PortfolioName" in self.holdings_df.columns and "PL_YTD" in self.holdings_df.columns:
            suggestions.append("- 'Which funds performed better based on yearly profit and loss?'")
        
        if "MV_Base" in self.holdings_df.columns:
            suggestions.append("- 'What are my top holdings by value?'")
            suggestions.append("- 'What is my total market value?'")
        
        pnl_columns = ["PL_DTD", "PL_QTD", "PL_MTD", "PL_YTD"]
        if any(col in self.holdings_df.columns for col in pnl_columns):
            suggestions.append("- 'What is my total PnL?'")
        
        if "TradeTypeName" in self.trades_df.columns:
            suggestions.append("- 'Show me trade summary'")
        
        if not suggestions:
            suggestions.append("- Please check your data format and column names")
        
        return "\n".join(suggestions)
        """Get dataframe by file name"""
        if file_name == "holdings.csv":
            return self.holdings_df
        elif file_name == "trades.csv":
            return self.trades_df
        else:
            raise ValueError(f"Unknown file: {file_name}")
    
    def format_currency(self, value):
        """Format currency values with proper formatting"""
        if abs(value) >= 1_000_000_000:
            return f"${value/1_000_000_000:,.2f}B"
        elif abs(value) >= 1_000_000:
            return f"${value/1_000_000:,.2f}M"
        elif abs(value) >= 1_000:
            return f"${value/1_000:,.2f}K"
        else:
            return f"${value:,.2f}"

    def format_number(self, value):
        """Format large numbers with proper formatting"""
        if abs(value) >= 1_000_000_000:
            return f"{value/1_000_000_000:,.2f}B"
        elif abs(value) >= 1_000_000:
            return f"{value/1_000_000:,.2f}M"
        elif abs(value) >= 1_000:
            return f"{value/1_000:,.2f}K"
        else:
            return f"{value:,.0f}"

    def create_table_markdown(self, df, title=""):
        """Create a markdown table from DataFrame"""
        if df.empty:
            return "No data available"
        
        # Format numeric columns
        formatted_df = df.copy()
        for col in formatted_df.columns:
            if formatted_df[col].dtype in ['float64', 'int64']:
                if 'MV' in col or 'Value' in col or 'Cash' in col or 'Principal' in col:
                    formatted_df[col] = formatted_df[col].apply(self.format_currency)
                elif 'Qty' in col or 'Quantity' in col:
                    formatted_df[col] = formatted_df[col].apply(self.format_number)
                elif 'Price' in col:
                    formatted_df[col] = formatted_df[col].apply(lambda x: f"${x:,.2f}")
                else:
                    formatted_df[col] = formatted_df[col].apply(lambda x: f"{x:,.2f}")
        
        # Create markdown table
        result = f"## {title}\n\n" if title else ""
        
        # Header
        headers = " | ".join(formatted_df.columns)
        separator = " | ".join(["---"] * len(formatted_df.columns))
        result += f"| {headers} |\n| {separator} |\n"
        
        # Rows
        for _, row in formatted_df.iterrows():
            row_data = " | ".join(str(val) for val in row.values)
            result += f"| {row_data} |\n"
        
        return result

    def get_dataframe(self, file_name: str) -> pd.DataFrame:
        """Get dataframe by file name"""
        if file_name == "holdings.csv":
            return self.holdings_df
        elif file_name == "trades.csv":
            return self.trades_df
        else:
            raise ValueError(f"Unknown file: {file_name}")

    def compute_aggregation(self, query: str) -> Tuple[str, List[Dict]]:
        """Compute aggregations directly with pandas"""
        query_lower = query.lower()
        
        try:
            # Fund performance analysis by yearly P&L
            if ("fund" in query_lower or "portfolio" in query_lower) and ("performance" in query_lower or "performed" in query_lower or "best" in query_lower or "worst" in query_lower):
                # Validate required columns
                is_valid, error_msg = self.validate_data_availability(["PL_YTD", "PortfolioName"], "holdings")
                if not is_valid:
                    return f"Sorry, I cannot analyze fund performance. {error_msg}\n\n**Try asking:**\n{self.get_helpful_suggestions(query)}", []
                
                if "PL_YTD" in self.holdings_df.columns and "PortfolioName" in self.holdings_df.columns:
                    # Calculate fund performance metrics
                    fund_performance = self.holdings_df.groupby("PortfolioName").agg({
                        "PL_YTD": "sum",
                        "MV_Base": ["sum", "count"],
                        "Qty": "sum"
                    }).round(2)
                    
                    # Flatten column names
                    fund_performance.columns = ["YTD_PnL", "Total_MV", "Holdings_Count", "Total_Qty"]
                    fund_performance = fund_performance.reset_index()
                    
                    # Calculate performance metrics
                    fund_performance["PnL_Return_Pct"] = ((fund_performance["YTD_PnL"] / fund_performance["Total_MV"]) * 100).round(2)
                    fund_performance["Avg_PnL_per_Holding"] = (fund_performance["YTD_PnL"] / fund_performance["Holdings_Count"]).round(2)
                    
                    # Sort by YTD P&L (best performers first)
                    fund_performance = fund_performance.sort_values("YTD_PnL", ascending=False)
                    
                    # Create performance ranking
                    fund_performance["Rank"] = range(1, len(fund_performance) + 1)
                    
                    # Select and rename columns for display
                    display_df = fund_performance[["Rank", "PortfolioName", "YTD_PnL", "PnL_Return_Pct", "Total_MV", "Holdings_Count"]].copy()
                    display_df.columns = ["Rank", "Fund Name", "YTD P&L", "Return %", "Market Value", "Holdings"]
                    
                    # Add performance classification
                    display_df["Performance"] = display_df["YTD P&L"].apply(
                        lambda x: "🟢 Outperforming" if x > 0 else "🔴 Underperforming" if x < -1000000 else "🟡 Neutral"
                    )
                    
                    sources = [{"file": "holdings.csv", "row_index": 0}]
                    
                    # Create comprehensive analysis
                    total_funds = len(display_df)
                    profitable_funds = len(display_df[display_df["YTD P&L"] > 0])
                    best_performer = display_df.iloc[0]
                    worst_performer = display_df.iloc[-1]
                    
                    analysis_summary = f"""## Fund Performance Analysis (YTD)

**Portfolio Summary:**
- **Total Funds Analyzed:** {total_funds}
- **Profitable Funds:** {profitable_funds} ({(profitable_funds/total_funds*100):.1f}%)
- **Best Performer:** {best_performer['Fund Name']} ({self.format_currency(best_performer['YTD P&L'])})
- **Worst Performer:** {worst_performer['Fund Name']} ({self.format_currency(worst_performer['YTD P&L'])})

"""
                    
                    table_md = self.create_table_markdown(display_df, "Fund Performance Ranking")
                    
                    return analysis_summary + table_md, sources
            
            # Top performing funds (positive P&L only)
            if ("top" in query_lower or "best" in query_lower) and ("fund" in query_lower or "portfolio" in query_lower):
                # Validate required columns
                is_valid, error_msg = self.validate_data_availability(["PL_YTD", "PortfolioName"], "holdings")
                if not is_valid:
                    return f"Sorry, I cannot show top performing funds. {error_msg}\n\n**Try asking:**\n{self.get_helpful_suggestions(query)}", []
                
                if "PL_YTD" in self.holdings_df.columns and "PortfolioName" in self.holdings_df.columns:
                    fund_pnl = self.holdings_df.groupby("PortfolioName").agg({
                        "PL_YTD": "sum",
                        "MV_Base": "sum",
                        "Qty": "sum"
                    }).round(2)
                    
                    # Only positive performers
                    top_funds = fund_pnl[fund_pnl["PL_YTD"] > 0].sort_values("PL_YTD", ascending=False).head(10)
                    top_funds = top_funds.reset_index()
                    top_funds.columns = ["Fund Name", "YTD P&L", "Market Value", "Total Quantity"]
                    
                    # Add return percentage
                    top_funds["Return %"] = ((top_funds["YTD P&L"] / top_funds["Market Value"]) * 100).round(2)
                    
                    sources = [{"file": "holdings.csv", "row_index": 0}]
                    table_md = self.create_table_markdown(top_funds, "Top Performing Funds (YTD)")
                    
                    return table_md, sources
            
            # Worst performing funds (negative P&L only)
            if ("worst" in query_lower or "bottom" in query_lower or "underperform" in query_lower) and ("fund" in query_lower or "portfolio" in query_lower):
                if "PL_YTD" in self.holdings_df.columns and "PortfolioName" in self.holdings_df.columns:
                    fund_pnl = self.holdings_df.groupby("PortfolioName").agg({
                        "PL_YTD": "sum",
                        "MV_Base": "sum",
                        "Qty": "sum"
                    }).round(2)
                    
                    # Only negative performers
                    worst_funds = fund_pnl[fund_pnl["PL_YTD"] < 0].sort_values("PL_YTD", ascending=True).head(10)
                    worst_funds = worst_funds.reset_index()
                    worst_funds.columns = ["Fund Name", "YTD P&L", "Market Value", "Total Quantity"]
                    
                    # Add return percentage
                    worst_funds["Return %"] = ((worst_funds["YTD P&L"] / worst_funds["Market Value"]) * 100).round(2)
                    
                    sources = [{"file": "holdings.csv", "row_index": 0}]
                    table_md = self.create_table_markdown(worst_funds, "Underperforming Funds (YTD)")
                    
                    return table_md, sources
            
            # Fund diversification analysis
            if ("diversification" in query_lower or "allocation" in query_lower) and ("fund" in query_lower or "portfolio" in query_lower):
                if "PortfolioName" in self.holdings_df.columns and "MV_Base" in self.holdings_df.columns:
                    fund_allocation = self.holdings_df.groupby("PortfolioName")["MV_Base"].sum().sort_values(ascending=False)
                    total_portfolio_value = fund_allocation.sum()
                    
                    fund_allocation_df = fund_allocation.reset_index()
                    fund_allocation_df.columns = ["Fund Name", "Market Value"]
                    fund_allocation_df["Allocation %"] = ((fund_allocation_df["Market Value"] / total_portfolio_value) * 100).round(2)
                    fund_allocation_df["Cumulative %"] = fund_allocation_df["Allocation %"].cumsum().round(2)
                    
                    sources = [{"file": "holdings.csv", "row_index": 0}]
                    
                    concentration_analysis = f"""## Portfolio Diversification Analysis

**Total Portfolio Value:** {self.format_currency(total_portfolio_value)}
**Number of Funds:** {len(fund_allocation_df)}
**Top 3 Funds Concentration:** {fund_allocation_df.head(3)['Allocation %'].sum():.1f}%

"""
                    
                    table_md = self.create_table_markdown(fund_allocation_df, "Fund Allocation Breakdown")
                    
                    return concentration_analysis + table_md, sources
            
            # Top holdings by market value
            if "top holdings" in query_lower and ("value" in query_lower or "mv" in query_lower):
                if "MV_Base" in self.holdings_df.columns:
                    result_df = self.holdings_df.nlargest(10, "MV_Base")[["SecName", "MV_Base", "Qty", "PortfolioName"]].copy()
                    result_df.columns = ["Security Name", "Market Value", "Quantity", "Fund"]
                    
                    sources = [{"file": "holdings.csv", "row_index": int(idx)} for idx in result_df.index]
                    table_md = self.create_table_markdown(result_df, "Top Holdings by Market Value")
                    return table_md, sources
            
            # Net position per security
            if "net position" in query_lower and ("symbol" in query_lower or "security" in query_lower):
                if "Quantity" in self.trades_df.columns and "Name" in self.trades_df.columns:
                    # Group by security name and sum quantities
                    buy_trades = self.trades_df[self.trades_df["TradeTypeName"] == "Buy"].copy()
                    sell_trades = self.trades_df[self.trades_df["TradeTypeName"] == "Sell"].copy()
                    
                    buy_summary = buy_trades.groupby("Name")["Quantity"].sum().reset_index()
                    sell_summary = sell_trades.groupby("Name")["Quantity"].sum().reset_index()
                    
                    # Merge and calculate net
                    import pandas as pd
                    net_positions = pd.merge(buy_summary, sell_summary, on="Name", how="outer", suffixes=("_buy", "_sell"))
                    net_positions = net_positions.fillna(0)
                    net_positions["Net Position"] = net_positions["Quantity_buy"] - net_positions["Quantity_sell"]
                    result_df = net_positions[["Name", "Net Position"]].head(10)
                    result_df.columns = ["Security Name", "Net Position"]
                    
                    sources = [{"file": "trades.csv", "row_index": 0}]
                    table_md = self.create_table_markdown(result_df, "Net Position by Security")
                    return table_md, sources
            
            # Total PnL from holdings
            if "total pnl" in query_lower or "total p&l" in query_lower:
                pnl_columns = ["PL_DTD", "PL_QTD", "PL_MTD", "PL_YTD"]
                available_pnl = [col for col in pnl_columns if col in self.holdings_df.columns]
                
                if available_pnl:
                    pnl_data = []
                    for col in available_pnl:
                        total = self.holdings_df[col].sum()
                        period_name = col.replace("PL_", "").replace("_", " ")
                        pnl_data.append({"Period": period_name, "PnL": total})
                    
                    import pandas as pd
                    pnl_df = pd.DataFrame(pnl_data)
                    
                    sources = [{"file": "holdings.csv", "row_index": 0}]
                    table_md = self.create_table_markdown(pnl_df, "Total PnL Summary")
                    return table_md, sources
            
            # Total market value
            if "total" in query_lower and ("value" in query_lower or "mv" in query_lower):
                if "MV_Base" in self.holdings_df.columns:
                    total_mv = self.holdings_df["MV_Base"].sum()
                    formatted_mv = self.format_currency(total_mv)
                    
                    # Add breakdown by top portfolios
                    portfolio_summary = self.holdings_df.groupby("PortfolioName")["MV_Base"].sum().nlargest(5).reset_index()
                    portfolio_summary.columns = ["Portfolio", "Market Value"]
                    
                    sources = [{"file": "holdings.csv", "row_index": 0}]
                    
                    result = f"## Total Portfolio Market Value\n\n**{formatted_mv}**\n\n"
                    result += self.create_table_markdown(portfolio_summary, "Top 5 Portfolios by Value")
                    
                    return result, sources
            
            # Average price from trades
            if "average" in query_lower and "price" in query_lower:
                if "Price" in self.trades_df.columns:
                    avg_price = self.trades_df["Price"].mean()
                    buy_avg = self.trades_df[self.trades_df["TradeTypeName"] == "Buy"]["Price"].mean()
                    sell_avg = self.trades_df[self.trades_df["TradeTypeName"] == "Sell"]["Price"].mean()
                    
                    import pandas as pd
                    price_data = [
                        {"Trade Type": "All Trades", "Average Price": avg_price},
                        {"Trade Type": "Buy Trades", "Average Price": buy_avg},
                        {"Trade Type": "Sell Trades", "Average Price": sell_avg}
                    ]
                    price_df = pd.DataFrame(price_data)
                    
                    sources = [{"file": "trades.csv", "row_index": 0}]
                    table_md = self.create_table_markdown(price_df, "Average Trade Prices")
                    return table_md, sources
            
            # Trade summary
            if "trade" in query_lower and ("summary" in query_lower or "count" in query_lower):
                buy_trades = self.trades_df[self.trades_df["TradeTypeName"] == "Buy"]
                sell_trades = self.trades_df[self.trades_df["TradeTypeName"] == "Sell"]
                
                buy_count = len(buy_trades)
                sell_count = len(sell_trades)
                total_trades = len(self.trades_df)
                
                buy_volume = buy_trades["Quantity"].sum() if not buy_trades.empty else 0
                sell_volume = sell_trades["Quantity"].sum() if not sell_trades.empty else 0
                
                import pandas as pd
                summary_data = [
                    {"Metric": "Total Trades", "Value": total_trades},
                    {"Metric": "Buy Trades", "Value": buy_count},
                    {"Metric": "Sell Trades", "Value": sell_count},
                    {"Metric": "Buy Volume", "Value": buy_volume},
                    {"Metric": "Sell Volume", "Value": sell_volume}
                ]
                summary_df = pd.DataFrame(summary_data)
                
                sources = [{"file": "trades.csv", "row_index": 0}]
                table_md = self.create_table_markdown(summary_df, "Trading Activity Summary")
                return table_md, sources
            
        except Exception as e:
            logger.error(f"Error computing aggregation: {str(e)}")
            return None, []
        
        # If no specific aggregation matched, return None to indicate no match found
        return None, []