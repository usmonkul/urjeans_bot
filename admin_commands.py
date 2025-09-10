from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from telegram.constants import ParseMode
from datetime import datetime, timedelta

import config
from database import get_db_session, Group, Assignment, Report, NotificationLog
from utils import is_admin, get_today_date, validate_time_format, format_datetime, get_current_time

class AdminCommands:
    def __init__(self, bot_instance):
        self.bot = bot_instance

    async def list_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /list command - Show all assignments"""
        if not is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Only admins can view assignments.")
            return
        
        chat = update.effective_chat
        
        db = get_db_session()
        try:
            if chat.type == 'private':
                # Show all groups and assignments
                groups = db.query(Group).filter(Group.is_active == True).all()
                if not groups:
                    await update.message.reply_text("📋 Faol grouplar topilmadi.")
                    return
                
                list_text = "📋 **Barcha Groppalar Ustunlari**\n\n"
                
                for group in groups:
                    assignment = db.query(Assignment).filter(
                        Assignment.group_id == group.id,
                        Assignment.is_active == True
                    ).first()
                    
                    list_text += f"**{group.name}**\n"
                    if assignment:
                        list_text += f"   👤 Biriktirilgan: @{assignment.username}\n"
                        list_text += f"   📅 Vaqt: {assignment.assigned_at.strftime('%Y-%m-%d')}\n"
                    else:
                        list_text += f"   ⚠️ Biriktirilmagan\n"
                    list_text += "\n"
            else:
                # Show current group assignment
                group = db.query(Group).filter(Group.chat_id == str(chat.id)).first()
                if not group:
                    await update.message.reply_text("❌ Bu gruh ro'yxatga olingan emas.")
                    return
                
                assignment = db.query(Assignment).filter(
                    Assignment.group_id == group.id,
                    Assignment.is_active == True
                ).first()
                
                if assignment:
                    list_text = f"📋 **Joriy Biriktirilganlar**\n\n"
                    list_text += f"👤 **Biriktirilgan foydalanuvchi:** @{assignment.username}\n"
                    list_text += f"📅 **Biriktirilgan vaqt:** {assignment.assigned_at.strftime('%Y-%m-%d')}\n"
                    list_text += f"⏰ **Kunlik deadline:** {config.REPORT_DEADLINE_HOUR:02d}:{config.REPORT_DEADLINE_MINUTE:02d}"
                else:
                    list_text = "📋 **Joriy Biriktirilganlar**\n\n⚠️ Biriktirilmagan foydalanuvchi yo'q."
            
            await update.message.reply_text(list_text, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            await update.message.reply_text("❌ Biriktirilganlar topilishida xatolik yuz berdi.")
        finally:
            db.close()

    async def history_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """ /history buyruq - Hisobot tarixini ko'rish"""
        if not is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Faqat adminlar hisobot tarixini ko'rishi mumkin.")
            return
        
        # Parse days parameter
        days = 7  # default
        if context.args:
            try:
                days = int(context.args[0])
                if days < 1 or days > 30:
                    days = 7
            except ValueError:
                days = 7
        
        chat = update.effective_chat
        
        db = get_db_session()
        try:
            if chat.type == 'private':
                # Show history for all groups
                groups = db.query(Group).filter(Group.is_active == True).all()
                if not groups:
                    await update.message.reply_text("📊 Faol gruppalar topilmadi.")
                    return
                
                history_text = f"📊 **Hisobot Tarixi - So'nggi {days} kun**\n\n"
                
                for group in groups:
                    assignment = db.query(Assignment).filter(
                        Assignment.group_id == group.id,
                        Assignment.is_active == True
                    ).first()
                    
                    if not assignment:
                        continue
                    
                    # Get reports for the last N days
                    start_date = get_current_time().date() - timedelta(days=days-1)
                    reports = db.query(Report).filter(
                        Report.assignment_id == assignment.id,
                        Report.report_date >= start_date.strftime('%Y-%m-%d')
                    ).order_by(Report.report_date.desc()).all()
                    
                    history_text += f"**{group.name}** (@{assignment.username})\n"
                    
                    if reports:
                        for report in reports:
                            status_icon = "✅"
                            history_text += f"   {status_icon} {report.report_date} - {report.submitted_at.strftime('%H:%M')}\n"
                    else:
                        history_text += f"   ❌ So'nggi {days} kunda hisobotlar yo'q\n"
                    
                    history_text += "\n"
            else:
                # Show history for current group
                group = db.query(Group).filter(Group.chat_id == str(chat.id)).first()
                if not group:
                    await update.message.reply_text("❌ Bu gruh ro'yxatga olingan emas.")
                    return
                
                assignment = db.query(Assignment).filter(
                    Assignment.group_id == group.id,
                    Assignment.is_active == True
                ).first()
                
                if not assignment:
                    await update.message.reply_text("❌ Biriktirilgan foydalanuvchi yo'q.")
                    return
                
                # Get reports for the last N days
                start_date = datetime.now().date() - timedelta(days=days-1)
                reports = db.query(Report).filter(
                    Report.assignment_id == assignment.id,
                    Report.report_date >= start_date.strftime('%Y-%m-%d')
                ).order_by(Report.report_date.desc()).all()
                
                history_text = f"📊 **Hisobot Tarixi - So'nggi {days} kun**\n\n"
                history_text += f"👤 **Biriktirilgan foydalanuvchi:** @{assignment.username}\n\n"
                
                if reports:
                    for report in reports:
                        history_text += f"✅ **{report.report_date}** - {report.submitted_at.strftime('%H:%M')}\n"
                        if len(report.message_text) > 50:
                            preview = report.message_text[:50] + "..."
                        else:
                            preview = report.message_text
                        history_text += f"   _{preview}_\n\n"
                else:
                    history_text += f"❌ So'nggi {days} kunda hisobotlar topilmadi."
            
            await update.message.reply_text(history_text, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            await update.message.reply_text("❌ Hisobot tarixini topishda xatolik yuz berdi.")
        finally:
            db.close()

    async def settings_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """ /settings buyruq - Joriy sozlamalarni ko'rish"""
        if not is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Faqat adminlar sozlamalarni ko'rishi mumkin.")
            return
        
        # Escape special characters in database URL
        db_url_safe = config.DATABASE_URL.replace('_', '\\_')
        
        settings_text = f"""
⚙️ **Bot Sozlamalari**

**📊 Umumiy:**
• Bot nomi: {config.BOT_NAME}
• Versiya: {config.BOT_VERSION}
• Global Vaqt Zonasi: {config.TIMEZONE}

**⏰ Default Schedule:**
• Default Deadline: {config.REPORT_DEADLINE_HOUR:02d}:{config.REPORT_DEADLINE_MINUTE:02d}
• Eslatma: Deadline dan 1 soat oldin
• Unitilgan hisobotni tekshirish: Deadline dan 1 daqiqadan keyin

**👤 Admin:**
• Admin Foydalanuvchi ID: `{config.ADMIN_USER_ID}`

**💾 Database:**
• Database: `{db_url_safe}`

**📋 Flexible Deadlines:**
• Har bir gruh o'z deadlineini o'zgartirishi mumkin
• Groppalar uchun `/settime HH:MM [timezone]` ishlatish
• Groppalar uchun `/settimezone timezone` ishlatish
        """
        
        await update.message.reply_text(settings_text, parse_mode=ParseMode.MARKDOWN)

    async def settime_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /settime command - Set report deadline time for current group"""
        if not is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Faqat adminlar sozlamalarni o'zgartirishi mumkin.")
            return
        
        chat = update.effective_chat
        
        if chat.type == 'private':
            await update.message.reply_text("❌ Bu buyruq faqat guruh chatda ishlatilishi mumkin.")
            return
        
        if not context.args:
            # Show current group deadline
            db = get_db_session()
            try:
                group = db.query(Group).filter(Group.chat_id == str(chat.id)).first()
                if group:
                    await update.message.reply_text(
                        f"⏰ **Joriy Gruh Deadline**\n\n"
                        f"Vaqt: {group.deadline_hour:02d}:{group.deadline_minute:02d}\n"
                        f"Vaqt zonasi: {group.timezone}\n\n"
                        f"O'zgartirish: `/settime HH:MM [timezone]`\n"
                        f"Misol: `/settime 17:30 America/New_York`",
                        parse_mode=ParseMode.MARKDOWN
                    )
                else:
                    await update.message.reply_text("❌ Gruh topilmadi.")
            finally:
                db.close()
            return
        
        time_str = context.args[0]
        timezone_str = context.args[1] if len(context.args) > 1 else None
        
        valid, hour, minute = validate_time_format(time_str)
        
        if not valid:
            await update.message.reply_text("❌ Noto'g'ri vaqt formati. HH:MM (24-soat formati) ishlatishingiz kerak.")
            return
        
        # Validate timezone if provided
        if timezone_str:
            try:
                import pytz
                pytz.timezone(timezone_str)
            except:
                await update.message.reply_text(
                    f"❌ Noto'g'ri vaqt zonasi: {timezone_str}\n"
                    f"Misollar: UTC, America/New_York, Europe/London, Asia/Tokyo"
                )
                return
        
        db = get_db_session()
        try:
            group = db.query(Group).filter(Group.chat_id == str(chat.id)).first()
            if not group:
                await update.message.reply_text("❌ Gruh topilmadi.")
                return
            
            old_time = f"{group.deadline_hour:02d}:{group.deadline_minute:02d}"
            old_timezone = group.timezone
            
            # Update group deadline
            group.deadline_hour = hour
            group.deadline_minute = minute
            if timezone_str:
                group.timezone = timezone_str
            
            db.commit()
            
            await update.message.reply_text(
                f"✅ **Deadline muvaffaqiyatli o'zgartirildi**\n\n"
                f"📅 **Oldingi:** {old_time} ({old_timezone})\n"
                f"📅 **Yangi:** {hour:02d}:{minute:02d} ({group.timezone})\n\n"
                f"Jadval avtomatik ravishda yangilanadi.",
                parse_mode=ParseMode.MARKDOWN
            )
            
            # Restart scheduler to apply new deadline
            await self.bot.scheduler.restart_scheduler()
            
        except Exception as e:
            await update.message.reply_text("❌ Deadlineni o'zgartirishda xatolik yuz berdi.")
        finally:
            db.close()

    async def settimezone_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /settimezone command - Set timezone for current group"""
        if not is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Faqat adminlar sozlamalarni o'zgartirishi mumkin.")
            return
        
        chat = update.effective_chat
        
        if chat.type == 'private':
            await update.message.reply_text("❌ Bu buyruq faqat guruh chatda ishlatilishi mumkin.")
            return
        
        if not context.args:
            await update.message.reply_text(
                f"❌ Vaqt zonasini ko'rsating.\n\n"
                f"Examples:\n"
                f"• `/settimezone UTC`\n"
                f"• `/settimezone America/New_York`\n"
                f"• `/settimezone Europe/London`\n"
                f"• `/settimezone Asia/Tokyo`\n"
                f"• `/settimezone Australia/Sydney`",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        timezone_str = context.args[0]
        
        # Validate timezone
        try:
            import pytz
            pytz.timezone(timezone_str)
        except:
            await update.message.reply_text(
                f"❌ Invalid timezone: {timezone_str}\n\n"
                f"Common timezones:\n"
                f"• UTC\n"
                f"• America/New_York (Eastern Time)\n"
                f"• America/Chicago (Central Time)\n"
                f"• America/Denver (Mountain Time)\n"
                f"• America/Los_Angeles (Pacific Time)\n"
                f"• Europe/London\n"
                f"• Europe/Paris\n"
                f"• Asia/Tokyo\n"
                f"• Australia/Sydney"
            )
            return
        
        db = get_db_session()
        try:
            group = db.query(Group).filter(Group.chat_id == str(chat.id)).first()
            if not group:
                await update.message.reply_text("❌ Gruh topilmadi.")
                return
            
            old_timezone = group.timezone
            group.timezone = timezone_str
            db.commit()
            
            await update.message.reply_text(
                f"✅ **Vaqt zonasini o'zgartirish muvaffaqiyatli amalga oshirildi**\n\n"
                f"🌍 **Oldingi:** {old_timezone}\n"
                f"🌍 **Yangi:** {timezone_str}\n\n"
                f"⏰ Joriy deadline: {group.deadline_hour:02d}:{group.deadline_minute:02d} ({timezone_str})\n\n"
                f"Rejalashtiruvchi avtomatik ravishda yangilanadi.",
                parse_mode=ParseMode.MARKDOWN
            )
            
            # Restart scheduler to apply new timezone
            await self.bot.scheduler.restart_scheduler()
            
        except Exception as e:
            await update.message.reply_text("❌ Vaqt zonasini o'zgartirishda xatolik yuz berdi.")
        finally:
            db.close()

    async def groups_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /groups command - List all groups (admin only, private chat)"""
        if not is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Faqat adminlar gruppalar ro'yxatini ko'rishi mumkin.")
            return
        
        if update.effective_chat.type != 'private':
            await update.message.reply_text("❌ Bu buyruq faqat maxsus chatda ishlatilishi mumkin.")
            return
        
        db = get_db_session()
        try:
            groups = db.query(Group).filter(Group.is_active == True).all()
            
            if not groups:
                await update.message.reply_text("📋 Ro'yxatga olingan grouplar topilmadi.")
                return
            
            groups_text = "📋 **Ro'yxatga olingan Groppalar**\n\n"
            
            for group in groups:
                assignment = db.query(Assignment).filter(
                    Assignment.group_id == group.id,
                    Assignment.is_active == True
                ).first()
                
                groups_text += f"**{group.name}**\n"
                groups_text += f"   🆔 ID: `{group.chat_id}`\n"
                groups_text += f"   📅 Qo'shilgan: {group.created_at.strftime('%Y-%m-%d')}\n"
                groups_text += f"   ⏰ Deadline: {group.deadline_hour:02d}:{group.deadline_minute:02d} ({group.timezone})\n"
                
                if assignment:
                    groups_text += f"   👤 Biriktirilgan: @{assignment.username}\n"
                    
                    # Check today's report
                    today = get_today_date()
                    report = db.query(Report).filter(
                        Report.assignment_id == assignment.id,
                        Report.report_date == today
                    ).first()
                    
                    if report:
                        groups_text += f"   ✅ Bugunning hisoboti: Yuborilgan\n"
                    else:
                        groups_text += f"   ❌ Bugunning hisoboti: Unitilgan\n"
                else:
                    groups_text += f"   ⚠️ Biriktirilmagan\n"
                
                groups_text += "\n"
            
            await update.message.reply_text(groups_text, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            await update.message.reply_text("❌ Groppalar topilishida xatolik yuz berdi.")
        finally:
            db.close()

    def get_handlers(self):
        """Barcha admin buyruqlarini olish"""
        return [
            CommandHandler("list", self.list_command),
            CommandHandler("history", self.history_command),
            CommandHandler("settings", self.settings_command),
            CommandHandler("settime", self.settime_command),
            CommandHandler("settimezone", self.settimezone_command),
            CommandHandler("groups", self.groups_command),
        ]
