from typing import Dict, Any, List
from app.agents.base_agent import BaseAgent
from app.models.schemas import EntityType

class QueryExpanderAgent(BaseAgent):
    """Generates multiple search queries for comprehensive due diligence"""
    
    def __init__(self):
        super().__init__("QueryExpander")
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        entity_name = context.get("entity_name")
        entity_type = context.get("entity_type", EntityType.COMPANY)
        
        self.log_execution(f"Expanding queries for {entity_name}")
        
        queries = self._generate_queries(entity_name, entity_type)
        
        return {
            "queries": queries,
            "entity_name": entity_name,
            "entity_type": entity_type
        }
    
    def _generate_queries(self, entity_name: str, entity_type: EntityType) -> List[str]:
        """Generate targeted search queries across risk categories"""
        
        base_queries = [
            # Legal Risk
            f'"{entity_name}" lawsuit OR litigation OR legal action',
            f'"{entity_name}" SEC filing OR regulatory action OR investigation',
            f'"{entity_name}" fraud OR scam OR complaint',
            
            # Financial Risk
            f'"{entity_name}" funding OR investment OR valuation',
            f'"{entity_name}" bankruptcy OR financial trouble OR debt',
            f'"{entity_name}" revenue OR financial performance',
            
            # Leadership/Governance
            f'"{entity_name}" CEO OR founder OR leadership background',
            f'"{entity_name}" executive OR management team',
            f'"{entity_name}" board of directors OR governance',
            
            # Reputation
            f'"{entity_name}" controversy OR scandal',
            f'"{entity_name}" reddit OR complaints OR reviews',
            f'"{entity_name}" trustpilot OR customer reviews',
            
            # Operational
            f'"{entity_name}" layoffs OR restructuring',
            f'"{entity_name}" data breach OR security incident',
            f'"{entity_name}" transparency OR disclosure',
        ]
        
        # Add entity-specific queries
        if entity_type == EntityType.CRYPTO_PROJECT:
            base_queries.extend([
                f'"{entity_name}" rug pull OR exit scam',
                f'"{entity_name}" tokenomics OR whitepaper',
                f'"{entity_name}" audit OR smart contract security',
            ])
        elif entity_type == EntityType.STARTUP:
            base_queries.extend([
                f'"{entity_name}" pivot OR business model change',
                f'"{entity_name}" burn rate OR runway',
                f'"{entity_name}" product market fit',
            ])
        elif entity_type == EntityType.AI_TOOL:
            base_queries.extend([
                f'"{entity_name}" data privacy OR GDPR',
                f'"{entity_name}" AI ethics OR bias',
                f'"{entity_name}" model accuracy OR performance',
            ])
        
        return base_queries
