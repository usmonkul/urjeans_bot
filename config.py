import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Configuration
BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_USER_ID = int(os.getenv('ADMIN_USER_ID', 0))

# Database Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///reports_bot.db')

# Timezone Configuration
TIMEZONE = os.getenv('TIMEZONE', 'Asia/Tashkent')

# Report deadline time
REPORT_DEADLINE_HOUR = int(os.getenv('REPORT_DEADLINE_HOUR', 18))
REPORT_DEADLINE_MINUTE = int(os.getenv('REPORT_DEADLINE_MINUTE', 0))

# Bot settings
BOT_NAME = "Reports Manager Bot"
BOT_VERSION = "1.0.0"
