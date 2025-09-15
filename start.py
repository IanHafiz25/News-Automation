#!/usr/bin/env python3
"""
News Automation Startup Script
Main entry point for the news automation system
"""

import asyncio
import os
import sys
import logging
from dotenv import load_dotenv
import argparse

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv('LOG_LEVEL', 'INFO'),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = [
        'fastapi', 'uvicorn', 'requests', 'beautifulsoup4', 
        'lxml', 'python-dateutil', 'pydantic', 'jinja2', 
        'aiofiles', 'schedule', 'feedparser', 'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"Missing required packages: {', '.join(missing_packages)}")
        logger.error("Please install them using: pip install -r requirements.txt")
        return False
    
    return True

async def start_mcp_server():
    """Start the MCP server"""
    logger.info("Starting MCP Server...")
    from mcp_server.main import main as mcp_main
    await mcp_main()

def start_web_ui():
    """Start the web UI"""
    logger.info("Starting Web UI...")
    import uvicorn
    from web_ui.app import app
    
    host = os.getenv("WEB_HOST", "localhost")
    port = int(os.getenv("WEB_PORT", 8000))
    
    uvicorn.run(app, host=host, port=port, log_level="info")

async def start_scheduler():
    """Start the scheduler"""
    logger.info("Starting Scheduler...")
    from scripts.scheduler import main as scheduler_main
    await scheduler_main()

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='News Automation System')
    parser.add_argument('--mode', choices=['mcp', 'web', 'scheduler', 'all'], 
                       default='all', help='Mode to run the system in')
    parser.add_argument('--check-deps', action='store_true', 
                       help='Check dependencies and exit')
    
    args = parser.parse_args()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
        
    if args.check_deps:
        logger.info("All dependencies are installed!")
        return
    
    logger.info("Starting News Automation System...")
    logger.info(f"Mode: {args.mode}")
    
    try:
        if args.mode == 'mcp':
            asyncio.run(start_mcp_server())
        elif args.mode == 'web':
            start_web_ui()
        elif args.mode == 'scheduler':
            asyncio.run(start_scheduler())
        elif args.mode == 'all':
            # For 'all' mode, we'll start the web UI as it's the most user-friendly
            # In a production environment, you might want to run these as separate services
            logger.info("Starting in 'all' mode - launching Web UI")
            logger.info("Note: MCP server and scheduler would run as separate services in production")
            start_web_ui()
            
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    except Exception as e:
        logger.error(f"Error starting system: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
