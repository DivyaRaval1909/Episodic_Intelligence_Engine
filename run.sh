#!/bin/bash

# Configuration
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
VENV_DIR="$PROJECT_DIR/venv"
PORT_BACKEND=8000
PORT_FRONTEND=8501

echo "========================================"
echo "🎬 Starting Episodic Intelligence Engine"
echo "========================================"

# Step 1: Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: python3 is not installed or not in PATH."
    exit 1
fi

# Step 2: Create Virtual Environment if it doesn't exist
if [ ! -d "$VENV_DIR" ]; then
    echo "📦 Virtual environment not found. Creating one..."
    python3 -m venv "$VENV_DIR"
    echo "✅ Virtual environment created at $VENV_DIR"
fi

# Activate virtual environment
source "$VENV_DIR/bin/activate"

# Step 3: Install/Update Dependencies
echo "📥 Checking and installing dependencies from requirements.txt..."
pip install -r "$PROJECT_DIR/requirements.txt" > /dev/null
if [ $? -ne 0 ]; then
    echo "❌ Error: Failed to install dependencies."
    exit 1
fi
echo "✅ Dependencies are up to date."

# Step 4: Kill existing processes on the required ports (Mac/Linux)
echo "🧹 Cleaning up previous instances..."
lsof -ti:$PORT_BACKEND | xargs kill -9 2>/dev/null
lsof -ti:$PORT_FRONTEND | xargs kill -9 2>/dev/null


# Step 5: Start the FastAPI Backend
echo "🚀 Starting FastAPI Backend on port $PORT_BACKEND..."
python3 "$PROJECT_DIR/main.py" &
BACKEND_PID=$!

# Wait briefly to ensure backend starts
sleep 3

# Step 6: Start the Streamlit Frontend
echo "🎨 Starting Streamlit Frontend on port $PORT_FRONTEND..."
streamlit run "$PROJECT_DIR/frontend/app.py" --server.headless true --browser.gatherUsageStats false &
FRONTEND_PID=$!

echo "========================================"
echo "✅ All services started successfully!"
echo "Backend API (Swagger): http://localhost:$PORT_BACKEND/docs"
echo "Frontend UI:           http://localhost:$PORT_FRONTEND"
echo "========================================"
echo "Press [CTRL+C] to stop all services."

# Trap CTRL+C to kill background processes on exit
trap "echo -e '\n🛑 Stopping services...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" SIGINT SIGTERM

# Keep the script running to hold the UI
wait
