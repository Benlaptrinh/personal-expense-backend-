#!/bin/bash

# Script to rebuild backend Docker container with updated dependencies
# This ensures openpyxl and other packages are properly installed

echo "🔄 Rebuilding backend Docker container..."
echo ""

# Stop existing containers
echo "📦 Stopping existing containers..."
docker compose down

# Rebuild containers (no cache to ensure fresh install)
echo "🔨 Rebuilding containers (this may take a few minutes)..."
docker compose build --no-cache web

# Start containers
echo "🚀 Starting containers..."
docker compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 5

# Check if openpyxl is installed in the container
echo "🔍 Checking if openpyxl is installed..."
if docker compose exec -T web python -c "import openpyxl; print(f'✅ openpyxl version: {openpyxl.__version__}')" 2>/dev/null; then
    echo "✅ openpyxl is already installed"
else
    echo "❌ openpyxl not found! Installing into virtual environment..."
    docker compose exec -T web python -m ensurepip --upgrade --quiet 2>/dev/null || true
    docker compose exec -T web python -m pip install --quiet "openpyxl>=3.1.0"
    echo "✅ openpyxl installed successfully"
    
    # Verify installation
    if docker compose exec -T web python -c "import openpyxl; print(f'✅ Verified: openpyxl {openpyxl.__version__}')" 2>/dev/null; then
        echo "✅ Installation verified"
    else
        echo "⚠️  Installation may have failed. Please check manually."
    fi
fi

echo ""
echo "✅ Rebuild complete!"
echo "📝 Check backend logs with: docker compose logs -f web"
echo "🌐 Backend should be available at: http://localhost:8000"

