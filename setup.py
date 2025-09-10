#!/usr/bin/env python3
"""
Setup script for Professional Telegram Reports Bot
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during {description}")
        print(f"Command: {command}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version {sys.version.split()[0]} is compatible")
    return True

def setup_bot():
    """Setup the bot environment"""
    print("🤖 Professional Telegram Reports Bot Setup\n")
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Create virtual environment (optional but recommended)
    create_venv = input("📦 Create virtual environment? (recommended) [Y/n]: ").strip().lower()
    if create_venv in ['', 'y', 'yes']:
        if not run_command("python3 -m venv venv", "Creating virtual environment"):
            return False
        
        # Determine activation command based on OS
        if os.name == 'nt':  # Windows
            activate_cmd = "venv\\Scripts\\activate"
            pip_cmd = "venv\\Scripts\\pip"
        else:  # Unix/Linux/macOS
            activate_cmd = "source venv/bin/activate"
            pip_cmd = "venv/bin/pip"
        
        print(f"💡 To activate virtual environment, run: {activate_cmd}")
        
        # Install requirements in virtual environment
        if not run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies in virtual environment"):
            return False
    else:
        # Install requirements globally
        if not run_command("pip install -r requirements.txt", "Installing dependencies"):
            return False
    
    # Check if .env file exists
    if os.path.exists('.env'):
        print("✅ .env file already exists")
    else:
        print("📝 .env file not found")
        create_env = input("Create .env file from sample? [Y/n]: ").strip().lower()
        if create_env in ['', 'y', 'yes']:
            try:
                # Create .env from sample if available, otherwise create basic template
                env_content = """# Telegram Bot Configuration
                BOT_TOKEN=your_bot_token_here
                ADMIN_USER_ID=your_admin_telegram_user_id

                # Optional Configuration
                DATABASE_URL=sqlite:///reports_bot.db
                TIMEZONE=UTC
                REPORT_DEADLINE_HOUR=18
                REPORT_DEADLINE_MINU99TE=0
                """
                with open('.env', 'w') as f:
                    f.write(env_content)
                print("✅ Created .env file with template")
                print("⚠️  Please edit .env file with your bot token and admin user ID")
            except Exception as e:
                print(f"❌ Error creating .env file: {e}")
                return False
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Edit .env file with your bot token and admin user ID")
    print("2. Get bot token from @BotFather on Telegram")
    print("3. Get your user ID from @userinfobot on Telegram")
    print("4. Run: python main.py")
    print("\n📖 For detailed instructions, see README.md")
    
    return True

if __name__ == "__main__":
    try:
        success = setup_bot()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error during setup: {e}")
        sys.exit(1)
