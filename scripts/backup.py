
#!/usr/bin/env python3
"""
News Data Backup Script
Handles backup and restore of news data
"""

import asyncio
import json
import os
import shutil
from datetime import datetime
from typing import Dict, Any, List
import logging
from dotenv import load_dotenv

# Add parent directory to path for imports
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from mcp_server.main import NewsMCPServer

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NewsBackup:
    """News data backup and restore functionality"""
    
    def __init__(self):
        self.mcp_server = NewsMCPServer()
        self.backup_dir = "backups"
        self.ensure_backup_dir()
        
    def ensure_backup_dir(self):
        """Ensure backup directory exists"""
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
            logger.info(f"Created backup directory: {self.backup_dir}")
            
    async def initialize(self):
        """Initialize the backup system"""
        await self.mcp_server.initialize()
        
    async def create_backup(self, backup_name: str = None) -> str:
        """Create a backup of news data"""
        if not backup_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"news_backup_{timestamp}"
            
        backup_path = os.path.join(self.backup_dir, f"{backup_name}.json")
        
        try:
            # Collect all data
            articles = await self.mcp_server.get_news_articles(limit=10000)  # Get all articles
            sources = await self.mcp_server.get_news_sources()
            stats = await self.mcp_server.get_statistics()
            
            backup_data = {
                "backup_info": {
                    "created_at": datetime.now().isoformat(),
                    "backup_name": backup_name,
                    "version": "1.0"
                },
                "articles": articles,
                "sources": sources,
                "statistics": stats,
                "last_update": self.mcp_server.last_update.isoformat() if self.mcp_server.last_update else None
            }
            
            # Write backup file
            with open(backup_path, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)
                
            logger.info(f"Backup created: {backup_path}")
            return backup_path
            
        except Exception as e:
            logger.error(f"Error creating backup: {str(e)}")
            raise
            
    async def restore_backup(self, backup_path: str) -> bool:
        """Restore news data from backup"""
        try:
            if not os.path.exists(backup_path):
                logger.error(f"Backup file not found: {backup_path}")
                return False
                
            # Read backup file
            with open(backup_path, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
                
            # Validate backup data
            if not self._validate_backup_data(backup_data):
                logger.error("Invalid backup data")
                return False
                
            # Restore data
            self.mcp_server.articles = backup_data.get('articles', [])
            self.mcp_server.news_sources = backup_data.get('sources', [])
            
            # Restore last update time
            last_update_str = backup_data.get('last_update')
            if last_update_str:
                from datetime import datetime
                self.mcp_server.last_update = datetime.fromisoformat(last_update_str)
                
            logger.info(f"Backup restored from: {backup_path}")
            logger.info(f"Restored {len(self.mcp_server.articles)} articles and {len(self.mcp_server.news_sources)} sources")
            
            return True
            
        except Exception as e:
            logger.error(f"Error restoring backup: {str(e)}")
            return False
            
    def _validate_backup_data(self, data: Dict[str, Any]) -> bool:
        """Validate backup data structure"""
        required_keys = ['backup_info', 'articles', 'sources']
        
        for key in required_keys:
            if key not in data:
                logger.error(f"Missing required key in backup: {key}")
                return False
                
        return True
        
    def list_backups(self) -> List[Dict[str, Any]]:
        """List available backups"""
        backups = []
        
        if not os.path.exists(self.backup_dir):
            return backups
            
        for filename in os.listdir(self.backup_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.backup_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        backup_data = json.load(f)
                        
                    backup_info = backup_data.get('backup_info', {})
                    file_stats = os.stat(filepath)
                    
                    backups.append({
                        'filename': filename,
                        'filepath': filepath,
                        'name': backup_info.get('backup_name', filename),
                        'created_at': backup_info.get('created_at', 'Unknown'),
                        'size': file_stats.st_size,
                        'article_count': len(backup_data.get('articles', [])),
                        'source_count': len(backup_data.get('sources', []))
                    })
                    
                except Exception as e:
                    logger.warning(f"Error reading backup file {filename}: {str(e)}")
                    
        # Sort by creation time (newest first)
        backups.sort(key=lambda x: x['created_at'], reverse=True)
        return backups
        
    def delete_backup(self, backup_path: str) -> bool:
        """Delete a backup file"""
        try:
            if os.path.exists(backup_path):
                os.remove(backup_path)
                logger.info(f"Backup deleted: {backup_path}")
                return True
            else:
                logger.error(f"Backup file not found: {backup_path}")
                return False
        except Exception as e:
            logger.error(f"Error deleting backup: {str(e)}")
            return False

async def main():
    """Main entry point for backup operations"""
    import argparse
    
    parser = argparse.ArgumentParser(description='News Data Backup Tool')
    parser.add_argument('action', choices=['create', 'restore', 'list', 'delete'], 
                       help='Action to perform')
    parser.add_argument('--name', help='Backup name (for create) or file path (for restore/delete)')
    parser.add_argument('--list', action='store_true', help='List available backups')
    
    args = parser.parse_args()
    
    backup = NewsBackup()
    await backup.initialize()
    
    if args.action == 'create':
        backup_path = await backup.create_backup(args.name)
        print(f"Backup created: {backup_path}")
        
    elif args.action == 'restore':
        if not args.name:
            print("Error: --name required for restore action")
            return
            
        success = await backup.restore_backup(args.name)
        if success:
            print("Backup restored successfully")
        else:
            print("Failed to restore backup")
            
    elif args.action == 'list':
        backups = backup.list_backups()
        if backups:
            print("\nAvailable Backups:")
            print("-" * 80)
            for backup_info in backups:
                print(f"Name: {backup_info['name']}")
                print(f"File: {backup_info['filename']}")
                print(f"Created: {backup_info['created_at']}")
                print(f"Size: {backup_info['size']} bytes")
                print(f"Articles: {backup_info['article_count']}")
                print(f"Sources: {backup_info['source_count']}")
                print("-" * 80)
        else:
            print("No backups found")
            
    elif args.action == 'delete':
        if not args.name:
            print("Error: --name required for delete action")
            return
            
        success = backup.delete_backup(args.name)
        if success:
            print("Backup deleted successfully")
        else:
            print("Failed to delete backup")

if __name__ == "__main__":
    asyncio.run(main())
