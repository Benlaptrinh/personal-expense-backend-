#!/bin/bash
# Quick script to check if backend is running and ready

echo "🔍 Checking backend status..."
echo ""

# Check if backend is responding
echo "1. Testing health endpoint..."
HEALTH_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/v1/health 2>/dev/null)

if [ "$HEALTH_RESPONSE" = "200" ]; then
    echo "   ✅ Backend is running and healthy (HTTP $HEALTH_RESPONSE)"
else
    echo "   ❌ Backend health check failed (HTTP $HEALTH_RESPONSE)"
    echo ""
    echo "   Checking Docker containers..."
    docker compose ps
    echo ""
    echo "   To start backend, run:"
    echo "   docker compose up -d"
    exit 1
fi

echo ""
echo "2. Testing login endpoint availability..."
LOGIN_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X POST http://localhost:8000/api/v1/login 2>/dev/null)
if [ "$LOGIN_RESPONSE" = "422" ] || [ "$LOGIN_RESPONSE" = "401" ]; then
    echo "   ✅ Login endpoint is available (HTTP $LOGIN_RESPONSE - expected for missing credentials)"
else
    echo "   ⚠️  Login endpoint returned: HTTP $LOGIN_RESPONSE"
fi

echo ""
echo "3. Checking Docker containers..."
docker compose ps

echo ""
echo "✅ Backend appears to be ready for testing!"
echo "   Run: uv run python scripts/test_backend_api.py"
