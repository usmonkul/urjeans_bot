import logging
import asyncio
from datetime import datetime, timedelta
from typing import Optional

from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ParseMode

import config
from database import create_tables, get_db_session, Group, Assignment, Report, NotificationLog
from scheduler import ReportScheduler
from utils import is_admin, get_today_date, format_user_mention, get_current_time
from admin_commands import AdminCommands

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class ReportsBot:
    def __init__(self):
        self.application = None
        self.scheduler = ReportScheduler(self)
        self.admin_commands = AdminCommands(self)
        
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user = update.effective_user
        chat = update.effective_chat
        
        if chat.type == 'private':
            welcome_message = f"""
🤖 **{config.BOT_NAME}** v{config.BOT_VERSION}

Assalomu alaykum {user.first_name}! Men professional hisobot botiman..

**Admin Buyruqlari:**
• `/assign @username` - Foydalanuvchini hisobot yuborish uchun biriktirish
• `/unassign @username` - Foydalanuvchini biriktirishdan olib tashlash
• `/status` - Joriy biriktirilganlar va hisobot statusini ko'rish
• `/settings` - Bot sozlamalarini sozlash

**Ishchilar uchun:**
• #hisobot hashtag bilan hisobotingizni yuboring
• Hisobotlar {config.REPORT_DEADLINE_HOUR:02d}:{config.REPORT_DEADLINE_MINUTE:02d} dan oldin yuborilishi kerak

Ishga tushurish uchun guruhga qo'shing va meni admin qiling, boshlang!
            """
        else:
            # This is a group chat
            db = get_db_session()
            try:
                # Register or update group
                group = db.query(Group).filter(Group.chat_id == str(chat.id)).first()
                if not group:
                    group = Group(
                        chat_id=str(chat.id),
                        name=chat.title or f"Group {chat.id}",
                        deadline_hour=config.REPORT_DEADLINE_HOUR,
                        deadline_minute=config.REPORT_DEADLINE_MINUTE,
                        timezone=config.TIMEZONE
                    )
                    db.add(group)
                    db.commit()
                    logger.info(f"Ro'yxatga olingan yangi guruh: {group.name} ({group.chat_id})")
                    
                    # Setup scheduler jobs for the new group
                    await self.scheduler.setup_group_jobs(group)
                
                welcome_message = f"""
🤖 **{config.BOT_NAME}** bu guruhda faol!

Adminlar `/assign @username` buyrug'i bilan hisobot yuborish uchun foydalanuvchilar biriktirishi mumkin.
Hisobotlar {group.deadline_hour:02d}:{group.deadline_minute:02d} ({group.timezone}) dan oldin yuborilishi kerak.
Hisobotlar #hisobot hashtag bilan yuborilishi kerak.

`/help` buyrug'i bilan mavjud buyruqlar ko'rishingiz mumkin.
`/settime HH:MM` buyrug'i bilan bu guruh uchun deadline ni o'zgartirishingiz mumkin.
                """
            finally:
                db.close()
        
        await update.message.reply_text(welcome_message, parse_mode=ParseMode.MARKDOWN)

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        user = update.effective_user
        chat = update.effective_chat
        
        if is_admin(user.id):
            help_text = """
🔧 **Admin Buyruqlari:**

**Biriktirish Boshqaruvi:**
• `/assign @username` - Foydalanuvchini kunlik hisobot yuborish uchun biriktirish
• `/unassign @username` - Foydalanuvchini biriktirishdan olib tashlash
• `/list` - Barcha joriy biriktirilganlarni ko'rsatish

**Status va Monitoring:**
• `/status` - Bugungi hisobot statusini ko'rish
• `/history [kunlar]` - Hisobot tarixini ko'rish (standart: 7 kun)

**Deadline Sozlamalari:**
• `/settime HH:MM [timezone]` - Joriy guruh uchun kunlik hisobot deadline ni belgilash
• `/settimezone timezone` - Guruh uchun timezone ni belgilash
• `/settime` - Joriy guruh deadline ni ko'rish

**Umumiy Sozlamalar:**
• `/settings` - Joriy sozlamalarni ko'rish
• `/groups` - Barcha ro'yxatdan o'tgan guruhlarni ko'rsatish (shaxsiy chatda)
            """
        else:
            help_text = """
📋 **Qanday Foydalanish:**

**Biriktirilgan Ishchilar uchun:**
• Kunlik hisobotingizni #hisobot hashtag bilan bu guruhga yuboring
• Hisobotlar kunlik deadline dan oldin yuborilishi kerak
• Ish jarayoningiz haqida muhim ma'lumotlarni qo'shing

**Umumiy:**
• `/status` - Kutilayotgan hisobotlaringizni tekshiring
• Biriktirishni o'zgartirish kerak bo'lsa admin bilan bog'laning

**Hisobot Format Maslahatlari:**
• Aniq va qisqa bo'ling
• Bajarilgan vazifalarni qo'shing
• To'sqinliklar yoki muammolarni eslatib o'ting
• Professional bo'ling
• Hisobot xabaringizda har doim #hisobot hashtag ni qo'shing
            """
        
        await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)

    async def assign_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /assign command - Admin only"""
        if not is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Faqat adminlar hisobot vazifalarini biriktirishi mumkin.")
            return
        
        if update.effective_chat.type == 'private':
            await update.message.reply_text("❌ Bu buyruq guruh chatida ishlatilishi kerak.")
            return
        
        if not context.args:
            await update.message.reply_text("❌ Iltimos, foydalanuvchi nomini ko'rsating: `/assign @username`", parse_mode=ParseMode.MARKDOWN)
            return
        
        username = context.args[0].replace('@', '')
        chat = update.effective_chat
        admin_user = update.effective_user
        
        db = get_db_session()
        try:
            # Get or create group
            group = db.query(Group).filter(Group.chat_id == str(chat.id)).first()
            if not group:
                group = Group(
                    chat_id=str(chat.id),
                    name=chat.title or f"Group {chat.id}"
                )
                db.add(group)
                db.commit()
            
            # Check if user is already assigned
            existing_assignment = db.query(Assignment).filter(
                Assignment.group_id == group.id,
                Assignment.username == username,
                Assignment.is_active == True
            ).first()
            
            if existing_assignment:
                await update.message.reply_text(f"❌ @{username} allaqachon kunlik hisobot yuborish uchun biriktirilgan.")
                return
            
            # Deactivate any previous assignments for this group
            db.query(Assignment).filter(
                Assignment.group_id == group.id,
                Assignment.is_active == True
            ).update({'is_active': False})
            
            # Create new assignment
            assignment = Assignment(
                group_id=group.id,
                user_id="",  # Will be updated when user sends first message
                username=username,
                full_name="",
                assigned_by=str(admin_user.id)
            )
            db.add(assignment)
            db.commit()
            
            await update.message.reply_text(
                f"✅ @{username} kunlik hisobot yuborish uchun biriktirildi.\n"
                f"Hisobotlar kunlik {config.REPORT_DEADLINE_HOUR:02d}:{config.REPORT_DEADLINE_MINUTE:02d} dan oldin yuborilishi kerak.\n"
                f"Hisobotlar #hisobot hashtag bilan yuborilishi kerak.",
                parse_mode=ParseMode.MARKDOWN
            )
            logger.info(f"User @{username} assigned to group {group.name} by admin {admin_user.id}")
            
        except Exception as e:
            logger.error(f"Error in assign_command: {e}")
            await update.message.reply_text("❌ Biriktirishni qayta ishlashda xatolik yuz berdi.")
        finally:
            db.close()

    async def unassign_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /unassign command - Admin only"""
        if not is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Faqat adminlar biriktirishlarni boshqarishi mumkin.")
            return
        
        if update.effective_chat.type == 'private':
            await update.message.reply_text("❌ Bu buyruq guruh chatida ishlatilishi kerak.")
            return
        
        if not context.args:
            await update.message.reply_text("❌ Iltimos, foydalanuvchi nomini ko'rsating: `/unassign @username`", parse_mode=ParseMode.MARKDOWN)
            return
        
        username = context.args[0].replace('@', '')
        chat = update.effective_chat
        
        db = get_db_session()
        try:
            group = db.query(Group).filter(Group.chat_id == str(chat.id)).first()
            if not group:
                await update.message.reply_text("❌ Bu guruh ro'yxatdan o'tmagan.")
                return
            
            assignment = db.query(Assignment).filter(
                Assignment.group_id == group.id,
                Assignment.username == username,
                Assignment.is_active == True
            ).first()
            
            if not assignment:
                await update.message.reply_text(f"❌ @{username} hozircha biriktirilmagan.")
                return
            
            assignment.is_active = False
            db.commit()
            
            await update.message.reply_text(f"✅ @{username} kunlik hisobotlardan olib tashlandi.")
            logger.info(f"User @{username} unassigned from group {group.name}")
            
        except Exception as e:
            logger.error(f"Error in unassign_command: {e}")
            await update.message.reply_text("❌ Olib tashlashni qayta ishlashda xatolik yuz berdi.")
        finally:
            db.close()

    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command"""
        chat = update.effective_chat
        user = update.effective_user
        
        if chat.type == 'private' and not is_admin(user.id):
            await update.message.reply_text("❌ Bu buyruq faqat adminlar uchun shaxsiy chatda mavjud.")
            return
        
        db = get_db_session()
        try:
            if chat.type == 'private':
                # Admin viewing all groups
                groups = db.query(Group).filter(Group.is_active == True).all()
                if not groups:
                    await update.message.reply_text("📊 Faol guruhlar topilmadi.")
                    return
                
                status_text = "📊 **Kunlik Hisobot Statusi - Barcha Guruhlar**\n\n"
                today = get_today_date()
                
                for group in groups:
                    assignment = db.query(Assignment).filter(
                        Assignment.group_id == group.id,
                        Assignment.is_active == True
                    ).first()
                    
                    if assignment:
                        report = db.query(Report).filter(
                            Report.assignment_id == assignment.id,
                            Report.report_date == today
                        ).first()
                        
                        status_icon = "✅" if report else "❌"
                        status_text += f"{status_icon} **{group.name}**\n"
                        status_text += f"   Biriktirilgan: @{assignment.username}\n"
                        if report:
                            status_text += f"   Hisobot {report.submitted_at.strftime('%H:%M')} da yuborilgan\n"
                        else:
                            status_text += f"   Bugun hisobot yuborilmagan\n"
                        status_text += "\n"
                    else:
                        status_text += f"⚠️ **{group.name}**\n   Hech kim biriktirilmagan\n\n"
            else:
                # Group-specific status
                group = db.query(Group).filter(Group.chat_id == str(chat.id)).first()
                if not group:
                    await update.message.reply_text("❌ Bu guruh ro'yxatdan o'tmagan.")
                    return
                
                assignment = db.query(Assignment).filter(
                    Assignment.group_id == group.id,
                    Assignment.is_active == True
                ).first()
                
                if not assignment:
                    status_text = "📊 **Hisobot Statusi**\n\n⚠️ Hozircha hech kim kunlik hisobot yuborish uchun biriktirilmagan."
                else:
                    today = get_today_date()
                    report = db.query(Report).filter(
                        Report.assignment_id == assignment.id,
                        Report.report_date == today
                    ).first()
                    
                    if report:
                        status_text = f"📊 **Hisobot Statusi**\n\n✅ Bugungi hisobot @{assignment.username} tomonidan yuborilgan\n"
                        status_text += f"⏰ Yuborilgan vaqt: {report.submitted_at.strftime('%H:%M')}"
                    else:
                        status_text = f"📊 **Hisobot Statusi**\n\n❌ Bugungi hisobot hali yuborilmagan\n"
                        status_text += f"👤 Biriktirilgan: @{assignment.username}\n"
                        status_text += f"⏰ Deadline: {group.deadline_hour:02d}:{group.deadline_minute:02d} ({group.timezone})"
            
            await update.message.reply_text(status_text, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            logger.error(f"Error in status_command: {e}")
            await update.message.reply_text("❌ Statusni olishda xatolik yuz berdi.")
        finally:
            db.close()

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle regular messages (potential reports)"""
        chat = update.effective_chat
        user = update.effective_user
        message = update.message
        
        # Only process group messages
        if chat.type == 'private':
            return
        
        # Skip messages from bots
        if user.is_bot:
            return
        
        # Only process messages that contain #hisobot hashtag
        if not message.text or '#hisobot' not in message.text.lower():
            return
        
        db = get_db_session()
        try:
            group = db.query(Group).filter(Group.chat_id == str(chat.id)).first()
            if not group:
                return
            
            # Check if this user is assigned to send reports
            assignment = db.query(Assignment).filter(
                Assignment.group_id == group.id,
                Assignment.is_active == True
            ).first()
            
            if not assignment:
                return
            
            # Update assignment with user ID and full name if not set
            if not assignment.user_id:
                assignment.user_id = str(user.id)
                assignment.full_name = f"{user.first_name} {user.last_name or ''}".strip()
                db.commit()
            
            # Check if this message is from the assigned user
            if assignment.user_id != str(user.id) and assignment.username != user.username:
                return
            
            # Check if report for today already exists
            today = get_today_date()
            existing_report = db.query(Report).filter(
                Report.assignment_id == assignment.id,
                Report.report_date == today
            ).first()
            
            if existing_report:
                # Update existing report
                existing_report.message_text = message.text or ""
                existing_report.submitted_at = get_current_time()
                existing_report.message_id = str(message.message_id)
                db.commit()
                
                await message.reply_text("✅ Kunlik hisobotingiz yangilandi.")
                logger.info(f"Report updated by {user.username} in group {group.name}")
            else:
                # Create new report
                report = Report(
                    group_id=group.id,
                    assignment_id=assignment.id,
                    report_date=today,
                    message_text=message.text or "",
                    message_id=str(message.message_id)
                )
                db.add(report)
                db.commit()
                
                await message.reply_text("✅ Kunlik hisobot muvaffaqiyatli yuborildi!")
                logger.info(f"Report submitted by {user.username} in group {group.name}")
            
        except Exception as e:
            logger.error(f"Error in handle_message: {e}")
        finally:
            db.close()

    async def send_notification(self, group_id: int, assignment_id: int, notification_type: str):
        """Send notification to group and admin"""
        db = get_db_session()
        try:
            group = db.query(Group).filter(Group.id == group_id).first()
            assignment = db.query(Assignment).filter(Assignment.id == assignment_id).first()
            
            if not group or not assignment:
                return
            
            if notification_type == "missed":
                message = f"⚠️ **Kunlik Hisobot Yo'q**\n\n@{assignment.username} bugungi hisobotni yubormagan.\n\nIltimos, hisobotingizni tez orada yuboring."
            else:
                message = f"🔔 **Hisobot Eslatkichi**\n\n@{assignment.username}, kunlik hisobotingizni {config.REPORT_DEADLINE_HOUR:02d}:{config.REPORT_DEADLINE_MINUTE:02d} dan oldin yuborishni unutmang."
            
            # Send to group
            try:
                await self.application.bot.send_message(
                    chat_id=group.chat_id,
                    text=message,
                    parse_mode=ParseMode.MARKDOWN
                )
            except Exception as e:
                logger.error(f"Failed to send notification to group {group.chat_id}: {e}")
            
            # Send to admin
            if config.ADMIN_USER_ID:
                admin_message = f"🚨 **Admin Bildirishnomasi**\n\nGuruh: {group.name}\nFoydalanuvchi: @{assignment.username}\nMuammo: {notification_type.title()} hisobot\nVaqt: {get_current_time().strftime('%Y-%m-%d %H:%M')}"
                try:
                    await self.application.bot.send_message(
                        chat_id=config.ADMIN_USER_ID,
                        text=admin_message,
                        parse_mode=ParseMode.MARKDOWN
                    )
                except Exception as e:
                    logger.error(f"Failed to send notification to admin: {e}")
            
            # Log notification
            log_entry = NotificationLog(
                group_id=group_id,
                assignment_id=assignment_id,
                report_date=get_today_date(),
                notification_type=notification_type
            )
            db.add(log_entry)
            db.commit()
            
        except Exception as e:
            logger.error(f"Error in send_notification: {e}")
        finally:
            db.close()

    def setup_handlers(self):
        """Setup command and message handlers"""
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("assign", self.assign_command))
        self.application.add_handler(CommandHandler("unassign", self.unassign_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        
        # Add admin command handlers
        for handler in self.admin_commands.get_handlers():
            self.application.add_handler(handler)
        
        # Handle all text messages for report detection
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

    async def run(self):
        """Start the bot"""
        if not config.BOT_TOKEN:
            logger.error("BOT_TOKEN not found in environment variables")
            return
        
        # Create database tables
        create_tables()
        
        # Create application
        self.application = Application.builder().token(config.BOT_TOKEN).build()
        
        # Setup handlers
        self.setup_handlers()
        
        # Start scheduler
        await self.scheduler.start()
        
        logger.info(f"Starting {config.BOT_NAME} v{config.BOT_VERSION}")
        
        # Start the bot
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        
        try:
            await asyncio.Future()  # Run forever
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        finally:
            await self.scheduler.stop()
            await self.application.stop()

if __name__ == "__main__":
    bot = ReportsBot()
    asyncio.run(bot.run())
