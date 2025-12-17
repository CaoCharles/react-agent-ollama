"""
Search Tool
網路搜尋工具
"""
from typing import Any, Dict, List
import logging

from tools.base import BaseTool

logger = logging.getLogger(__name__)


class SearchTool(BaseTool):
    """
    Web search tool using DuckDuckGo
    """
    
    @property
    def name(self) -> str:
        return "search"
    
    @property
    def description(self) -> str:
        return "搜尋網路資訊，回傳相關結果摘要"
    
    @property
    def usage(self) -> str:
        return "search[搜尋關鍵字]"
    
    @property
    def examples(self) -> List[str]:
        return [
            "search[台積電 2024 營收]",
            "search[Python FastAPI tutorial]",
            "search[今日新聞]"
        ]
    
    def run(self, params: str) -> Dict[str, Any]:
        """
        Search the web
        
        Args:
            params: Search query
            
        Returns:
            Dict with search results
        """
        query = params.strip()
        
        if not query:
            raise ValueError("搜尋關鍵字不能為空")
        
        try:
            from duckduckgo_search import DDGS
            
            results = []
            with DDGS() as ddgs:
                for r in ddgs.text(query, max_results=5):
                    results.append({
                        "title": r.get("title"),
                        "snippet": r.get("body"),
                        "url": r.get("href")
                    })
            
            if not results:
                return {
                    "query": query,
                    "results": [],
                    "message": "沒有找到相關結果"
                }
            
            return {
                "query": query,
                "results": results,
                "total": len(results)
            }
            
        except ImportError:
            logger.warning("duckduckgo-search not installed, using mock data")
            return self._mock_search(query)
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return self._mock_search(query)
    
    def _mock_search(self, query: str) -> Dict[str, Any]:
        """Return mock search results"""
        return {
            "query": query,
            "results": [
                {
                    "title": f"關於 {query} 的搜尋結果",
                    "snippet": f"這是關於「{query}」的模擬搜尋結果。實際使用時會連接 DuckDuckGo 搜尋引擎。",
                    "url": f"https://example.com/search?q={query}"
                }
            ],
            "note": "模擬資料"
        }
