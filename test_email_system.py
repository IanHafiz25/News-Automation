#!/usr/bin/env python3
"""
Test script for Email MCP System
Demonstrates the email functionality without requiring Gmail credentials
"""

import asyncio
import sys
import os
from datetime import datetime

# Add the project root to the path
sys.path.append('.')

from mcp_server.email_mcp import email_mcp_server

async def test_email_system():
    """Test the email system functionality"""
    print("🧪 Testing Email MCP System...")
    print("=" * 50)
    
    # Test 1: Initialize email server
    print("\n1. Testing Email Server Initialization...")
    try:
        success = await email_mcp_server.initialize()
        if success:
            print("✅ Email server initialized successfully")
        else:
            print("❌ Email server initialization failed")
            print("   This is expected if Gmail credentials are not configured")
    except Exception as e:
        print(f"❌ Error during initialization: {str(e)}")
    
    # Test 2: Get email statistics
    print("\n2. Testing Email Statistics...")
    try:
        stats = await email_mcp_server.get_email_statistics()
        print("✅ Email statistics retrieved:")
        print(f"   - Sender Email: {stats.get('sender_email', 'Not configured')}")
        print(f"   - Recipient Email: {stats.get('recipient_email', 'Not configured')}")
        print(f"   - SMTP Server: {stats.get('smtp_server', 'Not configured')}")
        print(f"   - Configured: {stats.get('configured', False)}")
    except Exception as e:
        print(f"❌ Error getting statistics: {str(e)}")
    
    # Test 3: Test email content generation
    print("\n3. Testing Email Content Generation...")
    try:
        # Create sample articles for testing
        sample_articles = [
            {
                "id": "test1",
                "title": "AI Breakthrough in Machine Learning",
                "content": "Scientists have made a significant breakthrough in artificial intelligence that could revolutionize how machines learn and adapt to new situations.",
                "url": "https://example.com/ai-breakthrough",
                "source": "BBC News",
                "published": datetime.now().isoformat(),
                "category": "AI & Machine Learning"
            },
            {
                "id": "test2", 
                "title": "New Technology Company Goes Public",
                "content": "A promising technology startup has announced its initial public offering, with shares expected to begin trading next week.",
                "url": "https://example.com/tech-ipo",
                "source": "The Star Malaysia",
                "published": datetime.now().isoformat(),
                "category": "Business & Finance"
            },
            {
                "id": "test3",
                "title": "Climate Change Research Shows Alarming Trends",
                "content": "New research published in Nature reveals concerning trends in global climate patterns that require immediate attention.",
                "url": "https://example.com/climate-research",
                "source": "New Straits Times",
                "published": datetime.now().isoformat(),
                "category": "Science & Research"
            }
        ]
        
        # Test daily summary content generation
        daily_content = await email_mcp_server._generate_email_content(sample_articles)
        print("✅ Daily summary content generated successfully")
        print(f"   - Content length: {len(daily_content)} characters")
        
        # Test category summary content generation
        category_content = await email_mcp_server._generate_category_email_content("AI & Machine Learning", sample_articles[:1])
        print("✅ Category summary content generated successfully")
        print(f"   - Content length: {len(category_content)} characters")
        
        # Test breaking news content generation
        breaking_content = await email_mcp_server._generate_breaking_news_content(sample_articles)
        print("✅ Breaking news content generated successfully")
        print(f"   - Content length: {len(breaking_content)} characters")
        
    except Exception as e:
        print(f"❌ Error generating email content: {str(e)}")
    
    # Test 4: Test article fetching (requires web UI to be running)
    print("\n4. Testing Article Fetching...")
    try:
        articles = await email_mcp_server._fetch_latest_articles(limit=5)
        if articles:
            print(f"✅ Successfully fetched {len(articles)} articles from web UI")
            print("   Sample articles:")
            for i, article in enumerate(articles[:3], 1):
                print(f"   {i}. {article.get('title', 'No title')[:50]}... ({article.get('category', 'No category')})")
        else:
            print("⚠️  No articles fetched (web UI may not be running)")
    except Exception as e:
        print(f"❌ Error fetching articles: {str(e)}")
        print("   This is expected if the web UI is not running on port 8001")
    
    print("\n" + "=" * 50)
    print("🎉 Email MCP System Test Complete!")
    print("\n📋 Next Steps:")
    print("1. Configure Gmail credentials in the web UI")
    print("2. Visit http://localhost:8001/email-settings")
    print("3. Set up your Gmail app password")
    print("4. Send a test email to verify the setup")
    print("5. Schedule daily emails for automatic delivery")

if __name__ == "__main__":
    asyncio.run(test_email_system())
