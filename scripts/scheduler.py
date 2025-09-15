#!/usr/bin/env python3
"""
News Automation Scheduler
Handles scheduled tasks for news collection and processing
"""

import asyncio
import schedule
import time
import logging
import os
from datetime import datetime
from dotenv import load_dotenv

# Add parent directory to path for imports
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.news_scraper import NewsScraper
from mcp_server.main import NewsMCPServer

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv('LOG_LEVEL', 'INFO'),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('news_automation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class NewsScheduler:
    """News automation scheduler"""
    
    def __init__(self):
        self.mcp_server = NewsMCPServer()
        self.update_interval = int(os.getenv('SCHEDULE_INTERVAL', 3600))  # Default 1 hour
        
    async def initialize(self):
        """Initialize the scheduler"""
        await self.mcp_server.initialize()
        logger.info("News Scheduler initialized")
        
    async def update_news_task(self):
        """Scheduled task to update news"""
        logger.info("Starting scheduled news update...")
        
        try:
            # Get current sources
            sources = await self.mcp_server.get_news_sources()
            
            if not sources:
                logger.warning("No news sources configured")
                return
                
            # Scrape news from all sources
            async with NewsScraper() as scraper:
                new_articles = await scraper.scrape_all_sources(sources)
                
            if new_articles:
                # Update the MCP server with new articles
                # In a real implementation, this would merge with existing articles
                # and handle duplicates
                self.mcp_server.articles = new_articles
                self.mcp_server.last_update = datetime.now()
                
                logger.info(f"Successfully updated {len(new_articles)} articles")
            else:
                logger.warning("No new articles found")
                
        except Exception as e:
            logger.error(f"Error in scheduled news update: {str(e)}")
            
    def setup_schedule(self):
        """Setup the scheduling tasks"""
        # Schedule news updates based on configuration
        update_frequency = os.getenv('UPDATE_FREQUENCY', 'hourly')
        
        if update_frequency == 'hourly':
            schedule.every().hour.do(lambda: asyncio.run(self.update_news_task()))
        elif update_frequency == 'daily':
            schedule.every().day.at("06:00").do(lambda: asyncio.run(self.update_news_task()))
        elif update_frequency == 'every_30_minutes':
            schedule.every(30).minutes.do(lambda: asyncio.run(self.update_news_task()))
        else:
            # Default to hourly
            schedule.every().hour.do(lambda: asyncio.run(self.update_news_task()))
            
        logger.info(f"Scheduled news updates: {update_frequency}")
        
    async def run_scheduler(self):
        """Run the scheduler"""
        await self.initialize()
        self.setup_schedule()
        
        logger.info("News Scheduler started")
        logger.info(f"Update interval: {self.update_interval} seconds")
        
        # Run initial update
        await self.update_news_task()
        
        # Keep the scheduler running
        try:
            while True:
                schedule.run_pending()
                await asyncio.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user")
        except Exception as e:
            logger.error(f"Scheduler error: {str(e)}")

async def main():
    """Main entry point"""
    scheduler = NewsScheduler()
    await scheduler.run_scheduler()

if __name__ == "__main__":
    asyncio.run(main())
