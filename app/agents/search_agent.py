from typing import Dict, Any, List
import httpx
import asyncio
from app.agents.base_agent import BaseAgent
from app.core.config import settings

class SearchAgent(BaseAgent):
    """Performs live web searches using You.com API"""
    
    def __init__(self):
        super().__init__("SearchAgent")
        self.api_key = settings.YOU_API_KEY
        self.base_url = "https://ydc-index.io/v1/search"  # Correct endpoint
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        queries = context.get("queries", [])
        
        self.log_execution(f"Executing {len(queries)} search queries")
        
        # Execute searches concurrently with rate limiting
        search_results = await self._execute_searches(queries)
        
        return {
            **context,
            "search_results": search_results,
            "total_sources": sum(len(r.get("results", [])) for r in search_results)
        }
    
    async def _execute_searches(self, queries: List[str]) -> List[Dict[str, Any]]:
        """Execute multiple searches with rate limiting"""
        results = []
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            tasks = []
            for query in queries:
                task = self._search_single(client, query)
                tasks.append(task)
                # Rate limiting: small delay between requests
                await asyncio.sleep(0.3)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out errors
        valid_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                self.log_error(f"Search failed for query {i}: {str(result)}")
            else:
                valid_results.append(result)
        
        return valid_results
    
    async def _search_single(self, client: httpx.AsyncClient, query: str) -> Dict[str, Any]:
        """Execute a single search query using You.com unified search"""
        try:
            headers = {
                "X-API-KEY": self.api_key,  # Note: X-API-KEY (uppercase)
                "Accept": "application/json"
            }
            
            params = {
                "query": query,
                "count": 10,
                "language": "EN"
            }
            
            response = await client.get(
                self.base_url,
                headers=headers,
                params=params
            )
            
            # If 403, log helpful message
            if response.status_code == 403:
                self.log_error(f"API Key rejected (403). Please verify your You.com API key at https://you.com/platform")
                return {"query": query, "results": [], "error": "API key invalid or lacks permissions"}
            
            response.raise_for_status()
            
            data = response.json()
            
            return {
                "query": query,
                "results": self._parse_results(data),
                "timestamp": data.get("metadata", {}).get("search_uuid")
            }
            
        except httpx.HTTPStatusError as e:
            self.log_error(f"HTTP {e.response.status_code} for '{query}': {str(e)}")
            return {"query": query, "results": [], "error": f"HTTP {e.response.status_code}"}
        except Exception as e:
            self.log_error(f"Search error for '{query}': {str(e)}")
            return {"query": query, "results": [], "error": str(e)}
    
    def _parse_results(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Parse You.com unified search API response"""
        parsed = []
        
        # Get web results
        web_results = data.get("results", {}).get("web", [])
        for result in web_results:
            # Get first snippet if available
            snippet = ""
            if result.get("snippets") and len(result["snippets"]) > 0:
                snippet = result["snippets"][0]
            
            parsed.append({
                "title": result.get("title", ""),
                "url": result.get("url", ""),
                "snippet": snippet,
                "description": result.get("description", ""),
                "published_date": result.get("page_age"),
                "domain": self._extract_domain(result.get("url", "")),
            })
        
        # Get news results if available
        news_results = data.get("results", {}).get("news", [])
        for result in news_results:
            parsed.append({
                "title": result.get("title", ""),
                "url": result.get("url", ""),
                "snippet": result.get("description", ""),
                "description": result.get("description", ""),
                "published_date": result.get("page_age"),
                "domain": self._extract_domain(result.get("url", "")),
            })
        
        return parsed
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        try:
            from urllib.parse import urlparse
            return urlparse(url).netloc
        except:
            return ""
