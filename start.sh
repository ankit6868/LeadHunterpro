#!/bin/bash
set -e

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Install backend Python deps
echo "Installing backend dependencies..."
pip install -r "$ROOT_DIR/backend/requirements.txt" -q

# Install frontend Node deps
echo "Installing frontend dependencies..."
npm install --silent --prefix "$ROOT_DIR/frontend"

# Start backend in background
echo "Starting backend on port 8000..."
cd "$ROOT_DIR/backend" && uvicorn main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait for backend to be ready
sleep 4

# Start frontend on port 5000 (required for Replit webview)
echo "Starting frontend on port 5000..."
cd "$ROOT_DIR/frontend" && npm run dev
