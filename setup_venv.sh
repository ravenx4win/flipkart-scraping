#!/bin/bash

# Setup script for Flipkart Scraper Virtual Environment

echo "🗑️ Removing old virtual environment..."
rm -rf venv

echo "📦 Creating new virtual environment..."
python3 -m venv venv

echo "🔌 Activating virtual environment..."
source venv/bin/activate

echo "⬆️ Upgrading pip..."
pip install --upgrade pip

echo "📋 Installing requirements..."
pip install -r requirements.txt

echo "🎭 Installing Playwright browsers..."
playwright install

echo "✅ Virtual environment setup complete!"
echo ""
echo "To activate the environment, run:"
echo "source venv/bin/activate"
echo ""
echo "To test the scraper, run:"
echo "python3 main.py --help"
