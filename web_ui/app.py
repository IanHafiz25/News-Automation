#!/usr/bin/env python3
"""
Web UI for News Automation
FastAPI-based web interface for managing news sources and viewing articles
"""

import asyncio
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
from dotenv import load_dotenv
import logging

# Import our modules
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from src.news_scraper import NewsScraper
from mcp_server.main import NewsMCPServer

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="News Automation Web UI",
    description="Web interface for news automation system",
    version="1.0.0"
)

# Initialize MCP server
mcp_server = NewsMCPServer()

# Templates
templates = Jinja2Templates(directory="web_ui/templates")

@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup"""
    await mcp_server.initialize()
    logger.info("Web UI started successfully")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page showing recent articles"""
    try:
        articles = await mcp_server.get_news_articles(limit=20)
        stats = await mcp_server.get_statistics()
        
        return templates.TemplateResponse("index.html", {
            "request": request,
            "articles": articles,
            "stats": stats,
            "last_update": mcp_server.last_update
        })
    except Exception as e:
        logger.error(f"Error loading home page: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/articles", response_class=HTMLResponse)
async def articles_page(request: Request, category: Optional[str] = None, limit: int = 50):
    """Articles page with filtering options"""
    try:
        articles = await mcp_server.get_news_articles(limit=limit, category=category)
        stats = await mcp_server.get_statistics()
        
        return templates.TemplateResponse("articles.html", {
            "request": request,
            "articles": articles,
            "stats": stats,
            "selected_category": category,
            "categories": stats.get("categories", [])
        })
    except Exception as e:
        logger.error(f"Error loading articles page: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/sources", response_class=HTMLResponse)
async def sources_page(request: Request):
    """News sources management page"""
    try:
        sources = await mcp_server.get_news_sources()
        stats = await mcp_server.get_statistics()
        
        return templates.TemplateResponse("sources.html", {
            "request": request,
            "sources": sources,
            "stats": stats
        })
    except Exception as e:
        logger.error(f"Error loading sources page: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/search", response_class=HTMLResponse)
async def search_page(request: Request, q: Optional[str] = None):
    """Search page for articles"""
    try:
        articles = []
        if q:
            articles = await mcp_server.search_articles(q, limit=50)
        
        return templates.TemplateResponse("search.html", {
            "request": request,
            "articles": articles,
            "query": q or ""
        })
    except Exception as e:
        logger.error(f"Error loading search page: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/article/{article_id}", response_class=HTMLResponse)
async def article_detail(request: Request, article_id: str):
    """Individual article detail page"""
    try:
        article = await mcp_server.get_article_by_id(article_id)
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
            
        return templates.TemplateResponse("article.html", {
            "request": request,
            "article": article
        })
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error loading article detail: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

# API endpoints
@app.get("/api/articles")
async def api_get_articles(limit: int = 10, category: Optional[str] = None):
    """API endpoint to get articles"""
    try:
        articles = await mcp_server.get_news_articles(limit=limit, category=category)
        return {"articles": articles, "count": len(articles)}
    except Exception as e:
        logger.error(f"Error in API get articles: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/sources")
async def api_get_sources():
    """API endpoint to get news sources"""
    try:
        sources = await mcp_server.get_news_sources()
        return {"sources": sources, "count": len(sources)}
    except Exception as e:
        logger.error(f"Error in API get sources: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/sources")
async def api_add_source(name: str = Form(...), url: str = Form(...), source_type: str = Form("rss")):
    """API endpoint to add a news source"""
    try:
        success = await mcp_server.add_news_source(name, url, source_type)
        if success:
            return {"message": "Source added successfully", "success": True}
        else:
            raise HTTPException(status_code=400, detail="Failed to add source")
    except Exception as e:
        logger.error(f"Error in API add source: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.delete("/api/sources/{source_name}")
async def api_remove_source(source_name: str):
    """API endpoint to remove a news source"""
    try:
        success = await mcp_server.remove_news_source(source_name)
        if success:
            return {"message": "Source removed successfully", "success": True}
        else:
            raise HTTPException(status_code=404, detail="Source not found")
    except Exception as e:
        logger.error(f"Error in API remove source: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/update")
async def api_update_news():
    """API endpoint to manually trigger news update"""
    try:
        await mcp_server.update_news()
        return {"message": "News updated successfully", "success": True}
    except Exception as e:
        logger.error(f"Error in API update news: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/search")
async def api_search_articles(q: str, limit: int = 10):
    """API endpoint to search articles"""
    try:
        articles = await mcp_server.search_articles(q, limit=limit)
        return {"articles": articles, "count": len(articles), "query": q}
    except Exception as e:
        logger.error(f"Error in API search: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/stats")
async def api_get_statistics():
    """API endpoint to get statistics"""
    try:
        stats = await mcp_server.get_statistics()
        return stats
    except Exception as e:
        logger.error(f"Error in API get stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/email-settings", response_class=HTMLResponse)
async def email_settings_page(request: Request):
    """Email settings page"""
    try:
        return templates.TemplateResponse("email_settings.html", {"request": request})
    except Exception as e:
        logger.error(f"Error loading email settings page: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/send-test-email")
async def api_send_test_email(request: Request):
    """API endpoint to send test email"""
    try:
        # Get email configuration from request body
        body = await request.json()
        
        # Set environment variables for this request
        import os
        os.environ['GMAIL_EMAIL'] = body.get('gmailEmail', '')
        os.environ['GMAIL_APP_PASSWORD'] = body.get('appPassword', '')
        os.environ['RECIPIENT_EMAIL'] = body.get('recipientEmail', body.get('gmailEmail', ''))
        
        # Create a new email MCP server instance with fresh credentials
        from mcp_server.email_mcp import EmailMCPServer
        email_server = EmailMCPServer()
        
        # Initialize and send test email
        await email_server.initialize()
        success = await email_server.send_daily_news_summary()
        
        if success:
            return {"success": True, "message": "Test email sent successfully"}
        else:
            return {"success": False, "message": "Failed to send test email - check your Gmail credentials"}
            
    except Exception as e:
        logger.error(f"Error sending test email: {str(e)}")
        return {"success": False, "message": f"Error: {str(e)}"}

@app.post("/api/send-category-email")
async def api_send_category_email(request: Request):
    """API endpoint to send category-specific email"""
    try:
        # Get email configuration from request body
        body = await request.json()
        
        # Set environment variables for this request
        import os
        os.environ['GMAIL_EMAIL'] = body.get('gmailEmail', '')
        os.environ['GMAIL_APP_PASSWORD'] = body.get('appPassword', '')
        os.environ['RECIPIENT_EMAIL'] = body.get('recipientEmail', body.get('gmailEmail', ''))
        
        # Get category from request
        category = body.get('category', '')
        
        # Create a new email MCP server instance with fresh credentials
        from mcp_server.email_mcp import EmailMCPServer
        email_server = EmailMCPServer()
        
        # Initialize and send category email
        await email_server.initialize()
        success = await email_server.send_category_summary(category)
        
        if success:
            return {"success": True, "message": f"{category} email sent successfully"}
        else:
            return {"success": False, "message": f"Failed to send {category} email - check your Gmail credentials"}
            
    except Exception as e:
        logger.error(f"Error sending category email: {str(e)}")
        return {"success": False, "message": f"Error: {str(e)}"}

if __name__ == "__main__":
    host = os.getenv("WEB_HOST", "localhost")
    port = int(os.getenv("WEB_PORT", 8000))
    
    uvicorn.run(
        "app:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
