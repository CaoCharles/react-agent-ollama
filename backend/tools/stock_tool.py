"""
Stock Tool
股票查詢工具
"""
from typing import Any, Dict, List
import logging

from tools.base import BaseTool

logger = logging.getLogger(__name__)


class StockTool(BaseTool):
    """
    Stock price lookup tool using yfinance
    
    Supports:
    - Taiwan stocks: 2330.TW, 2317.TW
    - US stocks: AAPL, GOOGL, TSLA
    - Hong Kong stocks: 0700.HK
    """
    
    @property
    def name(self) -> str:
        return "stock"
    
    @property
    def description(self) -> str:
        return "查詢即時股票價格與相關資訊"
    
    @property
    def usage(self) -> str:
        return "stock[股票代碼]"
    
    @property
    def examples(self) -> List[str]:
        return [
            "stock[2330.TW]",
            "stock[AAPL]",
            "stock[0700.HK]"
        ]
    
    def run(self, params: str) -> Dict[str, Any]:
        """
        Query stock price
        
        Args:
            params: Stock symbol (e.g., 2330.TW, AAPL)
            
        Returns:
            Dict with stock information
        """
        symbol = params.strip().upper()
        
        try:
            import yfinance as yf
            
            # Get stock data
            stock = yf.Ticker(symbol)
            info = stock.info
            
            # Get current price
            current_price = info.get("currentPrice") or info.get("regularMarketPrice")
            previous_close = info.get("previousClose") or info.get("regularMarketPreviousClose")
            
            if current_price is None:
                # Try to get from history
                hist = stock.history(period="1d")
                if not hist.empty:
                    current_price = hist["Close"].iloc[-1]
            
            if current_price is None:
                raise ValueError(f"無法取得股價: {symbol}")
            
            # Calculate change
            change = None
            change_percent = None
            if previous_close and current_price:
                change = round(current_price - previous_close, 2)
                change_percent = round((change / previous_close) * 100, 2)
            
            # Get currency
            currency = info.get("currency", "USD")
            if ".TW" in symbol or ".TWO" in symbol:
                currency = "TWD"
            elif ".HK" in symbol:
                currency = "HKD"
            
            return {
                "symbol": symbol,
                "name": info.get("shortName") or info.get("longName") or symbol,
                "price": round(current_price, 2),
                "currency": currency,
                "change": f"{'+' if change and change > 0 else ''}{change}" if change else None,
                "changePercent": f"{'+' if change_percent and change_percent > 0 else ''}{change_percent}%" if change_percent else None,
                "previousClose": previous_close,
                "volume": info.get("volume") or info.get("regularMarketVolume"),
                "marketCap": info.get("marketCap"),
                "exchange": info.get("exchange"),
            }
            
        except ImportError:
            logger.warning("yfinance not installed, using mock data")
            return self._mock_stock_data(symbol)
        except Exception as e:
            logger.error(f"Stock lookup failed: {e}")
            raise ValueError(f"查詢股票失敗: {str(e)}")
    
    def _mock_stock_data(self, symbol: str) -> Dict[str, Any]:
        """Return mock data when yfinance is not available"""
        # Mock data for common stocks
        mock_data = {
            "2330.TW": {"name": "台積電", "price": 1050.00, "currency": "TWD"},
            "2317.TW": {"name": "鴻海", "price": 180.00, "currency": "TWD"},
            "AAPL": {"name": "Apple Inc.", "price": 185.00, "currency": "USD"},
            "GOOGL": {"name": "Alphabet Inc.", "price": 140.00, "currency": "USD"},
            "TSLA": {"name": "Tesla Inc.", "price": 250.00, "currency": "USD"},
            "0700.HK": {"name": "騰訊控股", "price": 380.00, "currency": "HKD"},
        }
        
        if symbol in mock_data:
            data = mock_data[symbol]
            return {
                "symbol": symbol,
                "name": data["name"],
                "price": data["price"],
                "currency": data["currency"],
                "change": "+5.00",
                "changePercent": "+0.48%",
                "note": "模擬資料"
            }
        
        return {
            "symbol": symbol,
            "name": symbol,
            "price": 100.00,
            "currency": "USD",
            "note": "模擬資料 - 未知股票代碼"
        }
