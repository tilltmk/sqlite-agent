#!/bin/bash

# SQLite AI Agent Startup Script

echo "🤖 Starting SQLite AI Agent..."
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo "⚠️  Ollama is not running or not accessible at http://localhost:11434"
    echo "Please start Ollama first:"
    echo "  - Install: https://ollama.ai"
    echo "  - Run: ollama serve"
    echo ""
    read -p "Press Enter to continue anyway or Ctrl+C to exit..."
fi

# Check if llama3.2 model is available
if curl -s http://localhost:11434/api/tags | grep -q "llama3.2"; then
    echo "✅ llama3.2 model found"
else
    echo "⚠️  llama3.2 model not found"
    echo "Installing llama3.2 model (this may take a while)..."
    ollama pull llama3.2
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Start the server
echo ""
echo "🚀 Starting web server..."
echo "📍 Open your browser at: http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 -m uvicorn src.server:app --host 0.0.0.0 --port 8000 --reload
