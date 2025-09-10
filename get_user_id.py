#!/usr/bin/env python3
"""
Simple script to get your Telegram User ID
Run this after setting up your bot token
"""

import asyncio
from telegram import Bot
from telegram.ext import Application, MessageHandler, filters

# Your bot token here (temporarily)
BOT_TOKEN = "your_bot_token_here"

async def get_user_id():
    """Get user ID by sending a message to your bot"""
    
    print("🤖 User ID Finder")
    print("================")
    print("1. Replace BOT_TOKEN in this script with your actual bot token")
    print("2. Run this script")
    print("3. Send ANY message to your bot in Telegram")
    print("4. Your user ID will be displayed here")
    print("5. Copy the user ID to your .env file")
    print("\nWaiting for messages...\n")
    
    if BOT_TOKEN == "your_bot_token_here":
        print("❌ Please set your BOT_TOKEN in this script first!")
        return
    
    async def handle_message(update, context):
        user = update.effective_user
        chat = update.effective_chat
        
        print(f"✅ Message received!")
        print(f"👤 User ID: {user.id}")
        print(f"📝 Username: @{user.username}")
        print(f"🏷️ Full Name: {user.first_name} {user.last_name or ''}")
        print(f"💬 Chat Type: {chat.type}")
        
        if chat.type == 'private':
            await update.message.reply_text(f"Your User ID is: `{user.id}`")
        
        print(f"\n🎯 Add this to your .env file:")
        print(f"ADMIN_USER_ID={user.id}")
        print("\nPress Ctrl+C to stop the script.")
    
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.ALL, handle_message))
    
    try:
        await app.initialize()
        await app.start()
        await app.updater.start_polling()
        await asyncio.Future()  # Run forever
    except KeyboardInterrupt:
        print("\n👋 Script stopped.")
    finally:
        await app.stop()

if __name__ == "__main__":
    asyncio.run(get_user_id())
