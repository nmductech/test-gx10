#!/bin/bash
# Setup script for ASUS GX10 Testing Suite

echo "========================================"
echo "ASUS GX10 Testing Suite - Setup"
echo "========================================"
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "Error: Python 3 not found. Please install Python 3.10+"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "Error: Failed to create virtual environment"
    exit 1
fi

echo "✓ Virtual environment created"

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies"
    exit 1
fi

echo "✓ Dependencies installed"

# Create directories
echo ""
echo "Creating directories..."
mkdir -p data/videos
mkdir -p data/images
mkdir -p models
mkdir -p results/logs
mkdir -p results/reports
mkdir -p results/01_realtime
mkdir -p results/02_video_analytics
mkdir -p results/03_fp4_inference
mkdir -p results/04_image_generation

echo "✓ Directories created"

# Check GPU
echo ""
echo "Checking GPU..."
python3 utils/system_info.py

# Done
echo ""
echo "========================================"
echo "✓ Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Download models (optional): python utils/download_models.py"
echo "3. Add test videos to: data/videos/"
echo "4. Run tests: python run_all_tests.py"
echo ""
echo "For more info, see: GETTING_STARTED.md"
echo ""

