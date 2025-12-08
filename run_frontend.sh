#!/bin/bash

# Script to run Streamlit frontend with hot reload enabled
# Usage: ./run_frontend.sh
#
# Hot reload is automatically enabled via .streamlit/config.toml
# Just save any Python file and the app will automatically refresh!

cd "$(dirname "$0")"

echo "🚀 Starting Streamlit frontend..."
echo "📝 Hot reload is ENABLED - save any Python file to see changes instantly!"
echo "🌐 App will open at: http://localhost:8501"
echo ""

# Run Streamlit (config is loaded from .streamlit/config.toml)
streamlit run frontend/app.py
