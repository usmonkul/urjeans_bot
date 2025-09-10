#!/bin/bash

# Professional Telegram Reports Bot - Deployment Script
# This script sets up and runs the bot in production

set -e  # Exit on any error

echo "🚀 Starting Reports Bot Deployment..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo "Please create a .env file with the following variables:"
    echo "BOT_TOKEN=your_bot_token_here"
    echo "ADMIN_USER_ID=your_admin_user_id_here"
    echo "TIMEZONE=Asia/Tashkent"
    echo "REPORT_DEADLINE_HOUR=18"
    echo "REPORT_DEADLINE_MINUTE=0"
    exit 1
fi

# Create database tables
echo "🗄️  Setting up database..."
python -c "from database import create_tables; create_tables(); print('Database tables created successfully')"

# Start the bot
echo "🤖 Starting Reports Bot..."
echo "Press Ctrl+C to stop the bot"
python main.py
