#!/usr/bin/env python3
"""
Deployment validation script for Resume Analyzer
Tests the deployed application to ensure it's working correctly
"""

import requests
import time
import sys
import json

def test_health_endpoint():
    """Test the health check endpoint"""
    try:
        response = requests.get('http://localhost:8000/health', timeout=10)
        if response.status_code == 200:
            health_data = response.json()
            print("✅ Health check passed")
            print(f"   Status: {health_data.get('status')}")
            print(f"   Version: {health_data.get('version')}")
            return True
        else:
            print(f"❌ Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_main_page():
    """Test the main application page"""
    try:
        response = requests.get('http://localhost:8000/', timeout=10)
        if response.status_code == 200:
            print("✅ Main page accessible")
            return True
        else:
            print(f"❌ Main page failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Main page test failed: {e}")
        return False

def test_results_page():
    """Test the results page"""
    try:
        response = requests.get('http://localhost:8000/results', timeout=10)
        if response.status_code == 200:
            print("✅ Results page accessible")
            return True
        else:
            print(f"❌ Results page failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Results page test failed: {e}")
        return False

def main():
    """Run all validation tests"""
    print("🧪 Starting deployment validation tests...")
    print("=" * 50)
    
    # Wait a moment for the application to fully start
    print("⏳ Waiting for application to start...")
    time.sleep(5)
    
    tests = [
        ("Health Check", test_health_endpoint),
        ("Main Page", test_main_page),
        ("Results Page", test_results_page),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"   Test failed!")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Deployment is successful.")
        return 0
    else:
        print("❌ Some tests failed. Please check the deployment.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
