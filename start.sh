#!/bin/bash
# Start both backend and frontend for development

echo "🚀 Starting Incident Response Agent Swarm..."
echo ""

# Check for .env
if [ ! -f .env ]; then
  echo "⚠️  No .env file found. Copy .env.example to .env and add your OPENAI_API_KEY"
  echo "   cp .env.example .env"
  exit 1
fi

# Start backend
echo "📡 Starting backend on http://localhost:8000..."
cd backend
source venv/bin/activate
uvicorn backend.server:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

# Start frontend
echo "🎨 Starting frontend on http://localhost:3000..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ Both servers running!"
echo "   Frontend: http://localhost:3000"
echo "   Backend:  http://localhost:8000"
echo "   Press Ctrl+C to stop both"
echo ""

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
wait
