#!/bin/bash

# Startup script for Industrial Alarm Analysis API with Ollama

# Always run from this script's directory (the backend/ folder)
cd "$(dirname "$0")"

echo "🚀 Starting Industrial Alarm Analysis API (Ollama Edition)"
echo "Working directory: $(pwd)"

# Create necessary directories
mkdir -p logs data

# Check if Ollama is running
echo "Checking Ollama service..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "❌ Ollama is not running!"
    echo "Start Ollama with: ollama serve"
    exit 1
fi

echo "✅ Ollama is running"

# Check if Qwen model is available
echo "Checking Qwen 2.5 7B model..."
if ! ollama list | grep -q "qwen2.5:7b"; then
    echo "⚠️  Qwen 2.5 7B model not found"
    echo "Pull the model with: ollama pull qwen2.5:7b"
    echo "Or use a different model in services/ollama_service.py"
    exit 1
fi

echo "✅ Qwen 2.5 7B model is available"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Set environment variables
export ENVIRONMENT=development
export DEBUG=true
export LOG_LEVEL=INFO

# Run the application
echo "Starting API server..."
python -m uvicorn api.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --reload \
    --log-level info

echo "API started successfully!"
echo "API Documentation: http://localhost:8000/docs"
echo "Health Check: http://localhost:8000/api/v1/health"