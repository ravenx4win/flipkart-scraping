#!/bin/bash

echo "🚀 Setting up Flipkart Scraper for GitHub upload..."
echo "=================================================="

# Check if Git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install Git first."
    exit 1
fi

# Initialize Git repository
echo "📁 Initializing Git repository..."
git init

# Check if .gitignore exists
if [ ! -f ".gitignore" ]; then
    echo "❌ .gitignore file not found. Please create it first."
    exit 1
fi

# Add all files to Git
echo "📝 Adding files to Git..."
git add .

# Make initial commit
echo "💾 Making initial commit..."
git commit -m "Initial commit: Flipkart scraper with multiple modes

- Web scraper for Flipkart products
- Multiple scraping modes: search, category, trending, bulk
- Playwright integration for JavaScript content
- Comprehensive data extraction
- Rate limiting and error handling
- Command-line interface
- JSON data export with timestamps"

echo ""
echo "✅ Git repository initialized successfully!"
echo ""
echo "🔗 Next steps to upload to GitHub:"
echo "1. Go to https://github.com/ravenx4win"
echo "2. Click 'New' to create a new repository"
echo "3. Name it 'flipkart-scraper' (or your preferred name)"
echo "4. Don't initialize with README (you already have one)"
echo "5. Copy the repository URL"
echo "6. Run these commands:"
echo ""
echo "   git remote add origin https://github.com/ravenx4win/YOUR_REPO_NAME.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "📋 Files that will be uploaded:"
echo "✅ Source code files (main.py, config.py, etc.)"
echo "✅ Documentation (README.md, commands.txt, etc.)"
echo "✅ Requirements and setup files"
echo "❌ Virtual environment (venv/) - excluded"
echo "❌ Scraped data files (data/*.json) - excluded"
echo "❌ Log files (logs/*.log) - excluded"
echo "❌ Python cache files (__pycache__/) - excluded"
echo ""
echo "🎉 Your project is ready for GitHub!"
