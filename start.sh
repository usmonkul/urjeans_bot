#!/bin/bash

# Professional Telegram Reports Bot Startup Script

echo "🤖 Starting Professional Telegram Reports Bot..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "📝 Please create a .env file with your bot configuration."
    echo "💡 Copy .env.sample to .env and fill in your bot token and admin user ID."
    exit 1
fi

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "🔄 Activating virtual environment..."
    source venv/bin/activate
fi

# Check if requirements are installed
echo "📦 Checking dependencies..."
pip install -r requirements.txt

# Run database migration
echo "🗄️  Checking database..."
python migrate_database.py

# Start the bot
echo "🚀 Starting bot..."
python main.py
