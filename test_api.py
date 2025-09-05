#!/usr/bin/env python3
"""
Test script for the Fuel Price Analysis API
Run this script to test all API endpoints
"""

import requests
import json
import time
from typing import Dict, Any

BASE_URL = "http://localhost:8000"

def test_endpoint(endpoint: str, method: str = "GET", params: Dict = None, expected_status: int = 200) -> Dict[str, Any]:
    """Test a single endpoint and return the result"""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, params=params)
        else:
            response = requests.post(url, json=params)
        
        result = {
            "endpoint": endpoint,
            "status_code": response.status_code,
            "success": response.status_code == expected_status,
            "response": response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
        }
        
        if response.status_code != expected_status:
            result["error"] = f"Expected status {expected_status}, got {response.status_code}"
        
        return result
        
    except Exception as e:
        return {
            "endpoint": endpoint,
            "status_code": 0,
            "success": False,
            "error": str(e)
        }

def run_tests():
    """Run all API tests"""
    print("🚀 Starting Fuel Price Analysis API Tests")
    print("=" * 50)
    
    # Wait for server to be ready
    print("⏳ Waiting for server to be ready...")
    time.sleep(2)
    
    tests = [
        # Basic endpoints
        ("/", "GET", None, 200),
        ("/health", "GET", None, 200),
        ("/data/info", "GET", None, 200),
        ("/cities", "GET", None, 200),
        ("/products", "GET", None, 200),
        
        # Analysis endpoints
        ("/analysis/average-prices", "GET", None, 200),
        ("/analysis/average-prices", "GET", {"city": "Delhi"}, 200),
        ("/analysis/average-prices", "GET", {"product": "Petrol"}, 200),
        ("/analysis/average-prices", "GET", {"city": "Mumbai", "product": "Diesel"}, 200),
        
        # Price trends
        ("/analysis/price-trends", "GET", {"city": "Delhi", "product": "Petrol"}, 200),
        ("/analysis/price-trends", "GET", {"city": "Mumbai", "product": "Diesel", "days": 7}, 200),
        
        # City comparison
        ("/analysis/city-comparison", "GET", {"product": "Petrol"}, 200),
        ("/analysis/city-comparison", "GET", {"product": "Diesel"}, 200),
        
        # Product comparison
        ("/analysis/product-comparison", "GET", {"city": "Delhi"}, 200),
        ("/analysis/product-comparison", "GET", {"city": "Mumbai"}, 200),
    ]
    
    results = []
    passed = 0
    failed = 0
    
    for endpoint, method, params, expected_status in tests:
        print(f"🧪 Testing {method} {endpoint}")
        if params:
            print(f"   Parameters: {params}")
        
        result = test_endpoint(endpoint, method, params, expected_status)
        results.append(result)
        
        if result["success"]:
            print(f"   ✅ PASSED")
            passed += 1
        else:
            print(f"   ❌ FAILED - {result.get('error', 'Unknown error')}")
            failed += 1
        
        print()
    
    # Summary
    print("=" * 50)
    print(f"📊 Test Summary:")
    print(f"   Total tests: {len(tests)}")
    print(f"   Passed: {passed}")
    print(f"   Failed: {failed}")
    print(f"   Success rate: {(passed/len(tests)*100):.1f}%")
    
    if failed > 0:
        print("\n❌ Failed tests:")
        for result in results:
            if not result["success"]:
                print(f"   - {result['endpoint']}: {result.get('error', 'Unknown error')}")
    
    print("\n🎉 Testing completed!")
    
    # Show some sample data
    print("\n📋 Sample API Responses:")
    print("-" * 30)
    
    # Get basic info
    info_result = test_endpoint("/data/info")
    if info_result["success"]:
        print("Dataset Info:")
        print(f"  Total records: {info_result['response']['total_records']}")
        print(f"  Cities: {', '.join(info_result['response']['cities'])}")
        print(f"  Products: {', '.join(info_result['response']['products'])}")
    
    # Get average prices for Delhi
    avg_result = test_endpoint("/analysis/average-prices", params={"city": "Delhi"})
    if avg_result["success"]:
        print("\nAverage Prices in Delhi:")
        for city, products in avg_result['response']['average_prices'].items():
            for product, stats in products.items():
                print(f"  {product}: ₹{stats['average']:.2f} (min: ₹{stats['minimum']:.2f}, max: ₹{stats['maximum']:.2f})")

if __name__ == "__main__":
    run_tests()
