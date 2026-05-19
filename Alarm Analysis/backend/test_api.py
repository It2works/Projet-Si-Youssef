#!/usr/bin/env python3
"""
Test script for Industrial Alarm Analysis API
Tests basic functionality and validates the system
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

def test_health_check():
    """Test the health check endpoint"""
    print_section("Testing Health Check")

    try:
        response = requests.get(f"{API_BASE_URL}{API_PREFIX}/health")
        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print("✅ Health check passed!")
            print(f"Model Loaded: {data.get('model_loaded')}")
            print(f"GPU Available: {data.get('gpu_available')}")
            print(f"Knowledge Base Loaded: {data.get('knowledge_base_loaded')}")
            print(f"Total Alarms Known: {data.get('total_alarms_known')}")
            print(f"Uptime: {data.get('uptime_seconds', 0):.1f} seconds")
            return True
        else:
            print(f"❌ Health check failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error connecting to API: {e}")
        print("Make sure the API is running: ./start_api.sh")
        return False

def test_single_alarm_analysis():
    """Test single alarm analysis"""
    print_section("Testing Single Alarm Analysis")

    alarm_data = {
        "variable_name": "FP_ALM_GEN_DB222_DD0",
        "bit_number": 24,
        "timestamp": datetime.now().isoformat(),
        "additional_context": "Emergency stop activated in main control room",
        "operator_notes": "Testing emergency response procedures"
    }

    try:
        print(f"Analyzing alarm: {alarm_data['variable_name']} bit {alarm_data['bit_number']}")
        start_time = time.time()

        response = requests.post(
            f"{API_BASE_URL}{API_PREFIX}/analyze",
            json=alarm_data,
            headers={"Content-Type": "application/json"}
        )

        processing_time = time.time() - start_time

        if response.status_code == 200:
            data = response.json()
            print(f"✅ Analysis completed in {processing_time:.2f}s")
            print(f"Alarm ID: {data.get('alarm_id')}")
            print(f"Severity: {data.get('severity')}")
            print(f"System: {data.get('system')}")
            print(f"Description: {data.get('description')}")
            print(f"Recommendations: {len(data.get('recommendations', []))}")
            print(f"Safety Procedures: {len(data.get('safety_procedures', []))}")
            print(f"Maintenance Actions: {len(data.get('maintenance_actions', []))}")
            print(f"Processing Time: {data.get('processing_time_ms')}ms")
            return True
        else:
            print(f"❌ Analysis failed: {response.text}")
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
                "variable_name": "FP_ALM_TRF_DB222_DD8",
                "bit_number": 24,
                "timestamp": datetime.now().isoformat()
            }
        ],
        "analysis_mode": "correlated"
    }

    try:
        print(f"Analyzing batch of {len(batch_data['alarms'])} alarms")
        start_time = time.time()

        response = requests.post(
            f"{API_BASE_URL}{API_PREFIX}/analyze/batch",
            json=batch_data,
            headers={"Content-Type": "application/json"}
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
            print(f"Similar Alarms: {data.get('similar_alarms')}")
            return True
        else:
            print(f"❌ Lookup failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_stream_monitoring():
    """Test stream monitoring endpoint"""
    print_section("Testing Stream Monitoring")

    stream_data = {
        "variable_name": "FP_ALM_SID_DB222_DD16",
        "bit_number": 24,
        "timestamp": datetime.now().isoformat(),
        "value": "1",
        "stream_id": "test_stream_001"
    }

    try:
        response = requests.post(
            f"{API_BASE_URL}{API_PREFIX}/monitor/stream",
            json=stream_data,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            data = response.json()
            print("✅ Stream monitoring successful!")
            print(f"Requires Immediate Attention: {data.get('requires_immediate_attention')}")
            print(f"Trend Analysis: {data.get('trend_analysis')}")
            return True
        else:
            print(f"❌ Stream monitoring failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Run all tests"""
    print_section("Industrial Alarm Analysis API - Test Suite")
    print(f"API Endpoint: {API_BASE_URL}")
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    results = []

    # Run tests
    results.append(("Health Check", test_health_check()))
    results.append(("Single Alarm Analysis", test_single_alarm_analysis()))
    results.append(("Batch Analysis", test_batch_analysis()))
    results.append(("Alarm Lookup", test_alarm_lookup()))
    results.append(("Stream Monitoring", test_stream_monitoring()))

    # Print summary
    print_section("Test Summary")
    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed!")
    else:
        print("⚠️  Some tests failed. Check the API logs for details.")

    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        exit(1)