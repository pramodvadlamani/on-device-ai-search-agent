#!/bin/bash
# Backend startup script for Email Search Agent

echo "Starting Email Search Agent Backend..."
echo "========================================"
echo ""
echo "Prerequisites:"
echo "  - LM Studio must be running on http://localhost:1234"
echo "  - Chat model and embedding model (text-embedding-nomic-embed-text-v1.5) must be loaded"
echo ""
echo "Backend will start on: http://localhost:8000"
echo ""

# Navigate to project root
cd "$(dirname "$0")"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Start backend
echo "Starting backend server..."
python3 backend/main.py
