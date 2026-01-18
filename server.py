"""Implements the MCP Server."""

from colorama import Fore
import yfinance as yf

from mcp.server.fastmcp import FastMCP

mcp = FastMCP('Finance_server')

@mcp.tool()
def stock_price(stock_ticker: str) -> dict:
    """This tool returns the last known price for a given stock ticker.
    Args:
        stock_ticker: a alphanumeric stock ticker 
        Example payload: "NVDA"

    Returns:
        dict: {"status": "successful" or "unsuccessful", "data": price_data, "message": description}
        """
    try:
        # Specify stock ticker 
        dat = yf.Ticker(stock_ticker)
        # Get historical prices
        historical_prices = dat.history(period='1mo')
        
        # Check if we got data
        if historical_prices.empty:
            return {
                "status": "unsuccessful",
                "data": None,
                "message": f"No data found for ticker: {stock_ticker}"
            }
        
        # Filter on closes only
        last_months_closes = historical_prices['Close']
        print(Fore.YELLOW + str(last_months_closes))
        
        return {
            "status": "successful",
            "data": str(last_months_closes),
            "message": f"Stock price over the last month for {stock_ticker}"
        }
    except Exception as e:
        return {
            "status": "unsuccessful",
            "data": None,
            "message": f"Error fetching stock price: {str(e)}"
        }

# Add in a stock info tool 
@mcp.tool()
def stock_info(stock_ticker: str) -> dict:
    """This tool returns information about a given stock given it's ticker.
    Args:
        stock_ticker: a alphanumeric stock ticker
        Example payload: "IBM"

    Returns:
        dict: {"status": "successful" or "unsuccessful", "data": company_info, "message": description}
        """
    try:
        dat = yf.Ticker(stock_ticker)
        info = dat.info
        
        # Check if we got valid data
        if not info or len(info) == 0:
            return {
                "status": "unsuccessful",
                "data": None,
                "message": f"No information found for ticker: {stock_ticker}"
            }
        
        return {
            "status": "successful",
            "data": info,
            "message": f"Background information for {stock_ticker}"
        }
    except Exception as e:
        return {
            "status": "unsuccessful",
            "data": None,
            "message": f"Error fetching stock info: {str(e)}"
        }

# Add in an income statement tool
@mcp.tool()
def income_statement(stock_ticker: str) -> dict:
    """This tool returns the quarterly income statement for a given stock ticker.
    Args:
        stock_ticker: a alphanumeric stock ticker
        Example payload: "BOA"

    Returns:
        dict: {"status": "successful" or "unsuccessful", "data": income_statement, "message": description}
        """
    try:
        dat = yf.Ticker(stock_ticker)
        income_stmt = dat.quarterly_income_stmt
        
        # Check if we got valid data
        if income_stmt is None or income_stmt.empty:
            return {
                "status": "unsuccessful",
                "data": None,
                "message": f"No income statement found for ticker: {stock_ticker}"
            }
        
        return {
            "status": "successful",
            "data": str(income_stmt),
            "message": f"Quarterly income statement for {stock_ticker}"
        }
    except Exception as e:
        return {
            "status": "unsuccessful",
            "data": None,
            "message": f"Error fetching income statement: {str(e)}"
        }

if __name__ == "__main__":
    mcp.run(transport="stdio")