"""
Weather Tool
天氣查詢工具
"""
from typing import Any, Dict, List
import httpx
import logging

from tools.base import BaseTool

logger = logging.getLogger(__name__)


class WeatherTool(BaseTool):
    """
    Weather lookup tool using wttr.in (free, no API key)
    """
    
    @property
    def name(self) -> str:
        return "weather"
    
    @property
    def description(self) -> str:
        return "查詢指定城市的天氣資訊"
    
    @property
    def usage(self) -> str:
        return "weather[城市名稱]"
    
    @property
    def examples(self) -> List[str]:
        return [
            "weather[台北]",
            "weather[Tokyo]",
            "weather[New York]"
        ]
    
    # City name mappings (Chinese to English)
    CITY_MAPPING = {
        "台北": "Taipei",
        "高雄": "Kaohsiung",
        "台中": "Taichung",
        "台南": "Tainan",
        "新北": "New Taipei",
        "東京": "Tokyo",
        "大阪": "Osaka",
        "首爾": "Seoul",
        "北京": "Beijing",
        "上海": "Shanghai",
        "香港": "Hong Kong",
        "新加坡": "Singapore",
        "紐約": "New York",
        "洛杉磯": "Los Angeles",
        "倫敦": "London",
        "巴黎": "Paris",
    }
    
    def run(self, params: str) -> Dict[str, Any]:
        """
        Query weather for a city
        
        Args:
            params: City name
            
        Returns:
            Dict with weather information
        """
        city = params.strip()
        
        # Map Chinese city names
        city_en = self.CITY_MAPPING.get(city, city)
        
        try:
            # Use wttr.in API (free, no key required)
            url = f"https://wttr.in/{city_en}?format=j1"
            
            with httpx.Client(timeout=10) as client:
                response = client.get(url)
                response.raise_for_status()
                data = response.json()
            
            current = data.get("current_condition", [{}])[0]
            location = data.get("nearest_area", [{}])[0]
            
            # Get Chinese weather description if available
            weather_desc = current.get("lang_zh", [{}])
            if weather_desc and len(weather_desc) > 0:
                weather_text = weather_desc[0].get("value", current.get("weatherDesc", [{}])[0].get("value", ""))
            else:
                weather_text = current.get("weatherDesc", [{}])[0].get("value", "")
            
            return {
                "city": city,
                "city_en": city_en,
                "country": location.get("country", [{}])[0].get("value", ""),
                "temperature": {
                    "celsius": int(current.get("temp_C", 0)),
                    "fahrenheit": int(current.get("temp_F", 0)),
                },
                "feels_like": {
                    "celsius": int(current.get("FeelsLikeC", 0)),
                    "fahrenheit": int(current.get("FeelsLikeF", 0)),
                },
                "weather": weather_text,
                "humidity": f"{current.get('humidity', 'N/A')}%",
                "wind": {
                    "speed_kmph": current.get("windspeedKmph"),
                    "direction": current.get("winddir16Point"),
                },
                "visibility": f"{current.get('visibility', 'N/A')} km",
                "uv_index": current.get("uvIndex"),
                "formatted": f"{city}: {weather_text}, {current.get('temp_C')}°C, 濕度 {current.get('humidity')}%"
            }
            
        except Exception as e:
            logger.error(f"Weather lookup failed: {e}")
            return self._mock_weather(city)
    
    def _mock_weather(self, city: str) -> Dict[str, Any]:
        """Return mock weather data"""
        return {
            "city": city,
            "temperature": {"celsius": 25, "fahrenheit": 77},
            "weather": "多雲",
            "humidity": "65%",
            "formatted": f"{city}: 多雲, 25°C, 濕度 65%",
            "note": "模擬資料"
        }
