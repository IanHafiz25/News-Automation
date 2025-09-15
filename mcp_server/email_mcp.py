#!/usr/bin/env python3
"""
Email MCP Server for News Automation
Handles sending daily news summaries via Gmail
"""

import asyncio
import smtplib
import ssl
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from dotenv import load_dotenv
import json
import aiohttp
from jinja2 import Template

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv('LOG_LEVEL', 'INFO'),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EmailMCPServer:
    """Email MCP Server for sending news summaries"""
    
    def __init__(self):
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = os.getenv('GMAIL_EMAIL')
        self.sender_password = os.getenv('GMAIL_APP_PASSWORD')
        self.recipient_email = os.getenv('RECIPIENT_EMAIL', self.sender_email)
        self.news_api_url = "http://localhost:8001/api"
        
    async def initialize(self):
        """Initialize the email MCP server"""
        logger.info("Initializing Email MCP Server...")
        
        # Validate email configuration
        if not self.sender_email or not self.sender_password:
            logger.error("Gmail credentials not configured. Please set GMAIL_EMAIL and GMAIL_APP_PASSWORD environment variables.")
            return False
            
        logger.info(f"Email MCP Server initialized for {self.recipient_email}")
        return True
        
    async def send_daily_news_summary(self, custom_recipient: Optional[str] = None) -> bool:
        """Send daily news summary email"""
        try:
            recipient = custom_recipient or self.recipient_email
            
            logger.info(f"Sending daily news summary to {recipient}")
            
            # Get latest news articles
            articles = await self._fetch_latest_articles()
            if not articles:
                logger.warning("No articles found to send")
                return False
                
            # Generate email content
            email_content = await self._generate_email_content(articles)
            
            # Send email
            success = await self._send_email(
                recipient=recipient,
                subject="📰 Daily News Summary - News Automation",
                content=email_content
            )
            
            if success:
                logger.info(f"Daily news summary sent successfully to {recipient}")
            else:
                logger.error(f"Failed to send daily news summary to {recipient}")
                
            return success
            
        except Exception as e:
            logger.error(f"Error sending daily news summary: {str(e)}")
            return False
            
    async def send_category_summary(self, category: str, custom_recipient: Optional[str] = None) -> bool:
        """Send news summary for a specific category"""
        try:
            recipient = custom_recipient or self.recipient_email
            
            logger.info(f"Sending {category} news summary to {recipient}")
            
            # Get articles for specific category
            articles = await self._fetch_articles_by_category(category)
            if not articles:
                logger.warning(f"No articles found for category: {category}")
                return False
                
            # Generate email content
            email_content = await self._generate_category_email_content(category, articles)
            
            # Send email
            success = await self._send_email(
                recipient=recipient,
                subject=f"📰 {category} News Summary - News Automation",
                content=email_content
            )
            
            if success:
                logger.info(f"{category} news summary sent successfully to {recipient}")
            else:
                logger.error(f"Failed to send {category} news summary to {recipient}")
                
            return success
            
        except Exception as e:
            logger.error(f"Error sending {category} news summary: {str(e)}")
            return False
            
    async def send_breaking_news_alert(self, articles: List[Dict[str, Any]], custom_recipient: Optional[str] = None) -> bool:
        """Send breaking news alert"""
        try:
            recipient = custom_recipient or self.recipient_email
            
            logger.info(f"Sending breaking news alert to {recipient}")
            
            # Generate email content
            email_content = await self._generate_breaking_news_content(articles)
            
            # Send email
            success = await self._send_email(
                recipient=recipient,
                subject="🚨 Breaking News Alert - News Automation",
                content=email_content
            )
            
            if success:
                logger.info(f"Breaking news alert sent successfully to {recipient}")
            else:
                logger.error(f"Failed to send breaking news alert to {recipient}")
                
            return success
            
        except Exception as e:
            logger.error(f"Error sending breaking news alert: {str(e)}")
            return False
            
    async def _fetch_latest_articles(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Fetch latest articles from the news API"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.news_api_url}/articles?limit={limit}") as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get('articles', [])
                    else:
                        logger.error(f"Failed to fetch articles: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Error fetching articles: {str(e)}")
            return []
            
    async def _fetch_articles_by_category(self, category: str, limit: int = 15) -> List[Dict[str, Any]]:
        """Fetch articles for a specific category"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.news_api_url}/articles?category={category}&limit={limit}") as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get('articles', [])
                    else:
                        logger.error(f"Failed to fetch {category} articles: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Error fetching {category} articles: {str(e)}")
            return []
            
    async def _generate_email_content(self, articles: List[Dict[str, Any]]) -> str:
        """Generate HTML email content for daily summary"""
        try:
            # Group articles by category
            articles_by_category = {}
            for article in articles:
                category = article.get('category', 'General')
                if category not in articles_by_category:
                    articles_by_category[category] = []
                articles_by_category[category].append(article)
                
            # Generate summary statistics
            total_articles = len(articles)
            categories_count = len(articles_by_category)
            sources = list(set(article.get('source', '') for article in articles))
            
            # Create HTML template
            html_template = """
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Daily News Summary</title>
                <style>
                    body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                    .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center; }
                    .summary { background: #f8f9fa; padding: 15px; margin: 20px 0; border-radius: 5px; }
                    .category { margin: 20px 0; }
                    .category-title { background: #007bff; color: white; padding: 10px; border-radius: 5px 5px 0 0; font-weight: bold; }
                    .articles { background: white; padding: 15px; border: 1px solid #dee2e6; border-radius: 0 0 5px 5px; }
                    .article { margin: 15px 0; padding: 15px; border-left: 4px solid #007bff; background: #f8f9fa; }
                    .article-title { font-weight: bold; color: #007bff; margin-bottom: 5px; }
                    .article-source { color: #6c757d; font-size: 0.9em; }
                    .article-content { margin: 10px 0; }
                    .article-link { color: #007bff; text-decoration: none; }
                    .footer { text-align: center; padding: 20px; color: #6c757d; font-size: 0.9em; }
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>🌍 Global News Summary</h1>
                    <p>{{ current_date }}</p>
                    <p>News from around the world, automatically translated to English</p>
                </div>
                
                <div class="summary">
                    <h3>📊 Today's News Overview</h3>
                    <p><strong>{{ total_articles }}</strong> articles from <strong>{{ categories_count }}</strong> categories</p>
                    <p>Sources: {{ sources_list }}</p>
                </div>
                
                {% for category, category_articles in articles_by_category.items() %}
                <div class="category">
                    <div class="category-title">
                        {{ category }} ({{ category_articles|length }} articles)
                    </div>
                    <div class="articles">
                        {% for article in category_articles %}
                        <div class="article">
                            <div class="article-title">
                                <a href="{{ article.url }}" class="article-link" target="_blank">{{ article.title }}</a>
                            </div>
                            <div class="article-source">
                                📍 {{ article.source }} • {{ article.published }}
                            </div>
                            <div class="article-content">
                                {% if article.detailed_summary %}
                                    {{ article.detailed_summary.replace('\n', '<br>') }}
                                {% else %}
                                    {{ article.content[:200] }}{% if article.content|length > 200 %}...{% endif %}
                                {% endif %}
                                {% if article.translation_status == 'translated' %}
                                    <p style="color: #6c757d; font-size: 0.8em; margin-top: 5px;">
                                        🌐 Translated from {{ article.language }}
                                    </p>
                                {% endif %}
                            </div>
                        </div>
                        {% endfor %}
                    </div>
                </div>
                {% endfor %}
                
                <div class="footer">
                    <p>Generated by News Automation System</p>
                    <p>Visit <a href="http://localhost:8001">http://localhost:8001</a> for more news</p>
                </div>
            </body>
            </html>
            """
            
            template = Template(html_template)
            html_content = template.render(
                current_date=datetime.now().strftime("%B %d, %Y"),
                total_articles=total_articles,
                categories_count=categories_count,
                sources_list=", ".join(sources),
                articles_by_category=articles_by_category
            )
            
            return html_content
            
        except Exception as e:
            logger.error(f"Error generating email content: {str(e)}")
            return f"<h1>Daily News Summary</h1><p>Error generating content: {str(e)}</p>"
            
    async def _generate_category_email_content(self, category: str, articles: List[Dict[str, Any]]) -> str:
        """Generate HTML email content for category summary"""
        try:
            html_template = """
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>{{ category }} News Summary</title>
                <style>
                    body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                    .header { background: linear-gradient(135deg, #28a745 0%, #20c997 100%); color: white; padding: 20px; text-align: center; }
                    .summary { background: #f8f9fa; padding: 15px; margin: 20px 0; border-radius: 5px; }
                    .article { margin: 15px 0; padding: 15px; border-left: 4px solid #28a745; background: #f8f9fa; }
                    .article-title { font-weight: bold; color: #28a745; margin-bottom: 5px; }
                    .article-source { color: #6c757d; font-size: 0.9em; }
                    .article-content { margin: 10px 0; }
                    .article-link { color: #28a745; text-decoration: none; }
                    .footer { text-align: center; padding: 20px; color: #6c757d; font-size: 0.9em; }
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>📰 {{ category }} News Summary</h1>
                    <p>{{ current_date }}</p>
                </div>
                
                <div class="summary">
                    <h3>📊 {{ category }} News Overview</h3>
                    <p><strong>{{ total_articles }}</strong> articles in {{ category }}</p>
                </div>
                
                {% for article in articles %}
                <div class="article">
                    <div class="article-title">
                        <a href="{{ article.url }}" class="article-link" target="_blank">{{ article.title }}</a>
                    </div>
                    <div class="article-source">
                        📍 {{ article.source }} • {{ article.published }}
                    </div>
                    <div class="article-content">
                        {{ article.content[:300] }}{% if article.content|length > 300 %}...{% endif %}
                    </div>
                </div>
                {% endfor %}
                
                <div class="footer">
                    <p>Generated by News Automation System</p>
                    <p>Visit <a href="http://localhost:8001">http://localhost:8001</a> for more news</p>
                </div>
            </body>
            </html>
            """
            
            template = Template(html_template)
            html_content = template.render(
                category=category,
                current_date=datetime.now().strftime("%B %d, %Y"),
                total_articles=len(articles),
                articles=articles
            )
            
            return html_content
            
        except Exception as e:
            logger.error(f"Error generating category email content: {str(e)}")
            return f"<h1>{category} News Summary</h1><p>Error generating content: {str(e)}</p>"
            
    async def _generate_breaking_news_content(self, articles: List[Dict[str, Any]]) -> str:
        """Generate HTML email content for breaking news alert"""
        try:
            html_template = """
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Breaking News Alert</title>
                <style>
                    body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                    .header { background: linear-gradient(135deg, #dc3545 0%, #fd7e14 100%); color: white; padding: 20px; text-align: center; }
                    .alert { background: #fff3cd; border: 1px solid #ffeaa7; padding: 15px; margin: 20px 0; border-radius: 5px; }
                    .article { margin: 15px 0; padding: 15px; border-left: 4px solid #dc3545; background: #f8f9fa; }
                    .article-title { font-weight: bold; color: #dc3545; margin-bottom: 5px; }
                    .article-source { color: #6c757d; font-size: 0.9em; }
                    .article-content { margin: 10px 0; }
                    .article-link { color: #dc3545; text-decoration: none; }
                    .footer { text-align: center; padding: 20px; color: #6c757d; font-size: 0.9em; }
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>🚨 Breaking News Alert</h1>
                    <p>{{ current_time }}</p>
                </div>
                
                <div class="alert">
                    <h3>⚠️ Breaking News Update</h3>
                    <p><strong>{{ total_articles }}</strong> breaking news articles</p>
                </div>
                
                {% for article in articles %}
                <div class="article">
                    <div class="article-title">
                        <a href="{{ article.url }}" class="article-link" target="_blank">{{ article.title }}</a>
                    </div>
                    <div class="article-source">
                        📍 {{ article.source }} • {{ article.published }}
                    </div>
                    <div class="article-content">
                        {{ article.content[:250] }}{% if article.content|length > 250 %}...{% endif %}
                    </div>
                </div>
                {% endfor %}
                
                <div class="footer">
                    <p>Generated by News Automation System</p>
                    <p>Visit <a href="http://localhost:8001">http://localhost:8001</a> for more news</p>
                </div>
            </body>
            </html>
            """
            
            template = Template(html_template)
            html_content = template.render(
                current_time=datetime.now().strftime("%B %d, %Y at %I:%M %p"),
                total_articles=len(articles),
                articles=articles
            )
            
            return html_content
            
        except Exception as e:
            logger.error(f"Error generating breaking news content: {str(e)}")
            return f"<h1>Breaking News Alert</h1><p>Error generating content: {str(e)}</p>"
            
    async def _send_email(self, recipient: str, subject: str, content: str) -> bool:
        """Send email using Gmail SMTP"""
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.sender_email
            message["To"] = recipient
            
            # Create HTML part
            html_part = MIMEText(content, "html")
            message.attach(html_part)
            
            # Create text part (fallback)
            text_content = f"Daily News Summary\n\nPlease view this email in HTML format for the full experience.\n\nVisit: http://localhost:8001"
            text_part = MIMEText(text_content, "plain")
            message.attach(text_part)
            
            # Send email
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, recipient, message.as_string())
                
            return True
            
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return False
            
    async def get_email_statistics(self) -> Dict[str, Any]:
        """Get email statistics"""
        return {
            "sender_email": self.sender_email,
            "recipient_email": self.recipient_email,
            "smtp_server": self.smtp_server,
            "smtp_port": self.smtp_port,
            "configured": bool(self.sender_email and self.sender_password)
        }

# Email MCP Server instance
email_mcp_server = EmailMCPServer()

async def main():
    """Main entry point for the email MCP server"""
    await email_mcp_server.initialize()
    
    # Test sending a daily summary
    success = await email_mcp_server.send_daily_news_summary()
    if success:
        logger.info("Test email sent successfully")
    else:
        logger.error("Failed to send test email")
        
    # Keep the server running
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("Shutting down Email MCP Server...")

if __name__ == "__main__":
    asyncio.run(main())
