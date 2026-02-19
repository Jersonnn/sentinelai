"""
Example usage of SentinelAI API
"""

import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def analyze_company(company_name: str):
    """Analyze a company for due diligence"""
    
    payload = {
        "entity_name": company_name,
        "entity_type": "company",
        "deep_dive": False,
        "timeline_days": 90
    }
    
    print(f"Analyzing {company_name}...")
    
    response = requests.post(
        f"{BASE_URL}/analyze",
        json=payload,
        timeout=120
    )
    
    if response.status_code == 200:
        result = response.json()
        
        print("\n" + "=" * 60)
        print(f"DUE DILIGENCE REPORT: {result['company_name']}")
        print("=" * 60)
        
        print(f"\n📊 RISK ASSESSMENT")
        print(f"Risk Score: {result['risk_score']}/10")
        print(f"Risk Level: {result['risk_level']}")
        print(f"Confidence: {result['confidence_score'] * 100:.0f}%")
        
        print(f"\n📝 EXECUTIVE SUMMARY")
        print(result['summary'])
        
        print(f"\n⚠️ RISK BREAKDOWN")
        for category, risks in result['risk_breakdown'].items():
            if risks:
                print(f"\n{category.replace('_', ' ').title()}:")
                for risk in risks:
                    print(f"  • {risk['description']}")
                    print(f"    Severity: {risk['severity']}/10")
                    print(f"    Source: {risk['source']}")
        
        if result['positive_signals']:
            print(f"\n✅ POSITIVE SIGNALS")
            for signal in result['positive_signals']:
                print(f"  • {signal['description']}")
        
        if result['contradictions_detected']:
            print(f"\n⚠️ CONTRADICTIONS DETECTED")
            for contradiction in result['contradictions_detected']:
                print(f"  • {contradiction['explanation']}")
                print(f"    Source A: {contradiction['source_a']}")
                print(f"    Source B: {contradiction['source_b']}")
        
        print(f"\n💡 RECOMMENDATION")
        print(result['recommendation'])
        
        print(f"\n📚 SOURCES ({len(result['citations'])} citations)")
        for i, citation in enumerate(result['citations'][:5], 1):
            print(f"{i}. {citation['source_title']}")
            print(f"   {citation['source_url']}")
        
        if len(result['citations']) > 5:
            print(f"   ... and {len(result['citations']) - 5} more sources")
        
        print("\n" + "=" * 60)
        
        return result
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
        return None

def analyze_startup(startup_name: str):
    """Analyze a startup"""
    
    payload = {
        "entity_name": startup_name,
        "entity_type": "startup"
    }
    
    response = requests.post(f"{BASE_URL}/analyze", json=payload, timeout=120)
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n{startup_name} Risk Score: {result['risk_score']}/10")
        print(f"Recommendation: {result['recommendation']}")
        return result
    else:
        print(f"Error analyzing {startup_name}")
        return None

def analyze_crypto_project(project_name: str):
    """Analyze a crypto project"""
    
    payload = {
        "entity_name": project_name,
        "entity_type": "crypto_project"
    }
    
    response = requests.post(f"{BASE_URL}/analyze", json=payload, timeout=120)
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n{project_name} Risk Score: {result['risk_score']}/10")
        print(f"Risk Level: {result['risk_level']}")
        return result
    else:
        print(f"Error analyzing {project_name}")
        return None

def add_to_watchlist(entity_name: str, threshold: float = 7.0):
    """Add entity to monitoring watchlist"""
    
    payload = {
        "entity_name": entity_name,
        "entity_type": "company",
        "alert_threshold": threshold,
        "check_frequency_hours": 24
    }
    
    response = requests.post(f"{BASE_URL}/watchlist", json=payload)
    
    if response.status_code == 200:
        print(f"✓ {entity_name} added to watchlist")
        print(f"  Alert threshold: {threshold}/10")
        print(f"  Check frequency: 24 hours")
    else:
        print(f"Error adding to watchlist: {response.text}")

def get_risk_history(entity_name: str, days: int = 90):
    """Get risk evolution over time"""
    
    response = requests.get(f"{BASE_URL}/history/{entity_name}?days={days}")
    
    if response.status_code == 200:
        history = response.json()
        
        print(f"\n📈 RISK EVOLUTION: {entity_name}")
        print(f"Period: Last {days} days")
        print(f"Trend: {history['risk_trend']}")
        
        if history['spike_detected']:
            print(f"⚠️ {history['spike_details']}")
        
        print(f"\nTimeline ({len(history['timeline'])} data points):")
        for entry in history['timeline'][-5:]:  # Last 5 entries
            print(f"  {entry['date']}: {entry['risk_score']}/10 ({entry['risk_level']})")
        
        return history
    else:
        print(f"No history found for {entity_name}")
        return None

# Example usage
if __name__ == "__main__":
    # Analyze a company
    analyze_company("OpenAI")
    
    # Analyze a startup
    # analyze_startup("Anthropic")
    
    # Analyze a crypto project
    # analyze_crypto_project("Ethereum")
    
    # Add to watchlist
    # add_to_watchlist("OpenAI", threshold=7.0)
    
    # Get risk history
    # get_risk_history("OpenAI", days=90)
