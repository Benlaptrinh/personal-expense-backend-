#!/usr/bin/env python3
"""Script để test kết nối giữa Frontend và Backend API."""

import sys
from pathlib import Path
from typing import Any, Optional

import httpx
import requests

# Add frontend to path
frontend_path = Path(__file__).parent / "frontend"
sys.path.insert(0, str(frontend_path.parent))

from frontend.utils.api_client import API_BASE_URL


def test_backend_health() -> bool:
    """Test xem backend có đang chạy và health endpoint có hoạt động không."""
    print("🔍 Kiểm tra Backend Health Endpoint...")
    try:
        # Health endpoint không cần authentication
        health_url = f"{API_BASE_URL}/health"
        print(f"   URL: {health_url}")
        
        response = requests.get(health_url, timeout=5)
        response.raise_for_status()
        
        data = response.json()
        print(f"   ✅ Backend đang chạy!")
        print(f"   Status: {data.get('status')}")
        print(f"   Environment: {data.get('environment')}")
        return True
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Không thể kết nối đến backend tại {API_BASE_URL}")
        print(f"   Hãy đảm bảo backend đang chạy trên port 8000")
        return False
    except Exception as e:
        print(f"   ❌ Lỗi: {e}")
        return False


def test_cors_headers() -> bool:
    """Test xem CORS headers có được trả về đúng không."""
    print("\n🔍 Kiểm tra CORS Headers...")
    try:
        # Test OPTIONS request (preflight)
        health_url = f"{API_BASE_URL}/health"
        response = requests.options(
            health_url,
            headers={
                "Origin": "http://localhost:8501",
                "Access-Control-Request-Method": "GET",
            },
            timeout=5,
        )
        
        cors_headers = {
            "access-control-allow-origin": response.headers.get("access-control-allow-origin"),
            "access-control-allow-methods": response.headers.get("access-control-allow-methods"),
            "access-control-allow-credentials": response.headers.get("access-control-allow-credentials"),
        }
        
        print(f"   CORS Headers:")
        for key, value in cors_headers.items():
            print(f"   - {key}: {value}")
        
        if cors_headers["access-control-allow-origin"]:
            print(f"   ✅ CORS đã được cấu hình!")
            return True
        else:
            print(f"   ⚠️  CORS headers không được tìm thấy")
            return False
    except Exception as e:
        print(f"   ❌ Lỗi khi kiểm tra CORS: {e}")
        return False


def test_api_endpoints() -> bool:
    """Test các API endpoints chính."""
    print("\n🔍 Kiểm tra API Endpoints...")
    
    endpoints = [
        ("/health", "GET", None),
        ("/login", "POST", {"username": "test", "password": "test"}),  # Sẽ fail nhưng kiểm tra endpoint có tồn tại
    ]
    
    all_ok = True
    for endpoint, method, data in endpoints:
        try:
            url = f"{API_BASE_URL}{endpoint}"
            print(f"   Testing {method} {endpoint}...")
            
            if method == "GET":
                response = requests.get(url, timeout=5)
            elif method == "POST":
                if endpoint == "/login":
                    # Login endpoint expects form-data
                    response = requests.post(url, data=data, timeout=5)
                else:
                    response = requests.post(url, json=data, timeout=5)
            
            # Nếu endpoint tồn tại (không phải 404), coi như OK
            if response.status_code != 404:
                print(f"      ✅ Endpoint tồn tại (status: {response.status_code})")
            else:
                print(f"      ❌ Endpoint không tồn tại (404)")
                all_ok = False
        except requests.exceptions.ConnectionError:
            print(f"      ❌ Không thể kết nối")
            all_ok = False
        except Exception as e:
            # Một số lỗi khác (như 401, 422) vẫn OK vì endpoint tồn tại
            if "404" not in str(e):
                print(f"      ✅ Endpoint tồn tại (lỗi khác: {type(e).__name__})")
            else:
                print(f"      ❌ {e}")
                all_ok = False
    
    return all_ok


def test_frontend_api_client() -> bool:
    """Test xem frontend api_client có hoạt động đúng không."""
    print("\n🔍 Kiểm tra Frontend API Client...")
    try:
        from frontend.utils.api_client import api_get
        
        # Test với health endpoint (không cần auth)
        data = api_get("/health")
        print(f"   ✅ API Client hoạt động đúng!")
        print(f"   Response: {data.get('status')}")
        return True
    except Exception as e:
        print(f"   ❌ Lỗi API Client: {e}")
        return False


def main():
    """Chạy tất cả các test."""
    print("=" * 60)
    print("🧪 TEST KẾT NỐI FRONTEND - BACKEND")
    print("=" * 60)
    print(f"\n📡 API Base URL: {API_BASE_URL}\n")
    
    results = []
    
    # Test 1: Backend Health
    results.append(("Backend Health", test_backend_health()))
    
    # Test 2: CORS Headers
    if results[0][1]:  # Chỉ test CORS nếu backend đang chạy
        results.append(("CORS Configuration", test_cors_headers()))
    
    # Test 3: API Endpoints
    if results[0][1]:  # Chỉ test endpoints nếu backend đang chạy
        results.append(("API Endpoints", test_api_endpoints()))
        results.append(("Frontend API Client", test_frontend_api_client()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 KẾT QUẢ TỔNG HỢP")
    print("=" * 60)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    all_passed = all(result for _, result in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 TẤT CẢ TEST ĐỀU PASS! Frontend và Backend đã được kết nối.")
    else:
        print("⚠️  MỘT SỐ TEST FAIL. Vui lòng kiểm tra lại.")
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
