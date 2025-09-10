# 🕐 Flexible Report Deadlines - Quick Reference

## ✨ New Features

Your bot now supports **flexible report deadlines** for each group!

### 🎯 What's New
- ✅ **Per-Group Deadlines**: Each group can have its own report time
- ✅ **Timezone Support**: Full timezone support for international teams  
- ✅ **Real-time Updates**: Change deadlines instantly without restart
- ✅ **Smart Scheduling**: Automatic reminders and checks per group
- ✅ **Backward Compatible**: Existing setups continue working

## 🚀 Quick Commands

### Set Group Deadline
```bash
/settime 17:30                    # Set to 5:30 PM (current timezone)
/settime 09:00 America/New_York   # Set to 9 AM Eastern Time
/settime                          # View current deadline
```

### Change Group Timezone
```bash
/settimezone Asia/Tashkent      # Uzbekistan (default)
/settimezone Europe/London
/settimezone Asia/Tokyo
/settimezone America/Los_Angeles
```

### View Settings
```bash
/settings          # View global bot settings
/status           # View group-specific status and deadline
```

## 🌍 Example Setups

### Global Company
```bash
# US Marketing Team
/settime 17:00 America/New_York

# UK Development Team  
/settime 18:00 Europe/London

# Japan Support Team
/settime 09:00 Asia/Tokyo
```

### Different Work Schedules
```bash
# Early shift
/settime 08:00

# Standard shift
/settime 17:00  

# Night shift
/settime 06:00
```

## 🔧 Technical Details

### Database Migration
- ✅ **Automatic**: Runs when you start the bot
- ✅ **Safe**: Preserves all existing data
- ✅ **Default Values**: Uses config settings for existing groups

### Scheduling
- **Reminders**: Sent 1 hour before each group's deadline
- **Checks**: Run 30 minutes after each group's deadline  
- **Timezone-aware**: All times calculated in group's timezone
- **Independent**: Each group has its own schedule

### Commands Summary
| Command | Purpose | Example |
|---------|---------|---------|
| `/settime HH:MM [timezone]` | Set group deadline | `/settime 17:30 UTC` |
| `/settimezone timezone` | Change group timezone | `/settimezone Europe/Paris` |
| `/settime` | View current deadline | Shows current settings |
| `/status` | Group report status | Shows deadline and status |
| `/settings` | Global bot settings | Admin-only, all settings |

## 🎉 Ready to Use!

1. **Start your bot** (migration happens automatically)
2. **In each group**, use `/settime HH:MM [timezone]`
3. **Workers submit reports** before their group's deadline
4. **Notifications sent** according to each group's schedule

Your bot now provides complete deadline flexibility! 🚀
