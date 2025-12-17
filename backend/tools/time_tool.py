"""
Time Tool
時間查詢工具
"""
from datetime import datetime
from typing import Any, Dict, List
import pytz

from tools.base import BaseTool


class TimeTool(BaseTool):
    """
    Time tool for querying current time in different timezones
    """
    
    @property
    def name(self) -> str:
        return "time"
    
    @property
    def description(self) -> str:
        return "查詢指定時區的當前時間"
    
    @property
    def usage(self) -> str:
        return "time[時區] 或 time[城市]"
    
    @property
    def examples(self) -> List[str]:
        return [
            "time[Asia/Taipei]",
            "time[UTC]",
            "time[America/New_York]",
            "time[Tokyo]"
        ]
    
    # Common city to timezone mapping
    CITY_MAPPING = {
        "taipei": "Asia/Taipei",
        "台北": "Asia/Taipei",
        "tokyo": "Asia/Tokyo",
        "東京": "Asia/Tokyo",
        "london": "Europe/London",
        "倫敦": "Europe/London",
        "new york": "America/New_York",
        "紐約": "America/New_York",
        "los angeles": "America/Los_Angeles",
        "洛杉磯": "America/Los_Angeles",
        "paris": "Europe/Paris",
        "巴黎": "Europe/Paris",
        "beijing": "Asia/Shanghai",
        "北京": "Asia/Shanghai",
        "shanghai": "Asia/Shanghai",
        "上海": "Asia/Shanghai",
        "hong kong": "Asia/Hong_Kong",
        "香港": "Asia/Hong_Kong",
        "singapore": "Asia/Singapore",
        "新加坡": "Asia/Singapore",
        "seoul": "Asia/Seoul",
        "首爾": "Asia/Seoul",
        "sydney": "Australia/Sydney",
        "雪梨": "Australia/Sydney",
    }
    
    def run(self, params: str) -> Dict[str, Any]:
        """
        Get current time in specified timezone
        
        Args:
            params: Timezone name or city name
            
        Returns:
            Dict with time information
        """
        tz_input = params.strip().lower()
        
        # Try city mapping first
        if tz_input in self.CITY_MAPPING:
            tz_name = self.CITY_MAPPING[tz_input]
        else:
            # Try as direct timezone name
            tz_name = params.strip()
        
        try:
            # Get timezone
            if tz_name.upper() == "UTC":
                tz = pytz.UTC
            else:
                tz = pytz.timezone(tz_name)
            
            # Get current time
            now = datetime.now(tz)
            
            return {
                "timezone": str(tz),
                "datetime": now.isoformat(),
                "date": now.strftime("%Y-%m-%d"),
                "time": now.strftime("%H:%M:%S"),
                "formatted": now.strftime("%Y年%m月%d日 %H:%M:%S"),
                "weekday": now.strftime("%A"),
                "utc_offset": now.strftime("%z")
            }
            
        except pytz.exceptions.UnknownTimeZoneError:
            raise ValueError(f"未知的時區: {params}")
