#!/bin/bash

# Installation script for Industrial Alarm Analysis API

# Always run from this script's directory (the backend/ folder)
cd "$(dirname "$0")"

echo "🏭 Industrial Alarm Analysis API - Installation"
echo "Working directory: $(pwd)"
echo "================================================"

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

# Check CUDA availability
echo "Checking CUDA availability..."
if command -v nvidia-smi &> /dev/null; then
    echo "✅ NVIDIA GPU detected"
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
else
    echo "⚠️  No NVIDIA GPU detected. The API will run in CPU mode (slower performance)."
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
echo "Installing dependencies (this may take 10-15 minutes)..."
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
    cp .env.example .env
    echo "✅ Environment file created (.env)"
    echo "   You can edit this file to customize settings"
else
    echo "⚠️  Environment file already exists (.env)"
fi

# Make scripts executable
chmod +x start_api.sh
chmod +x test_api.py

echo ""
echo "🎉 Installation completed successfully!"
echo ""
echo "Next steps:"
echo "1. Review and edit .env file if needed"
echo "2. Start the API: ./start_api.sh"
echo "3. Test the API: python test_api.py"
echo "4. Access documentation: http://localhost:8000/docs"
echo ""
echo "Note: First startup may take several minutes to download the Qwen 2.5 7B model."