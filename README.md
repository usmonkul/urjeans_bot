# Professional Telegram Reports Bot

A professional Telegram bot for managing daily work reports with flexible deadlines, timezone support, and automated notifications.

## ✨ Features

- **Hashtag-based Reports**: Only messages with `#hisobot` are recognized as reports
- **Flexible Deadlines**: Per-group deadline configuration with timezone support
- **Automated Notifications**: 
  - Reminders 1 hour before deadline
  - Missed report alerts 1 minute after deadline
- **Admin Management**: Easy user assignment and status monitoring
- **Multi-language Support**: Uzbek and English interfaces
- **Production Ready**: Clean, organized code with proper error handling

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Clone or download the bot files
cd urjeans_bot

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Bot
Create a `.env` file with your bot configuration:
```env
BOT_TOKEN=your_bot_token_from_botfather
ADMIN_USER_ID=your_telegram_user_id
TIMEZONE=Asia/Tashkent
REPORT_DEADLINE_HOUR=18
REPORT_DEADLINE_MINUTE=0
```

### 3. Deploy
```bash
# Use the deployment script
./deploy.sh

# Or run manually
python main.py
```

## 📋 Usage

### Admin Commands
- `/assign @username` - Assign user to send daily reports
- `/unassign @username` - Remove user assignment
- `/status` - View current report status
- `/settime HH:MM` - Set group deadline
- `/settimezone timezone` - Set group timezone

### User Workflow
1. Admin assigns user with `/assign @username`
2. User sends daily report with `#hisobot` hashtag
3. Bot automatically tracks and notifies about missed reports

## 🔧 Configuration

### Environment Variables
| Variable | Description | Default |
|----------|-------------|---------|
| `BOT_TOKEN` | Telegram bot token | Required |
| `ADMIN_USER_ID` | Admin's Telegram user ID | Required |
| `TIMEZONE` | Default timezone | `Asia/Tashkent` |
| `REPORT_DEADLINE_HOUR` | Default deadline hour | `18` |
| `REPORT_DEADLINE_MINUTE` | Default deadline minute | `0` |

### Supported Timezones
- `Asia/Tashkent` (Uzbekistan)
- `UTC`
- `America/New_York`
- `Europe/London`
- `Asia/Tokyo`
- And many more...

## 📁 Project Structure

```
urjeans_bot/
├── main.py              # Application entry point
├── bot.py               # Main bot logic and handlers
├── scheduler.py         # Report scheduling system
├── admin_commands.py    # Admin command handlers
├── database.py          # Database models and setup
├── utils.py             # Utility functions
├── config.py            # Configuration management
├── requirements.txt     # Python dependencies
├── deploy.sh           # Deployment script
└── README.md           # This file
```

## 🗄️ Database

The bot uses SQLite by default with the following tables:
- **Groups**: Store group information and settings
- **Assignments**: Track user assignments to groups
- **Reports**: Store submitted reports with timestamps
- **NotificationLog**: Track sent notifications

## 🔒 Security

- Bot token stored in environment variables
- Admin-only commands protected
- Input validation and sanitization
- Proper error handling and logging

## 🚨 Troubleshooting

### Common Issues
1. **Bot not responding**: Check bot token and admin permissions
2. **Notifications not sent**: Verify timezone settings and admin user ID
3. **Database errors**: Check file permissions and database URL

### Logs
The bot logs important events. Check console output for:
- Group registrations
- Report submissions
- Notification deliveries
- Error messages

## 📞 Support

For issues or questions, check the logs first and ensure all environment variables are properly set.

---

**Version**: 1.0.0  
**License**: MIT  
**Author**: Professional Reports Bot