#!/bin/bash

# Start Agilon API Server
# This script starts the Agilon Python server that handles code modifications

echo "🚀 Starting Agilon API Server..."
echo ""

# Navigate to Agilon directory
cd ~/Desktop/Agilon || {
    echo "❌ Error: Agilon directory not found at ~/Desktop/Agilon"
    exit 1
}

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  Warning: .env file not found in Agilon directory"
    echo "Make sure you have OPENAI_API_KEY set in your environment"
fi

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "📦 Activating virtual environment..."
    source venv/bin/activate
elif [ -d ".venv" ]; then
    echo "📦 Activating virtual environment..."
    source .venv/bin/activate
else
    echo "⚠️  No virtual environment found. Using system Python."
fi

# Check if required packages are installed
echo "🔍 Checking dependencies..."
python -c "import fastapi" 2>/dev/null || {
    echo "❌ Error: FastAPI not installed"
    echo "Run: pip install fastapi uvicorn openai python-dotenv llama-index-core llama-index-embeddings-openai"
    exit 1
}

# Start the server
echo "✅ Starting Agilon API server on http://localhost:8002"
echo ""
echo "Available endpoints:"
echo "  • POST /api/propose-edits - Propose code changes"
echo "  • POST /api/apply-edits - Apply proposed changes"
echo "  • POST /api/undo - Undo last commit"
echo "  • GET /api/health - Health check"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python api_server.py
