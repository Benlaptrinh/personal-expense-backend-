# Backend Testing Guide

## Automated Test Scripts

### Quick Start (Recommended)

Use the quick start script to automatically start backend and run tests:

```bash
# This will check if backend is running, start it if needed, and wait for it to be ready
./scripts/quick_start.sh

# Then run tests
uv run python scripts/test_backend_api.py
```

### 1. Standalone API Test Script

Run the standalone test script to test all backend endpoints:

```bash
# Option 1: Use quick start script (recommended)
./scripts/quick_start.sh
uv run python scripts/test_backend_api.py

# Option 2: Manual start
docker compose up -d
sleep 10  # Wait for backend to start
uv run python scripts/test_backend_api.py

# Option 3: With custom URL
uv run python scripts/test_backend_api.py http://localhost:8000
```

### Check Backend Status

Before running tests, you can check if backend is ready:

```bash
# Quick check script
./scripts/check_backend.sh

# Or manually
curl http://localhost:8000/api/v1/health
docker compose ps
```

This script will:
- Authenticate (create test user if needed)
- Test all Category CRUD endpoints
- Test all Expense CRUD endpoints
- Test all Statistics endpoints
- Test File import/export endpoints
- Test category deletion protection

### 2. Pytest Tests

Run pytest tests (requires test database setup):

```bash
# Install test dependencies
uv sync

# Run all tests
pytest tests/test_backend_completion.py -v

# Run specific test
pytest tests/test_backend_completion.py::test_category_crud -v
```

## Test Coverage

### Category Endpoints
- ✅ GET /api/v1/categories - List all categories
- ✅ POST /api/v1/categories - Create category
- ✅ GET /api/v1/categories/{id} - Get category by ID
- ✅ PUT /api/v1/categories/{id} - Update category
- ✅ DELETE /api/v1/categories/{id} - Delete category (with protection)

### Statistics Endpoints
- ✅ GET /api/v1/statistics/total - Total expenses
- ✅ GET /api/v1/statistics/by-category - Expenses by category
- ✅ GET /api/v1/statistics/trend - Daily trend
- ✅ GET /api/v1/statistics/monthly-report - Monthly summary list
- ✅ GET /api/v1/statistics/monthly/{year}/{month} - Detailed monthly summary
- ✅ GET /api/v1/statistics/comparison - Month comparison
- ✅ GET /api/v1/statistics/budget-vs-actual - Budget comparison

### File Endpoints
- ✅ GET /api/v1/files/export/csv - Export to CSV
- ✅ GET /api/v1/files/export/excel - Export to Excel
- ✅ POST /api/v1/files/import/csv - Import from CSV

## Manual Testing with Swagger UI

1. Start the backend:
   ```bash
   docker compose up
   ```

2. Open Swagger UI:
   ```
   http://localhost:8000/docs
   ```

3. Test endpoints interactively:
   - Click "Authorize" and enter your token
   - Try each endpoint
   - Check responses

## Expected Test Results

All tests should pass if:
- Backend is running
- Database is accessible
- Dependencies are installed (including openpyxl for Excel export)

If tests fail:
1. Check backend logs: `docker compose logs backend`
2. Verify database connection
3. Check that all dependencies are installed: `uv sync`
4. Verify environment variables are set correctly
