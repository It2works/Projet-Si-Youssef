#!/bin/bash

# Installation script for Industrial Alarm Analysis API (Ollama Edition)

# Always run from this script's directory (the backend/ folder)
cd "$(dirname "$0")"

echo "🏭 Industrial Alarm Analysis API - Ollama Installation"
echo "Working directory: $(pwd)"
echo "========================================================"

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

# Check Ollama installation
echo ""
echo "Checking Ollama installation..."
if command -v ollama &> /dev/null; then
    echo "✅ Ollama is installed"
    ollama version
else
    echo "❌ Ollama is not installed."
    echo "Install Ollama from: https://ollama.com/download"
    exit 1
fi

# Check if Ollama is running
echo ""
echo "Checking if Ollama is running..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✅ Ollama is running"
else
    echo "⚠️  Ollama is not running."
    echo "Start it with: ollama serve"
    echo ""
    read -p "Do you want to start Ollama now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Starting Ollama in background..."
        ollama serve &
        sleep 3
        echo "✅ Ollama started"
    else
        echo "Please start Ollama manually with: ollama serve"
        exit 1
    fi
fi

# Check Qwen model
echo ""
echo "Checking Qwen 2.5 7B model..."
if ollama list | grep -q "qwen2.5:7b"; then
    echo "✅ Qwen 2.5 7B model is available"
else
    echo "⚠️  Qwen 2.5 7B model not found."
    echo "This will download ~4GB of data."
    echo ""
    read -p "Do you want to download Qwen 2.5 7B now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Downloading Qwen 2.5 7B (this may take a while)..."
        ollama pull qwen2.5:7b
        if [ $? -eq 0 ]; then
            echo "✅ Model downloaded successfully"
        else
            echo "❌ Failed to download model"
            exit 1
        fi
    else
        echo "Please download the model later with: ollama pull qwen2.5:7b"
        exit 1
    fi
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    exit 1
fi

echo "✅ Virtual environment created"

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed successfully"

# Create necessary directories
echo ""
echo "Creating necessary directories..."
mkdir -p logs data

echo "✅ Directories created"

# Create environment file
if [ ! -f .env ]; then
    echo "Creating environment configuration file..."
    cat > .env << 'EOF'
# API Settings
APP_NAME="Industrial Alarm Analysis API"
APP_VERSION="2.0.0 (Ollama Edition)"
ENVIRONMENT=development
DEBUG=true

# Server Settings
HOST=0.0.0.0
PORT=8000

# Ollama Settings
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b

# Processing Settings
MAX_BATCH_SIZE=10
DEFAULT_ANALYSIS_MODE=correlated

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/api.log
EOF
    echo "✅ Environment file created (.env)"
else
    echo "⚠️  Environment file already exists (.env)"
fi

# Make scripts executable
chmod +x start_ollama_api.sh
chmod +x test_ollama_api.py

echo ""
echo "🎉 Installation completed successfully!"
echo ""
echo "Quick Start:"
echo "1. Make sure Ollama is running: ollama serve"
echo "2. Start the API: ./start_ollama_api.sh"
echo "3. Test the system: python test_ollama_api.py"
echo "4. Access documentation: http://localhost:8000/docs"
echo ""
echo "📚 Full documentation: OLLAMA_README.md"
echo ""
echo "⚡ With Ollama, startup is instant - no model download needed!"