#!/bin/bash

# 🎨 Operational ERP - Frontend Dashboard Setup Script
# Quick setup for Phase 4 Dashboard

echo "🎨 Setting up Operational ERP Dashboard..."
echo ""

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ first."
    exit 1
fi

echo "✅ Node.js found: $(node --version)"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
npm install

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cat > .env << EOF
# Backend API URL
VITE_API_URL=http://localhost:8000/api

# Environment
NODE_ENV=development
EOF
    echo "✅ .env file created"
else
    echo "✅ .env file already exists"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📋 Next steps:"
echo "   1. Make sure Django backend is running on http://localhost:8000"
echo "   2. Run: npm run dev"
echo "   3. Open: http://localhost:3001"
echo "   4. Demo Login:"
echo "      - CEO: admin / admin123"
echo "      - Operations: production / production123"
echo "      - Store: store / store123"
echo ""
echo "🚀 Ready to launch!"
