#!/bin/bash
# Install backend deps
echo "📦 Installing backend dependencies..."
cd backend
pip install -r requirements.txt -q

# Install frontend deps
echo "📦 Installing frontend dependencies..."
cd ../frontend
npm install --silent

# Start backend in background
echo "🚀 Starting backend on port 8000..."
cd ../backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Wait for backend
sleep 3

# Start frontend
echo "🚀 Starting frontend on port 3000..."
cd ../frontend
npm run dev &
FRONTEND_PID=$!

echo "✅ LeadHunter Pro running!"
echo "   Frontend: http://localhost:3000"
echo "   Backend:  http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"

# Keep both alive
wait $BACKEND_PID $FRONTEND_PID
