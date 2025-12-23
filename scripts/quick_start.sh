#!/bin/bash
# Quick start script to ensure backend is running before tests

echo "🚀 Quick Start - Backend Test Setup"
echo "===================================="
echo ""

# Check if docker compose is available
if ! command -v docker-compose &> /dev/null && ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed or not in PATH"
    exit 1
fi

# Check if backend is already running
echo "1. Checking if backend is already running..."
HEALTH_CHECK=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/v1/health 2>/dev/null)

if [ "$HEALTH_CHECK" = "200" ]; then
    echo "   ✅ Backend is already running!"
    echo ""
    echo "   You can now run tests:"
    echo "   uv run python scripts/test_backend_api.py"
    exit 0
fi

echo "   ⚠️  Backend is not running"
echo ""

# Start backend
echo "2. Starting backend with docker compose..."
docker compose up -d

if [ $? -ne 0 ]; then
    echo "   ❌ Failed to start backend"
    exit 1
fi

echo "   ✅ Backend started"
echo ""

# Wait for backend to be ready
echo "3. Waiting for backend to be ready..."
MAX_ATTEMPTS=30
ATTEMPT=0

while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
    HEALTH_CHECK=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/v1/health 2>/dev/null)
    
    if [ "$HEALTH_CHECK" = "200" ]; then
        echo "   ✅ Backend is ready!"
        echo ""
        echo "   You can now run tests:"
        echo "   uv run python scripts/test_backend_api.py"
        exit 0
    fi
    
    ATTEMPT=$((ATTEMPT + 1))
    echo "   ⏳ Waiting... ($ATTEMPT/$MAX_ATTEMPTS)"
    sleep 1
done

echo "   ❌ Backend did not become ready after $MAX_ATTEMPTS seconds"
echo ""
echo "   Check logs: docker compose logs web --tail=50"
exit 1
