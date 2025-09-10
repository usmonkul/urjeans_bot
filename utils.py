from datetime import datetime
import pytz
import config

def is_admin(user_id: int) -> bool:
    """Check if user is an admin"""
    return user_id == config.ADMIN_USER_ID

def get_today_date() -> str:
    """Get today's date in YYYY-MM-DD format"""
    tz = pytz.timezone(config.TIMEZONE)
    return datetime.now(tz).strftime('%Y-%m-%d')

def get_current_time():
    """Get current time in configured timezone"""
    tz = pytz.timezone(config.TIMEZONE)
    return datetime.now(tz)

def format_user_mention(username: str, full_name: str = None) -> str:
    """Format user mention for display"""
    if full_name:
        return f"@{username} ({full_name})"
    return f"@{username}"

def parse_username(text: str) -> str:
    """Extract username from text (removes @)"""
    return text.replace('@', '').strip()

def format_datetime(dt: datetime) -> str:
    """Format datetime for display"""
    return dt.strftime('%Y-%m-%d %H:%M:%S')

def validate_time_format(time_str: str) -> tuple[bool, int, int]:
    """Validate time format HH:MM and return hour, minute"""
    try:
        parts = time_str.split(':')
        if len(parts) != 2:
            return False, 0, 0
        
        hour = int(parts[0])
        minute = int(parts[1])
        
        if 0 <= hour <= 23 and 0 <= minute <= 59:
            return True, hour, minute
        
        return False, 0, 0
    except (ValueError, IndexError):
        return False, 0, 0
