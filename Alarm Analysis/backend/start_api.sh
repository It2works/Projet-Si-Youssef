#!/bin/bash

# Startup script for Industrial Alarm Analysis API

# Always run from this script's directory (the backend/ folder)
cd "$(dirname "$0")"

echo "Starting Industrial Alarm Analysis API..."
echo "Working directory: $(pwd)"

# Create necessary directories
mkdir -p logs data

# Check if virtual environment exists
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