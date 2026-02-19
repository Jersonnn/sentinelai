from typing import Dict, Any, List
from app.agents.base_agent import BaseAgent
from app.core.config import settings
import json
import re

class EvidenceExtractorAgent(BaseAgent):
    """Extracts structured evidence from search results using search snippets"""
    
    def __init__(self):
        super().__init__("EvidenceExtractor")
        self.api_key = settings.YOU_API_KEY
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        search_results = context.get("search_results", [])
        entity_name = context.get("entity_name")
        
        self.log_execution(f"Extracting evidence for {entity_name}")
        
        evidence = await self._extract_evidence(search_results, entity_name)
        
        return {
            **context,
            "evidence": evidence
        }
    
    async def _extract_evidence(self, search_results: List[Dict], entity_name: str) -> List[Dict[str, Any]]:
        """Extract structured evidence from search results"""
        
        evidence_list = []
        
        for search_result in search_results:
            query = search_result.get("query", "")
            results = search_result.get("results", [])
            
            if not results:
                continue
            
            # Prepare context for LLM
            context_text = self._prepare_context(results)
            
            # Extract evidence using LLM
            extracted = await self._llm_extract(entity_name, query, context_text, results)
            evidence_list.extend(extracted)
        
        return evidence_list
    
    def _prepare_context(self, results: List[Dict]) -> str:
        """Prepare search results as context for LLM"""
        context_parts = []
        
        for i, result in enumerate(results[:5], 1):  # Limit to top 5 per query
            context_parts.append(
                f"Source {i}:\n"
                f"Title: {result.get('title', 'N/A')}\n"
                f"URL: {result.get('url', 'N/A')}\n"
                f"Date: {result.get('published_date', 'N/A')}\n"
                f"Content: {result.get('snippet', '')} {result.get('description', '')}\n"
            )
        
        return "\n\n".join(context_parts)
    
    async def _llm_extract(self, entity_name: str, query: str, context: str, sources: List[Dict]) -> List[Dict]:
        """Extract structured evidence from search results using simple parsing"""
        
        # Since RAG endpoint isn't available, use fallback extraction directly
        # This analyzes the search snippets and extracts risk signals
        return self._fallback_extract(sources, query)
    
    def _parse_rag_response(self, answer: str, sources: List[Dict]) -> List[Dict]:
        """Parse You.com RAG response into structured evidence"""
        try:
            # Try to find JSON in the response
            json_match = re.search(r'\[.*\]', answer, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            
            # Fallback: create basic evidence from answer
            return self._fallback_extract(sources, answer)
        except:
            return self._fallback_extract(sources, answer)
    
    def _fallback_extract(self, sources: List[Dict], query: str) -> List[Dict]:
        """Fallback: extract basic evidence from sources"""
        evidence = []
        
        for i, source in enumerate(sources[:5], 1):  # Increased from 3 to 5
            snippet = source.get("snippet", "") + " " + source.get("description", "")
            if not snippet.strip():
                continue
            
            # Determine risk type from query
            risk_type = "operational"
            if any(word in query.lower() for word in ["lawsuit", "legal", "litigation", "sec", "regulatory"]):
                risk_type = "legal"
            elif any(word in query.lower() for word in ["funding", "financial", "revenue", "bankruptcy", "debt"]):
                risk_type = "financial"
            elif any(word in query.lower() for word in ["ceo", "founder", "leadership", "board", "governance"]):
                risk_type = "governance"
            elif any(word in query.lower() for word in ["controversy", "scandal", "complaint", "fraud", "scam"]):
                risk_type = "reputation"
            
            # Determine severity based on negative keywords
            severity = 5.0
            negative_words = ["lawsuit", "fraud", "scam", "bankruptcy", "investigation", "scandal", "breach", "complaint", "violation"]
            negative_count = sum(1 for word in negative_words if word in snippet.lower())
            
            if negative_count >= 2:
                severity = 8.0
            elif negative_count >= 1:
                severity = 7.0
            
            positive_words = ["funding", "investment", "growth", "success", "award", "partnership", "expansion"]
            positive_count = sum(1 for word in positive_words if word in snippet.lower())
            
            # Determine signal type - be more conservative
            if positive_count > negative_count and positive_count >= 2:
                signal_type = "positive"
                severity = 0.0
            else:
                signal_type = "negative"
            
            evidence.append({
                "description": snippet[:200],
                "risk_type": risk_type,
                "severity": severity,
                "signal_type": signal_type,
                "date": source.get("published_date"),
                "source_index": i,
                "confidence": 0.6,
                "source_url": source.get("url", ""),
                "source_title": source.get("title", ""),
                "source_domain": source.get("domain", "")
            })
        
        return evidence
