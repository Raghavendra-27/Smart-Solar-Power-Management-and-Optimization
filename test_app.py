#!/usr/bin/env python3
"""
Simple test script for the Solar Panel Tilt Angle Prediction App
"""

import requests
import json
import time
import sys

def test_api():
    """Test the API endpoint"""
    print("Testing Solar Panel Tilt Angle Prediction API...")
    
    # Test data
    test_data = {
        "year": 2023,
        "month": 12,
        "day": 1,
        "hour": 12,
        "clrsky_sfc_sw_dwn": 500.0,
        "allsky_sfc_sw_dwn": 450.0,
        "allsky_kt": 0.6,
        "allsky_srf_alb": 0.2,
        "qv2m": 8.5,
        "t2m": 25.0,
        "ws10m": 2.5
    }
    
    try:
        # Wait a moment for the server to start
        time.sleep(2)
        
        # Test API endpoint
        response = requests.post('http://localhost:5000/api/predict', 
                               json=test_data, 
                               timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API Test Passed!")
            print(f"Random Forest Prediction: {result.get('rf_prediction', 'N/A')}°")
            print(f"LSTM Prediction: {result.get('lstm_prediction', 'N/A')}°")
            print(f"Theoretical Angle: {result.get('theoretical_angle', 'N/A')}°")
            return True
        else:
            print(f"❌ API Test Failed! Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure the Flask app is running on http://localhost:5000")
        return False
    except Exception as e:
        print(f"❌ Test Failed: {str(e)}")
        return False

def test_web_interface():
    """Test the web interface"""
    print("\nTesting Web Interface...")
    
    try:
        response = requests.get('http://localhost:5000/', timeout=10)
        
        if response.status_code == 200:
            print("✅ Web Interface Test Passed!")
            return True
        else:
            print(f"❌ Web Interface Test Failed! Status Code: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure the Flask app is running on http://localhost:5000")
        return False
    except Exception as e:
        print(f"❌ Test Failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Solar Panel Tilt Angle Prediction App Tests")
    print("=" * 60)
    
    # Test web interface
    web_test = test_web_interface()
    
    # Test API
    api_test = test_api()
    
    print("\n" + "=" * 60)
    if web_test and api_test:
        print("🎉 All tests passed! The application is working correctly.")
        print("\nYou can now:")
        print("1. Open http://localhost:5000 in your browser")
        print("2. Use the web interface to make predictions")
        print("3. View visualizations at http://localhost:5000/visualize")
        return 0
    else:
        print("❌ Some tests failed. Please check the application.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
