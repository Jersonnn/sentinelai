"""
Test script for SentinelAI API
Run: python test_api.py
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("\n=== Testing Health Endpoint ===")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 200

def test_analyze_company():
    """Test company analysis"""
    print("\n=== Testing Company Analysis ===")
    
    payload = {
        "entity_name": "OpenAI",
        "entity_type": "company",
        "deep_dive": False,
        "timeline_days": 90
    }
    
    print(f"Request: {json.dumps(payload, indent=2)}")
    
    response = requests.post(
        f"{BASE_URL}/api/v1/analyze",
        json=payload,
        timeout=120
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\nCompany: {result['company_name']}")
        print(f"Risk Score: {result['risk_score']}/10")
        print(f"Risk Level: {result['risk_level']}")
        print(f"Confidence: {result['confidence_score']}")
        print(f"\nSummary: {result['summary']}")
        print(f"\nRecommendation: {result['recommendation']}")
        print(f"\nCitations: {len(result['citations'])} sources")
        
        # Show risk breakdown
        print("\n--- Risk Breakdown ---")
        for category, risks in result['risk_breakdown'].items():
            if risks:
                print(f"{category}: {len(risks)} issues")
                for risk in risks[:2]:  # Show first 2
                    print(f"  - {risk['description'][:80]}...")
        
        # Show contradictions
        if result['contradictions_detected']:
            print(f"\n⚠️ Contradictions: {len(result['contradictions_detected'])}")
            for c in result['contradictions_detected']:
                print(f"  - {c['explanation']}")
        
        return result
    else:
        print(f"Error: {response.text}")
        return None

def test_analyze_startup():
    """Test startup analysis"""
    print("\n=== Testing Startup Analysis ===")
    
    payload = {
        "entity_name": "Anthropic",
        "entity_type": "startup",
        "deep_dive": False
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/analyze",
        json=payload,
        timeout=120
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Risk Score: {result['risk_score']}/10 ({result['risk_level']})")
        print(f"Recommendation: {result['recommendation']}")

def test_analyze_crypto():
    """Test crypto project analysis"""
    print("\n=== Testing Crypto Project Analysis ===")
    
    payload = {
        "entity_name": "Ethereum",
        "entity_type": "crypto_project"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/analyze",
        json=payload,
        timeout=120
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Risk Score: {result['risk_score']}/10 ({result['risk_level']})")

def test_watchlist():
    """Test watchlist functionality"""
    print("\n=== Testing Watchlist ===")
    
    # Add to watchlist
    payload = {
        "entity_name": "OpenAI",
        "entity_type": "company",
        "alert_threshold": 7.0,
        "check_frequency_hours": 24
    }
    
    response = requests.post(f"{BASE_URL}/api/v1/watchlist", json=payload)
    print(f"Add to watchlist: {response.status_code}")
    
    # Get watchlist
    response = requests.get(f"{BASE_URL}/api/v1/watchlist")
    print(f"Get watchlist: {response.status_code}")
    if response.status_code == 200:
        watchlist = response.json()
        print(f"Watchlist items: {len(watchlist)}")
        for item in watchlist:
            print(f"  - {item['entity_name']} (threshold: {item['alert_threshold']})")

def test_history():
    """Test risk history"""
    print("\n=== Testing Risk History ===")
    
    # First, ensure we have some history
    test_analyze_company()
    time.sleep(1)
    
    # Get history
    response = requests.get(f"{BASE_URL}/api/v1/history/OpenAI?days=90")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        history = response.json()
        print(f"Timeline entries: {len(history['timeline'])}")
        print(f"Risk trend: {history['risk_trend']}")
        print(f"Spike detected: {history['spike_detected']}")
        if history['spike_details']:
            print(f"Spike details: {history['spike_details']}")

def test_cache():
    """Test caching behavior"""
    print("\n=== Testing Cache ===")
    
    payload = {
        "entity_name": "TestCompany",
        "entity_type": "company"
    }
    
    # First request (cache miss)
    start = time.time()
    response1 = requests.post(f"{BASE_URL}/api/v1/analyze", json=payload, timeout=120)
    time1 = time.time() - start
    print(f"First request: {time1:.2f}s")
    
    # Second request (cache hit)
    start = time.time()
    response2 = requests.post(f"{BASE_URL}/api/v1/analyze", json=payload, timeout=120)
    time2 = time.time() - start
    print(f"Second request: {time2:.2f}s")
    
    if time2 < time1 * 0.5:
        print("✓ Cache working (second request much faster)")
    else:
        print("⚠️ Cache may not be working")

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("SentinelAI API Test Suite")
    print("=" * 60)
    
    try:
        test_health()
        test_analyze_company()
        test_analyze_startup()
        test_analyze_crypto()
        test_watchlist()
        test_history()
        test_cache()
        
        print("\n" + "=" * 60)
        print("✓ All tests completed")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Cannot connect to API")
        print("Make sure the server is running: uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")

if __name__ == "__main__":
    run_all_tests()
