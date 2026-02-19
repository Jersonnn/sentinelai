from typing import Dict, Any, List
from app.agents.base_agent import BaseAgent
import random

class MockSearchAgent(BaseAgent):
    """Mock search agent for testing without API key"""
    
    def __init__(self):
        super().__init__("MockSearchAgent")
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        queries = context.get("queries", [])
        entity_name = context.get("entity_name", "Unknown")
        
        self.log_execution(f"[DEMO MODE] Generating mock results for {entity_name}")
        
        search_results = self._generate_mock_results(queries, entity_name)
        
        return {
            **context,
            "search_results": search_results,
            "total_sources": sum(len(r.get("results", [])) for r in search_results)
        }
    
    def _generate_mock_results(self, queries: List[str], entity_name: str) -> List[Dict[str, Any]]:
        """Generate realistic mock search results"""
        
        mock_results = []
        
        for query in queries[:5]:  # Limit to 5 queries for demo
            results = []
            
            # Generate 3-5 mock results per query
            num_results = random.randint(3, 5)
            
            for i in range(num_results):
                result = self._create_mock_result(entity_name, query, i)
                results.append(result)
            
            mock_results.append({
                "query": query,
                "results": results,
                "timestamp": "demo-mode"
            })
        
        return mock_results
    
    def _create_mock_result(self, entity_name: str, query: str, index: int) -> Dict[str, Any]:
        """Create a single mock result"""
        
        # Determine result type based on query keywords
        if "lawsuit" in query.lower() or "legal" in query.lower():
            return {
                "title": f"{entity_name} Faces Legal Challenge Over Data Privacy",
                "url": f"https://example.com/legal-news-{index}",
                "snippet": f"{entity_name} is currently involved in a legal dispute regarding data handling practices. The case is ongoing.",
                "description": f"Legal proceedings involving {entity_name}",
                "published_date": "2024-01-15",
                "domain": "reuters.com"
            }
        
        elif "funding" in query.lower() or "investment" in query.lower():
            return {
                "title": f"{entity_name} Raises $50M in Series B Funding",
                "url": f"https://example.com/funding-{index}",
                "snippet": f"{entity_name} announced a successful Series B funding round led by major venture capital firms.",
                "description": f"Investment news for {entity_name}",
                "published_date": "2024-02-01",
                "domain": "techcrunch.com"
            }
        
        elif "controversy" in query.lower() or "scandal" in query.lower():
            return {
                "title": f"Questions Raised About {entity_name}'s Business Practices",
                "url": f"https://example.com/controversy-{index}",
                "snippet": f"Industry experts are questioning some of {entity_name}'s recent decisions and their impact on stakeholders.",
                "description": f"Controversy surrounding {entity_name}",
                "published_date": "2024-01-20",
                "domain": "bloomberg.com"
            }
        
        elif "ceo" in query.lower() or "founder" in query.lower():
            return {
                "title": f"Meet the Leadership Team Behind {entity_name}",
                "url": f"https://example.com/leadership-{index}",
                "snippet": f"The founding team of {entity_name} brings decades of experience from leading tech companies.",
                "description": f"Leadership profile of {entity_name}",
                "published_date": "2023-12-10",
                "domain": "linkedin.com"
            }
        
        else:
            return {
                "title": f"{entity_name} Continues Growth in Competitive Market",
                "url": f"https://example.com/news-{index}",
                "snippet": f"{entity_name} has shown steady growth and continues to expand its market presence.",
                "description": f"General news about {entity_name}",
                "published_date": "2024-01-25",
                "domain": "wsj.com"
            }
