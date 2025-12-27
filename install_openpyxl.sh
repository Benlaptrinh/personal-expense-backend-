#!/bin/bash

# Quick script to install openpyxl in running Docker container
# Use this if rebuild fails due to network issues

echo "📦 Installing openpyxl in running container..."
echo ""

# Check if container is running
if ! docker compose ps web | grep -q "Up"; then
    echo "❌ Container 'web' is not running. Starting containers..."
    docker compose up -d
    sleep 3
fi

# Ensure pip is available in venv, then install openpyxl
echo "🔧 Ensuring pip is available in venv..."
if ! docker compose exec -T web python -m pip --version >/dev/null 2>&1; then
    echo "   Installing pip..."
    docker compose exec -T web python -m ensurepip --upgrade --quiet 2>/dev/null || true
fi

echo "🔧 Installing openpyxl into virtual environment..."
docker compose exec -T web python -m pip install --quiet "openpyxl>=3.1.0"

# Verify installation
echo "🔍 Verifying installation..."
if docker compose exec -T web python -c "import openpyxl; print(f'✅ openpyxl version: {openpyxl.__version__}')" 2>/dev/null; then
    echo ""
    echo "✅ Success! openpyxl is now installed."
    echo "🔄 Restarting container to ensure changes take effect..."
    docker compose restart web
    sleep 3
    echo ""
    echo "✅ Done! Excel export should now work."
    echo "📝 Test it by going to Import/Export page and clicking 'Download Excel'"
else
    echo "❌ Installation failed. Please check manually:"
    echo "   docker compose exec web python -m ensurepip --upgrade"
    echo "   docker compose exec web python -m pip install \"openpyxl>=3.1.0\""
fi

