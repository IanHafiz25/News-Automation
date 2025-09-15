#!/usr/bin/env python3
"""
MCP Server for News Automation
Provides Model Context Protocol interface for news automation tasks
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import sys
sys.path.append('.')

from src.news_scraper import NewsScraper
from src.global_news_sources import get_global_sources, get_source_statistics

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv('LOG_LEVEL', 'INFO'),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class NewsMCPServer:
    """MCP Server for News Automation"""
    
    def __init__(self):
        self.news_sources = []
        self.articles = []
        self.last_update = None
        
    async def initialize(self):
        """Initialize the MCP server"""
        logger.info("Initializing News MCP Server...")
        await self.load_news_sources()
        await self.update_news()
        
    async def load_news_sources(self):
        """Load news sources from global configuration"""
        # Load global news sources
        self.news_sources = get_global_sources()
        
        # Get statistics
        stats = get_source_statistics()
        logger.info(f"Loaded {len(self.news_sources)} global news sources")
        logger.info(f"Sources by language: {stats['languages']}")
        logger.info(f"Sources by region: {len(stats['regions'])} regions")
        logger.info(f"Translation required: {stats['translation_required']} sources")
        
    async def update_news(self):
        """Update news articles from all sources with translation and enhanced summaries"""
        logger.info("Updating news articles with global sources, translation, and enhanced summaries...")
        
        try:
            # Scrape real news from all sources
            async with NewsScraper() as scraper:
                raw_articles = await scraper.scrape_all_sources(self.news_sources)
                
                # Process articles with translation and enhanced summaries
                processed_articles = await scraper.process_articles_with_translation_and_summary(raw_articles)
                
            if processed_articles:
                self.articles = processed_articles
                self.last_update = datetime.now()
                
                # Log statistics
                total_articles = len(self.articles)
                translated_articles = len([a for a in self.articles if a.get('translation_status') == 'translated'])
                enhanced_articles = len([a for a in self.articles if a.get('detailed_summary')])
                
                logger.info(f"Updated {total_articles} articles from {len(self.news_sources)} global sources")
                logger.info(f"Translated articles: {translated_articles}")
                logger.info(f"Enhanced summaries: {enhanced_articles}")
            else:
                logger.warning("No articles found from any sources")
                # Use fallback sample data if no real articles found
                self.articles = [
                    {
                        "id": "fallback_1",
                        "title": "No real articles found - using sample data",
                        "content": "The news scraper couldn't fetch real articles. This might be due to network issues or RSS feed problems.",
                        "source": "System",
                        "url": "https://example.com",
                        "published": datetime.now().isoformat(),
                        "category": "System"
                    }
                ]
                self.last_update = datetime.now()
                logger.info("Using fallback sample data")
                
        except Exception as e:
            logger.error(f"Error updating news: {str(e)}")
            # Fallback to sample data if scraping fails
            self.articles = [
                {
                    "id": "error_1",
                    "title": "Error fetching news - using sample data",
                    "content": f"Error occurred while fetching news: {str(e)}. Using sample data as fallback.",
                    "source": "System",
                    "url": "https://example.com",
                    "published": datetime.now().isoformat(),
                    "category": "System"
                }
            ]
            self.last_update = datetime.now()
            logger.info(f"Using fallback sample data due to error: {str(e)}")
        
    async def get_news_articles(self, limit: int = 10, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get news articles with optional filtering"""
        articles = self.articles
        
        if category:
            articles = [a for a in articles if a.get('category', '').lower() == category.lower()]
            
        return articles[:limit]
        
    async def get_news_sources(self) -> List[Dict[str, Any]]:
        """Get list of news sources"""
        return self.news_sources
        
    async def add_news_source(self, name: str, url: str, source_type: str = "rss") -> bool:
        """Add a new news source"""
        new_source = {
            "name": name,
            "url": url,
            "type": source_type,
            "enabled": True
        }
        self.news_sources.append(new_source)
        logger.info(f"Added news source: {name}")
        return True
        
    async def remove_news_source(self, name: str) -> bool:
        """Remove a news source"""
        self.news_sources = [s for s in self.news_sources if s['name'] != name]
        logger.info(f"Removed news source: {name}")
        return True
        
    async def search_articles(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search articles by query"""
        query_lower = query.lower()
        matching_articles = []
        
        for article in self.articles:
            if (query_lower in article.get('title', '').lower() or 
                query_lower in article.get('content', '').lower()):
                matching_articles.append(article)
                
        return matching_articles[:limit]
        
    async def get_article_by_id(self, article_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific article by ID"""
        for article in self.articles:
            if article.get('id') == article_id:
                return article
        return None
        
    async def get_statistics(self) -> Dict[str, Any]:
        """Get news automation statistics"""
        return {
            "total_articles": len(self.articles),
            "total_sources": len(self.news_sources),
            "enabled_sources": len([s for s in self.news_sources if s.get('enabled')]),
            "last_update": self.last_update.isoformat() if self.last_update else None,
            "categories": list(set(a.get('category', '') for a in self.articles if a.get('category')))
        }

# MCP Server instance
mcp_server = NewsMCPServer()

async def main():
    """Main entry point for the MCP server"""
    await mcp_server.initialize()
    
    # Start the server (this would integrate with actual MCP protocol)
    logger.info("News MCP Server started successfully")
    
    # Keep the server running
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("Shutting down News MCP Server...")

if __name__ == "__main__":
    asyncio.run(main())