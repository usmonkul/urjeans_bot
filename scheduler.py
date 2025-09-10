import asyncio
import logging
from datetime import datetime, time
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

import config
from database import get_db_session, Group, Assignment, Report
from utils import get_today_date

logger = logging.getLogger(__name__)

class ReportScheduler:
    def __init__(self, bot_instance):
        self.bot = bot_instance
        self.scheduler = AsyncIOScheduler()
        
    async def start(self):
        """Start the scheduler and set up jobs for all groups"""
        await self.setup_jobs()
        self.scheduler.start()
        logger.info("Flexible scheduler started")

    async def stop(self):
        """Stop the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Scheduler stopped")

    async def restart_scheduler(self):
        """Restart scheduler with updated jobs"""
        logger.info("Restarting scheduler with updated deadlines...")
        
        # Remove all existing jobs
        self.scheduler.remove_all_jobs()
        
        # Setup new jobs
        await self.setup_jobs()
        
        logger.info("Scheduler restarted successfully")

    async def setup_jobs(self):
        """Setup reminder and check jobs for all active groups"""
        db = get_db_session()
        try:
            groups = db.query(Group).filter(Group.is_active == True).all()
            
            for group in groups:
                await self.setup_group_jobs(group)
            
            logger.info(f"Setup jobs for {len(groups)} groups")
        finally:
            db.close()

    async def setup_group_jobs(self, group):
        """Setup jobs for a specific group"""
        try:
            group_tz = pytz.timezone(group.timezone)
            
            # Setup reminder job (1 hour before deadline)
            reminder_hour = group.deadline_hour - 1
            reminder_minute = group.deadline_minute
            
            # Handle negative hour
            if reminder_hour < 0:
                reminder_hour = 23
            
            reminder_job_id = f"reminder_group_{group.id}"
            self.scheduler.add_job(
                self.send_group_reminders,
                CronTrigger(
                    hour=reminder_hour, 
                    minute=reminder_minute,
                    timezone=group_tz
                ),
                args=[group.id],
                id=reminder_job_id,
                name=f'Send reminders for {group.name}',
                replace_existing=True
            )
            
            # Setup check job (1 minute after deadline)
            check_hour = group.deadline_hour
            check_minute = group.deadline_minute + 1
            
            # Handle minute overflow
            if check_minute >= 60:
                check_hour += 1
                check_minute -= 60
            
            # Handle hour overflow
            if check_hour >= 24:
                check_hour = 0
            
            check_job_id = f"check_group_{group.id}"
            self.scheduler.add_job(
                self.check_group_missing_reports,
                CronTrigger(
                    hour=check_hour, 
                    minute=check_minute,
                    timezone=group_tz
                ),
                args=[group.id],
                id=check_job_id,
                name=f'Check missing reports for {group.name}',
                replace_existing=True
            )
            
            logger.info(f"Setup jobs for group {group.name}: reminders at {reminder_hour:02d}:{reminder_minute:02d}, checks at {check_hour:02d}:{check_minute:02d} ({group.timezone})")
            
        except Exception as e:
            logger.error(f"Error setting up jobs for group {group.name}: {e}")

    async def check_group_missing_reports(self, group_id):
        """Check for missing reports for a specific group"""
        logger.info(f"Checking missing reports for group {group_id}...")
        
        db = get_db_session()
        try:
            group = db.query(Group).filter(Group.id == group_id).first()
            if not group:
                return
            
            # Get current date in group's timezone
            group_tz = pytz.timezone(group.timezone)
            today = datetime.now(group_tz).strftime('%Y-%m-%d')
            
            # Get active assignment for this group
            assignment = db.query(Assignment).filter(
                Assignment.group_id == group_id,
                Assignment.is_active == True
            ).first()
            
            if assignment:
                # Check if report exists for today
                report = db.query(Report).filter(
                    Report.assignment_id == assignment.id,
                    Report.report_date == today
                ).first()
                
                if not report:
                    # Check if we already sent a missed notification today
                    from database import NotificationLog
                    existing_notification = db.query(NotificationLog).filter(
                        NotificationLog.group_id == group_id,
                        NotificationLog.assignment_id == assignment.id,
                        NotificationLog.report_date == today,
                        NotificationLog.notification_type == "missed"
                    ).first()
                    
                    if existing_notification:
                        return
                    
                    # Report is missing - send notification
                    logger.info(f"Missing report for {assignment.username} in group {group.name}")
                    await self.bot.send_notification(
                        assignment.group_id,
                        assignment.id,
                        "missed"
                    )
        
        except Exception as e:
            logger.error(f"Error checking missing reports for group {group_id}: {e}")
        finally:
            db.close()

    async def send_group_reminders(self, group_id):
        """Send reminders for a specific group"""
        logger.info(f"Sending reminders for group {group_id}...")
        
        db = get_db_session()
        try:
            group = db.query(Group).filter(Group.id == group_id).first()
            if not group:
                return
            
            # Get current date in group's timezone
            group_tz = pytz.timezone(group.timezone)
            today = datetime.now(group_tz).strftime('%Y-%m-%d')
            
            # Get active assignment for this group
            assignment = db.query(Assignment).filter(
                Assignment.group_id == group_id,
                Assignment.is_active == True
            ).first()
            
            if assignment:
                # Check if report exists for today
                report = db.query(Report).filter(
                    Report.assignment_id == assignment.id,
                    Report.report_date == today
                ).first()
                
                if not report:
                    # Check if we already sent a reminder today
                    from database import NotificationLog
                    existing_reminder = db.query(NotificationLog).filter(
                        NotificationLog.group_id == group_id,
                        NotificationLog.assignment_id == assignment.id,
                        NotificationLog.report_date == today,
                        NotificationLog.notification_type == "reminder"
                    ).first()
                    
                    if existing_reminder:
                        return
                    
                    # No report yet - send reminder
                    logger.info(f"Sending reminder to {assignment.username} in group {group.name}")
                    await self.bot.send_notification(
                        assignment.group_id,
                        assignment.id,
                        "reminder"
                    )
        
        except Exception as e:
            logger.error(f"Error sending reminders for group {group_id}: {e}")
        finally:
            db.close()

    # Legacy methods for backward compatibility
    async def check_missing_reports(self):
        """Legacy method - check all groups"""
        db = get_db_session()
        try:
            groups = db.query(Group).filter(Group.is_active == True).all()
            for group in groups:
                await self.check_group_missing_reports(group.id)
        finally:
            db.close()

    async def send_reminders(self):
        """Legacy method - send reminders for all groups"""
        db = get_db_session()
        try:
            groups = db.query(Group).filter(Group.is_active == True).all()
            for group in groups:
                await self.send_group_reminders(group.id)
        finally:
            db.close()

    async def manual_check(self):
        """Manually trigger report check (for testing)"""
        await self.check_missing_reports()

    async def manual_reminder(self):
        """Manually trigger reminder (for testing)"""
        await self.send_reminders()
