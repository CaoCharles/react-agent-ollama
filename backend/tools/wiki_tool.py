"""
Wikipedia Tool
維基百科查詢工具
"""
from typing import Any, Dict, List
import httpx
import logging

from tools.base import BaseTool

logger = logging.getLogger(__name__)


class WikiTool(BaseTool):
    """
    Wikipedia lookup tool
    """
    
    @property
    def name(self) -> str:
        return "wiki"
    
    @property
    def description(self) -> str:
        return "查詢維基百科上的資訊"
    
    @property
    def usage(self) -> str:
        return "wiki[主題]"
    
    @property
    def examples(self) -> List[str]:
        return [
            "wiki[台積電]",
            "wiki[Python]",
            "wiki[人工智慧]"
        ]
    
    def run(self, params: str) -> Dict[str, Any]:
        """
        Query Wikipedia
        
        Args:
            params: Topic to search
            
        Returns:
            Dict with Wikipedia information
        """
        topic = params.strip()
        
        if not topic:
            raise ValueError("查詢主題不能為空")
        
        # Try Chinese Wikipedia first, then English
        result = self._search_wiki(topic, "zh")
        if not result.get("found"):
            result = self._search_wiki(topic, "en")
        
        return result
    
    def _search_wiki(self, topic: str, lang: str = "zh") -> Dict[str, Any]:
        """Search Wikipedia in specified language"""
        base_url = f"https://{lang}.wikipedia.org/api/rest_v1"
        
        try:
            with httpx.Client(timeout=10) as client:
                # Get page summary
                response = client.get(
                    f"{base_url}/page/summary/{topic}",
                    follow_redirects=True
                )
                
                if response.status_code == 404:
                    # Try search
                    search_url = f"https://{lang}.wikipedia.org/w/api.php"
                    search_params = {
                        "action": "query",
                        "list": "search",
                        "srsearch": topic,
                        "format": "json",
                        "srlimit": 1
                    }
                    search_response = client.get(search_url, params=search_params)
                    search_data = search_response.json()
                    
                    results = search_data.get("query", {}).get("search", [])
                    if results:
                        # Get the first result
                        first_title = results[0].get("title")
                        response = client.get(
                            f"{base_url}/page/summary/{first_title}",
                            follow_redirects=True
                        )
                    else:
                        return {
                            "topic": topic,
                            "found": False,
                            "message": f"在 {lang} 維基百科找不到相關條目"
                        }
                
                response.raise_for_status()
                data = response.json()
                
                return {
                    "topic": topic,
                    "found": True,
                    "title": data.get("title"),
                    "extract": data.get("extract"),
                    "description": data.get("description"),
                    "url": data.get("content_urls", {}).get("desktop", {}).get("page"),
                    "language": lang,
                    "type": data.get("type")
                }
                
        except Exception as e:
            logger.error(f"Wikipedia lookup failed: {e}")
            return {
                "topic": topic,
                "found": False,
                "error": str(e)
            }
