#!/usr/bin/env python3
"""
Standalone API test script that can be run without pytest.
Tests all backend endpoints manually using httpx.
"""
import asyncio
import json
import sys
from datetime import date, timedelta
from typing import Any

import httpx


class BackendTester:
    """Test class for backend API endpoints."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(base_url=base_url, timeout=30.0)
        self.token: str | None = None
        self.user_id: int | None = None
        self.test_results: list[dict[str, Any]] = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()

    async def check_backend_health(self) -> bool:
        """Check if backend is reachable and healthy."""
        try:
            print(f"🔍 Checking backend at {self.base_url}...")
            health_response = await self.client.get("/api/v1/health", timeout=10.0)
            if health_response.status_code == 200:
                print("✅ Backend is reachable and healthy")
                return True
            else:
                print(f"⚠️  Backend responded with status {health_response.status_code}")
                return False
        except httpx.ConnectError as e:
            print(f"❌ Connection Error: Cannot connect to {self.base_url}")
            print(f"   Error: {str(e)}")
            print("\n💡 Troubleshooting:")
            print("   1. Check if backend is running: docker compose ps")
            print("   2. Start backend: docker compose up -d")
            print("   3. Wait a few seconds for backend to start")
            print("   4. Check backend logs: docker compose logs web --tail=50")
            return False
        except httpx.TimeoutException:
            print(f"⏱️  Timeout: Backend at {self.base_url} did not respond in time")
            print("   The backend may be starting up. Please wait and try again.")
            return False
        except Exception as e:
            print(f"❌ Unexpected error: {type(e).__name__}: {str(e)}")
            import traceback
            print(f"   Traceback: {traceback.format_exc()[:300]}")
            return False

    def log_test(self, name: str, passed: bool, message: str = ""):
        """Log test result."""
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {name}")
        if message:
            print(f"   {message}")
        self.test_results.append({"name": name, "passed": passed, "message": message})

    async def authenticate(self, username: str = "testuser", password: str = "testpass"):
        """Authenticate and get access token."""
        # First check if backend is reachable
        if not await self.check_backend_health():
            self.log_test(
                "Authentication",
                False,
                f"Cannot reach backend at {self.base_url}. Please ensure it's running.",
            )
            return False

        try:

            # Try to login first
            # Login uses form data (OAuth2PasswordRequestForm)
            try:
                response = await self.client.post(
                    "/api/v1/login",
                    data={
                        "username": username,
                        "password": password,
                    },
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    timeout=10.0,
                )
                if response.status_code == 200:
                    data = response.json()
                    self.token = data.get("access_token")
                    if self.token:
                        self.log_test("Authentication", True, f"Logged in as {username}")
                        return True
            except Exception as login_error:
                print(f"Login attempt error: {str(login_error)}")

            # If login fails, try to create user first
            print(f"Login failed (status: {response.status_code if 'response' in locals() else 'N/A'}), attempting to create test user...")
            if "response" in locals():
                print(f"Response: {response.text[:200]}")

            # User registration endpoint is /api/v1/user (singular)
            try:
                create_response = await self.client.post(
                    "/api/v1/user",
                    json={
                        "username": username,
                        "email": f"{username}@test.com",
                        "password": password,
                        "name": "Test User",
                    },
                    timeout=10.0,
                )
                print(f"User creation response status: {create_response.status_code}")
                if create_response.status_code in [200, 201]:
                    print("User created successfully, trying to login again...")
                    # Try login again
                    response = await self.client.post(
                        "/api/v1/login",
                        data={
                            "username": username,
                            "password": password,
                        },
                        headers={"Content-Type": "application/x-www-form-urlencoded"},
                        timeout=10.0,
                    )
                    print(f"Login after creation status: {response.status_code}")
                    if response.status_code == 200:
                        data = response.json()
                        self.token = data.get("access_token")
                        if self.token:
                            self.log_test("Authentication", True, f"Created and logged in as {username}")
                            return True
                    else:
                        print(f"Login after creation failed: {response.text[:200]}")
                else:
                    error_text = create_response.text[:500] if hasattr(create_response, "text") else str(create_response)
                    print(f"User creation failed: {error_text}")
            except Exception as create_error:
                print(f"User creation error: {str(create_error)}")

            error_msg = response.text[:500] if "response" in locals() and hasattr(response, "text") else "Unknown error"
            self.log_test("Authentication", False, f"Failed: {error_msg}")
            return False
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            error_msg = f"Exception: {str(e)}"
            if len(error_details) > 0:
                error_msg += f"\n{traceback.format_exc()[:500]}"
            self.log_test("Authentication", False, error_msg)
            return False

    def get_headers(self) -> dict[str, str]:
        """Get headers with authentication token."""
        if not self.token:
            return {}
        return {"Authorization": f"Bearer {self.token}"}

    async def test_categories_crud(self):
        """Test Category CRUD endpoints."""
        print("\n📁 Testing Category CRUD Endpoints...")

        # List categories
        response = await self.client.get("/api/v1/categories", headers=self.get_headers())
        passed = response.status_code == 200
        self.log_test("GET /api/v1/categories", passed, f"Status: {response.status_code}")
        if passed:
            categories = response.json()
            print(f"   Found {len(categories)} categories")

        # Create category
        category_data = {
            "name": f"Test Category {date.today().isoformat()}",
            "icon": "📁",
            "color": "#FF0000",
        }
        response = await self.client.post(
            "/api/v1/categories", json=category_data, headers=self.get_headers()
        )
        passed = response.status_code == 201
        self.log_test("POST /api/v1/categories", passed, f"Status: {response.status_code}")
        if not passed:
            return None
        created_category = response.json()
        category_id = created_category["id"]
        print(f"   Created category ID: {category_id}")

        # Get category by ID
        response = await self.client.get(
            f"/api/v1/categories/{category_id}", headers=self.get_headers()
        )
        passed = response.status_code == 200
        self.log_test("GET /api/v1/categories/{id}", passed, f"Status: {response.status_code}")

        # Update category
        update_data = {"name": "Updated Test Category", "color": "#00FF00"}
        response = await self.client.put(
            f"/api/v1/categories/{category_id}", json=update_data, headers=self.get_headers()
        )
        passed = response.status_code == 200
        self.log_test("PUT /api/v1/categories/{id}", passed, f"Status: {response.status_code}")

        return category_id

    async def test_expenses_crud(self, category_id: int):
        """Test Expense CRUD endpoints."""
        print("\n💰 Testing Expense CRUD Endpoints...")

        # Create expense
        expense_data = {
            "amount": 100.50,
            "category_id": category_id,
            "date": date.today().isoformat(),
            "description": "Test expense from API test",
            "is_recurring": False,
        }
        response = await self.client.post(
            "/api/v1/expenses", json=expense_data, headers=self.get_headers()
        )
        passed = response.status_code == 201
        self.log_test("POST /api/v1/expenses", passed, f"Status: {response.status_code}")
        if not passed:
            return None
        created_expense = response.json()
        expense_id = created_expense["id"]
        print(f"   Created expense ID: {expense_id}")

        # List expenses
        response = await self.client.get("/api/v1/expenses", headers=self.get_headers())
        passed = response.status_code == 200
        self.log_test("GET /api/v1/expenses", passed, f"Status: {response.status_code}")
        if passed:
            expenses = response.json()
            print(f"   Found {len(expenses)} expenses")

        # Get expense by ID
        response = await self.client.get(
            f"/api/v1/expenses/{expense_id}", headers=self.get_headers()
        )
        passed = response.status_code == 200
        self.log_test("GET /api/v1/expenses/{id}", passed, f"Status: {response.status_code}")

        return expense_id

    async def test_statistics_endpoints(self):
        """Test Statistics endpoints."""
        print("\n📊 Testing Statistics Endpoints...")

        today = date.today()
        start_date = (today - timedelta(days=30)).isoformat()

        # Test by-category
        response = await self.client.get(
            "/api/v1/statistics/by-category",
            headers=self.get_headers(),
            params={"start_date": start_date},
        )
        passed = response.status_code == 200
        self.log_test("GET /api/v1/statistics/by-category", passed, f"Status: {response.status_code}")
        if passed:
            data = response.json()
            print(f"   Found {len(data)} categories with expenses")

        # Test trend
        response = await self.client.get(
            "/api/v1/statistics/trend",
            headers=self.get_headers(),
            params={"start_date": start_date},
        )
        passed = response.status_code == 200
        self.log_test("GET /api/v1/statistics/trend", passed, f"Status: {response.status_code}")

        # Test monthly-report
        response = await self.client.get("/api/v1/statistics/monthly-report", headers=self.get_headers())
        passed = response.status_code == 200
        self.log_test("GET /api/v1/statistics/monthly-report", passed, f"Status: {response.status_code}")

        # Test monthly detail
        response = await self.client.get(
            f"/api/v1/statistics/monthly/{today.year}/{today.month}",
            headers=self.get_headers(),
        )
        passed = response.status_code == 200
        self.log_test(
            "GET /api/v1/statistics/monthly/{year}/{month}",
            passed,
            f"Status: {response.status_code}",
        )

        # Test comparison
        response = await self.client.get(
            "/api/v1/statistics/comparison",
            headers=self.get_headers(),
            params={"year": today.year, "month": today.month},
        )
        passed = response.status_code == 200
        self.log_test("GET /api/v1/statistics/comparison", passed, f"Status: {response.status_code}")

        # Test total
        response = await self.client.get(
            "/api/v1/statistics/total",
            headers=self.get_headers(),
            params={"start_date": start_date},
        )
        passed = response.status_code == 200
        self.log_test("GET /api/v1/statistics/total", passed, f"Status: {response.status_code}")

    async def test_file_endpoints(self):
        """Test File import/export endpoints."""
        print("\n📄 Testing File Endpoints...")

        # Test CSV export
        response = await self.client.get("/api/v1/files/export/csv", headers=self.get_headers())
        passed = response.status_code == 200
        self.log_test("GET /api/v1/files/export/csv", passed, f"Status: {response.status_code}")
        if passed:
            print(f"   CSV size: {len(response.content)} bytes")

        # Test Excel export (may fail if openpyxl not installed)
        response = await self.client.get("/api/v1/files/export/excel", headers=self.get_headers())
        passed = response.status_code == 200
        if not passed and response.status_code == 500:
            error_msg = response.json().get("detail", "")
            if "openpyxl" in error_msg.lower():
                self.log_test(
                    "GET /api/v1/files/export/excel",
                    False,
                    "openpyxl not installed (optional)",
                )
            else:
                self.log_test(
                    "GET /api/v1/files/export/excel",
                    False,
                    f"Error: {error_msg}",
                )
        else:
            self.log_test("GET /api/v1/files/export/excel", passed, f"Status: {response.status_code}")
            if passed:
                print(f"   Excel size: {len(response.content)} bytes")

    async def test_category_delete_protection(self, category_id: int):
        """Test that category deletion is protected when it has expenses."""
        print("\n🔒 Testing Category Delete Protection...")

        # Try to delete category with expenses - should fail
        response = await self.client.delete(
            f"/api/v1/categories/{category_id}", headers=self.get_headers()
        )
        passed = response.status_code == 400  # Should be 400 Bad Request
        self.log_test(
            "DELETE /api/v1/categories/{id} (with expenses)",
            passed,
            f"Status: {response.status_code} (expected 400)",
        )
        if passed:
            print("   ✅ Correctly prevented deletion of category with expenses")

    async def run_all_tests(self):
        """Run all tests."""
        print("=" * 60)
        print("🧪 Backend API Test Suite")
        print("=" * 60)
        print(f"Testing backend at: {self.base_url}")
        print("")

        # Authenticate
        print("🔐 Step 1: Authentication")
        if not await self.authenticate():
            print("\n❌ Authentication failed. Cannot continue tests.")
            print("\n💡 Quick fixes:")
            print("   1. Ensure backend is running: docker compose ps")
            print("   2. Start backend: docker compose up -d")
            print("   3. Wait 10-15 seconds for backend to fully start")
            print("   4. Check logs: docker compose logs web --tail=50")
            print("   5. Run health check: curl http://localhost:8000/api/v1/health")
            return

        # Test categories
        category_id = await self.test_categories_crud()
        if not category_id:
            print("\n⚠️  Category tests failed. Skipping dependent tests.")
            return

        # Test expenses
        expense_id = await self.test_expenses_crud(category_id)

        # Test statistics
        await self.test_statistics_endpoints()

        # Test files
        await self.test_file_endpoints()

        # Test category delete protection
        if category_id:
            await self.test_category_delete_protection(category_id)

        # Print summary
        print("\n" + "=" * 60)
        print("📋 Test Summary")
        print("=" * 60)
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r["passed"])
        failed = total - passed

        print(f"Total Tests: {total}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")

        if failed > 0:
            print("\nFailed Tests:")
            for result in self.test_results:
                if not result["passed"]:
                    print(f"  - {result['name']}: {result['message']}")

        print("=" * 60)

        return failed == 0


async def main():
    """Main entry point."""
    import sys

    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    print(f"Testing backend at: {base_url}")

    async with BackendTester(base_url) as tester:
        success = await tester.run_all_tests()
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    asyncio.run(main())
