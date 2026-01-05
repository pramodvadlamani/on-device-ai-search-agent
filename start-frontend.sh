#!/bin/bash
# Frontend startup script for Email Search Agent

echo "Starting Email Search Agent Frontend..."
echo "========================================"
echo ""
echo "Prerequisites:"
echo "  - Backend must be running on http://localhost:8000"
echo ""
echo "Frontend will start on: http://localhost:5173"
echo ""

# Navigate to frontend directory
cd "$(dirname "$0")/frontend"

# Start frontend
echo "Starting frontend development server..."
npm run dev
