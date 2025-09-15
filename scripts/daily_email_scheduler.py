#!/usr/bin/env python3
"""
Daily Email Scheduler for News Automation
Schedules and sends daily news summaries via email
"""

import asyncio
import schedule
import time
import logging
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
import sys
import json

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp_server.email_mcp import email_mcp_server

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv('LOG_LEVEL', 'INFO'),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DailyEmailScheduler:
    """Daily email scheduler for news automation"""
    
    def __init__(self):
        self.email_server = email_mcp_server
        self.schedule_time = os.getenv('EMAIL_SCHEDULE_TIME', '08:00')
        self.enabled = os.getenv('EMAIL_SCHEDULING_ENABLED', 'true').lower() == 'true'
        
    async def initialize(self):
        """Initialize the email scheduler"""
        logger.info("Initializing Daily Email Scheduler...")
        
        if not self.enabled:
            logger.info("Email scheduling is disabled")
            return False
            
        # Initialize email server
        success = await self.email_server.initialize()
        if not success:
            logger.error("Failed to initialize email server")
            return False
            
        logger.info(f"Daily Email Scheduler initialized - sending emails at {self.schedule_time}")
        return True
        
    def schedule_daily_emails(self):
        """Schedule daily email tasks"""
        if not self.enabled:
            logger.info("Email scheduling is disabled")
            return
            
        # Schedule daily news summary
        schedule.every().day.at(self.schedule_time).do(
            lambda: asyncio.create_task(self.send_daily_summary())
        )
        
        # Schedule category-specific summaries (optional)
        if os.getenv('SEND_CATEGORY_SUMMARIES', 'false').lower() == 'true':
            # Send AI/Tech news at 9:00 AM
            schedule.every().day.at("09:00").do(
                lambda: asyncio.create_task(self.send_category_summary("AI & Machine Learning"))
            )
            
            # Send Business news at 10:00 AM
            schedule.every().day.at("10:00").do(
                lambda: asyncio.create_task(self.send_category_summary("Business & Finance"))
            )
            
        logger.info(f"Scheduled daily emails at {self.schedule_time}")
        
    async def send_daily_summary(self):
        """Send daily news summary"""
        try:
            logger.info("Sending scheduled daily news summary...")
            success = await self.email_server.send_daily_news_summary()
            
            if success:
                logger.info("Daily news summary sent successfully")
            else:
                logger.error("Failed to send daily news summary")
                
        except Exception as e:
            logger.error(f"Error sending daily summary: {str(e)}")
            
    async def send_category_summary(self, category: str):
        """Send category-specific summary"""
        try:
            logger.info(f"Sending scheduled {category} news summary...")
            success = await self.email_server.send_category_summary(category)
            
            if success:
                logger.info(f"{category} news summary sent successfully")
            else:
                logger.error(f"Failed to send {category} news summary")
                
        except Exception as e:
            logger.error(f"Error sending {category} summary: {str(e)}")
            
    async def send_test_email(self):
        """Send a test email"""
        try:
            logger.info("Sending test email...")
            success = await self.email_server.send_daily_news_summary()
            
            if success:
                logger.info("Test email sent successfully")
                return True
            else:
                logger.error("Failed to send test email")
                return False
                
        except Exception as e:
            logger.error(f"Error sending test email: {str(e)}")
            return False
            
    def run_scheduler(self):
        """Run the email scheduler"""
        logger.info("Starting email scheduler...")
        
        while True:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except KeyboardInterrupt:
                logger.info("Email scheduler stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in scheduler: {str(e)}")
                time.sleep(60)

async def main():
    """Main entry point"""
    scheduler = DailyEmailScheduler()
    
    # Initialize scheduler
    success = await scheduler.initialize()
    if not success:
        logger.error("Failed to initialize email scheduler")
        return
        
    # Schedule emails
    scheduler.schedule_daily_emails()
    
    # Send test email if requested
    if len(sys.argv) > 1 and sys.argv[1] == '--test':
        await scheduler.send_test_email()
        return
        
    # Run scheduler
    scheduler.run_scheduler()

if __name__ == "__main__":
    asyncio.run(main())
