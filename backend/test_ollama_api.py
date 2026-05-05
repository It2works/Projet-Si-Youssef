#!/usr/bin/env python3
"""
Test script for Industrial Alarm Analysis API (Ollama Edition)
Tests basic functionality with Ollama integration
"""

import requests
import json
import time
from datetime import datetime

# API configuration
API_BASE_URL = "http://localhost:8000"
API_PREFIX = "/api/v1"

def print_section(title):
    """Print a section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def test_ollama_connection():
    """Test Ollama connection"""
    print_section("Testing Ollama Connection")

    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            print("✅ Ollama is running!")
            print(f"Available models: {[m.get('name', '') for m in models]}")

            # Check for Qwen model
            qwen_found = any("qwen2.5:7b" in m.get("name", "") for m in models)
            if qwen_found:
                print("✅ Qwen 2.5 7B model is available")
                return True
            else:
                print("❌ Qwen 2.5 7B model not found")
                print("Pull it with: ollama pull qwen2.5:7b")
                return False
        else:
            print(f"❌ Ollama returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to Ollama: {e}")
        print("Start Ollama with: ollama serve")
        return False

def test_api_health():
    """Test the API health endpoint"""
    print_section("Testing API Health Check")

    try:
        response = requests.get(f"{API_BASE_URL}{API_PREFIX}/health")
        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print("✅ API is healthy!")
            print(f"Model Loaded: {data.get('model_loaded')}")
            print(f"Knowledge Base: {data.get('knowledge_base_loaded')}")
            print(f"Total Alarms: {data.get('total_alarms_known')}")
            print(f"Uptime: {data.get('uptime_seconds', 0):.1f} seconds")
            return True
        else:
            print(f"❌ Health check failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error connecting to API: {e}")
        print("Start the API with: ./start_ollama_api.sh")
        return False

def test_single_alarm_analysis():
    """Test single alarm analysis with Ollama"""
    print_section("Testing Single Alarm Analysis (Ollama)")

    alarm_data = {
        "variable_name": "FP_ALM_TRF_DB222_DD8",
        "bit_number": 24,
        "timestamp": datetime.now().isoformat(),
        "additional_context": "Emergency stop in transformer cabin during routine operation",
        "operator_notes": "No visible smoke or damage, but system won't reset"
    }

    try:
        print(f"Analyzing alarm: {alarm_data['variable_name']} bit {alarm_data['bit_number']}")
        print("⏳ Using Ollama Qwen 2.5 7B for analysis...")
        start_time = time.time()

        response = requests.post(
            f"{API_BASE_URL}{API_PREFIX}/analyze",
            json=alarm_data,
            headers={"Content-Type": "application/json"},
            timeout=300  # 5 minutes for Ollama processing
        )

        processing_time = time.time() - start_time

        if response.status_code == 200:
            data = response.json()
            print(f"✅ Analysis completed in {processing_time:.2f}s")
            print(f"Alarm ID: {data.get('alarm_id')}")
            print(f"Severity: {data.get('severity')}")
            print(f"System: {data.get('system')}")
            print(f"Description: {data.get('description')}")
            print(f"\nRecommendations ({len(data.get('recommendations', []))}):")
            for i, rec in enumerate(data.get('recommendations', [])[:3], 1):
                print(f"  {i}. [{rec.get('priority')}] {rec.get('title')}")

            print(f"\nSafety Procedures ({len(data.get('safety_procedures', []))}):")
            for i, proc in enumerate(data.get('safety_procedures', [])[:2], 1):
                print(f"  {i}. {proc.get('description')}")

            print(f"\nProcessing Time: {data.get('processing_time_ms')}ms")
            return True
        else:
            print(f"❌ Analysis failed: {response.text}")
            return False
    except requests.exceptions.Timeout:
        print("❌ Request timed out - Ollama may be processing slowly")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_batch_analysis():
    """Test batch alarm analysis"""
    print_section("Testing Batch Analysis")

    batch_data = {
        "alarms": [
            {
                "variable_name": "FP_ALM_GEN_DB222_DD0",
                "bit_number": 24,
                "timestamp": datetime.now().isoformat()
            },
            {
                "variable_name": "FP_ALM_SID_DB222_DD16",
                "bit_number": 24,
                "timestamp": datetime.now().isoformat()
            }
        ],
        "analysis_mode": "correlated"
    }

    try:
        print(f"Analyzing batch of {len(batch_data['alarms'])} alarms")
        print("⏳ Using Ollama for batch processing...")
        start_time = time.time()

        response = requests.post(
            f"{API_BASE_URL}{API_PREFIX}/analyze/batch",
            json=batch_data,
            headers={"Content-Type": "application/json"},
            timeout=600  # 10 minutes for batch
        )

        processing_time = time.time() - start_time

        if response.status_code == 200:
            data = response.json()
            print(f"✅ Batch analysis completed in {processing_time:.2f}s")
            print(f"Total Alarms: {data.get('total_alarms')}")
            print(f"System Status: {data.get('system_status')}")
            print(f"Overall Severity: {data.get('overall_severity')}")
            return True
        else:
            print(f"❌ Batch analysis failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_alarm_lookup():
    """Test alarm information lookup"""
    print_section("Testing Alarm Lookup")

    try:
        response = requests.get(
            f"{API_BASE_URL}{API_PREFIX}/alarms/FP_ALM_TRF_DB222_DD8/24"
        )

        if response.status_code == 200:
            data = response.json()
            print("✅ Alarm lookup successful!")
            alarm_info = data.get('alarm_info', {})
            print(f"Variable: {alarm_info.get('variable_name')}")
            print(f"Bit: {alarm_info.get('bit_number')}")
            print(f"Location: {alarm_info.get('location_code')}")
            print(f"Description: {alarm_info.get('description_en')}")
            return True
        else:
            print(f"❌ Lookup failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Run all tests"""
    print_section("Industrial Alarm Analysis API - Ollama Edition")
    print(f"API Endpoint: {API_BASE_URL}")
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    results = []

    # Run tests in order
    results.append(("Ollama Connection", test_ollama_connection()))

    # Only continue with API tests if Ollama is available
    if results[0][1]:
        results.append(("API Health Check", test_api_health()))

        # Only continue with analysis tests if API is healthy
        if results[1][1]:
            results.append(("Single Alarm Analysis", test_single_alarm_analysis()))
            results.append(("Batch Analysis", test_batch_analysis()))
            results.append(("Alarm Lookup", test_alarm_lookup()))

    # Print summary
    print_section("Test Summary")
    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Your Ollama-powered API is working!")
    else:
        print("⚠️  Some tests failed. Check the error messages above.")

    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        exit(1)