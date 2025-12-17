"""
Forex Tool
匯率查詢工具
"""
from typing import Any, Dict, List
import httpx
import logging

from tools.base import BaseTool
from config import settings

logger = logging.getLogger(__name__)


class ForexTool(BaseTool):
    """
    Foreign exchange rate lookup tool
    
    Uses free exchange rate APIs to get current rates
    """
    
    @property
    def name(self) -> str:
        return "forex"
    
    @property
    def description(self) -> str:
        return "查詢兩種貨幣之間的即時匯率"
    
    @property
    def usage(self) -> str:
        return "forex[來源貨幣,目標貨幣]"
    
    @property
    def examples(self) -> List[str]:
        return [
            "forex[TWD,JPY]",
            "forex[USD,TWD]",
            "forex[EUR,USD]"
        ]
    
    # Common currency names mapping
    CURRENCY_ALIASES = {
        "台幣": "TWD",
        "美金": "USD",
        "美元": "USD",
        "日圓": "JPY",
        "日幣": "JPY",
        "歐元": "EUR",
        "英鎊": "GBP",
        "人民幣": "CNY",
        "港幣": "HKD",
        "韓元": "KRW",
    }
    
    def run(self, params: str) -> Dict[str, Any]:
        """
        Query exchange rate
        
        Args:
            params: "FROM,TO" currency pair
            
        Returns:
            Dict with exchange rate information
        """
        # Parse parameters
        parts = [p.strip() for p in params.split(",")]
        if len(parts) != 2:
            raise ValueError("格式錯誤，請使用: forex[來源貨幣,目標貨幣]")
        
        from_currency = self._normalize_currency(parts[0])
        to_currency = self._normalize_currency(parts[1])
        
        try:
            # Try free API first
            rate = self._fetch_rate(from_currency, to_currency)
            
            return {
                "from": from_currency,
                "to": to_currency,
                "rate": rate,
                "formatted": f"1 {from_currency} = {rate} {to_currency}",
                "inverse_rate": round(1 / rate, 6) if rate else None,
                "inverse_formatted": f"1 {to_currency} = {round(1/rate, 6)} {from_currency}" if rate else None
            }
            
        except Exception as e:
            logger.error(f"Forex lookup failed: {e}")
            # Fallback to mock data
            return self._mock_rate(from_currency, to_currency)
    
    def _normalize_currency(self, currency: str) -> str:
        """Normalize currency code"""
        currency = currency.strip().upper()
        return self.CURRENCY_ALIASES.get(currency.lower(), currency)
    
    def _fetch_rate(self, from_curr: str, to_curr: str) -> float:
        """Fetch rate from free API"""
        # Using exchangerate.host (free, no API key needed)
        url = f"https://api.exchangerate.host/latest?base={from_curr}&symbols={to_curr}"
        
        try:
            with httpx.Client(timeout=10) as client:
                response = client.get(url)
                response.raise_for_status()
                data = response.json()
                
                if data.get("success") and to_curr in data.get("rates", {}):
                    return round(data["rates"][to_curr], 6)
        except Exception as e:
            logger.warning(f"exchangerate.host failed: {e}")
        
        # Try alternative API (frankfurter.app)
        try:
            url = f"https://api.frankfurter.app/latest?from={from_curr}&to={to_curr}"
            with httpx.Client(timeout=10) as client:
                response = client.get(url)
                response.raise_for_status()
                data = response.json()
                
                if to_curr in data.get("rates", {}):
                    return round(data["rates"][to_curr], 6)
        except Exception as e:
            logger.warning(f"frankfurter.app failed: {e}")
        
        raise ValueError(f"無法取得匯率: {from_curr}/{to_curr}")
    
    def _mock_rate(self, from_curr: str, to_curr: str) -> Dict[str, Any]:
        """Return mock exchange rates"""
        # Approximate rates relative to USD
        usd_rates = {
            "USD": 1.0,
            "TWD": 31.5,
            "JPY": 150.0,
            "EUR": 0.92,
            "GBP": 0.79,
            "CNY": 7.25,
            "HKD": 7.82,
            "KRW": 1330.0,
        }
        
        from_rate = usd_rates.get(from_curr, 1.0)
        to_rate = usd_rates.get(to_curr, 1.0)
        
        rate = round(to_rate / from_rate, 6)
        
        return {
            "from": from_curr,
            "to": to_curr,
            "rate": rate,
            "formatted": f"1 {from_curr} = {rate} {to_curr}",
            "inverse_rate": round(1 / rate, 6),
            "note": "模擬資料"
        }
