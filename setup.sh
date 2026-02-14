#!/bin/bash

# DocuChat Pro Setup Script

echo "🚀 DocuChat Pro - Setup Script"
echo "================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+ first."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ first."
    exit 1
fi

echo "✅ Node.js found: $(node --version)"

# Create virtual environment
echo ""
echo "📦 Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "📥 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating data directories..."
mkdir -p data/uploads data/processed data/chroma_db logs

# Copy env example
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your Azure OpenAI credentials!"
else
    echo "✅ .env file already exists"
fi

# Setup frontend
echo ""
echo "🎨 Setting up frontend..."
cd frontend

if [ ! -d "node_modules" ]; then
    echo "📥 Installing frontend dependencies..."
    npm install
else
    echo "✅ Frontend dependencies already installed"
fi

cd ..

# Create .gitkeep files
touch data/uploads/.gitkeep
touch data/processed/.gitkeep
touch data/chroma_db/.gitkeep

echo ""
echo "✅ Setup completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file with your Azure OpenAI credentials"
echo "2. Start PostgreSQL database (or use Docker Compose)"
echo "3. Run backend: uvicorn src.api.main:app --reload"
echo "4. Run frontend: cd frontend && npm start"
echo ""
echo "Or use Docker Compose:"
echo "docker-compose up -d"
echo ""
echo "🎉 Happy coding!"
