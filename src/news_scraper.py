#!/usr/bin/env python3
"""
News Scraper Module
Handles scraping news from various sources including RSS feeds and web scraping
"""

import asyncio
import aiohttp
import feedparser
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse
import hashlib
from .translation_service import translation_service
from .summary_service import summary_service

logger = logging.getLogger(__name__)

class NewsScraper:
    """Main news scraper class"""
    
    def __init__(self):
        self.session = None
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            headers={'User-Agent': self.user_agent},
            timeout=aiohttp.ClientTimeout(total=30)
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
            
    async def scrape_rss_feed(self, feed_url: str, source_name: str) -> List[Dict[str, Any]]:
        """Scrape articles from an RSS feed"""
        articles = []
        
        try:
            logger.info(f"Scraping RSS feed: {feed_url}")
            
            async with self.session.get(feed_url) as response:
                if response.status == 200:
                    content = await response.text()
                    feed = feedparser.parse(content)
                    
                    for entry in feed.entries:
                        article = await self._process_rss_entry(entry, source_name, feed_url)
                        if article:
                            articles.append(article)
                            
                    logger.info(f"Scraped {len(articles)} articles from {source_name}")
                else:
                    logger.error(f"Failed to fetch RSS feed {feed_url}: {response.status}")
                    
        except Exception as e:
            logger.error(f"Error scraping RSS feed {feed_url}: {str(e)}")
            
        return articles
        
    async def _process_rss_entry(self, entry: Any, source_name: str, feed_url: str) -> Optional[Dict[str, Any]]:
        """Process a single RSS entry into an article"""
        try:
            # Extract basic information
            title = getattr(entry, 'title', '').strip()
            link = getattr(entry, 'link', '')
            description = getattr(entry, 'description', '')
            published = getattr(entry, 'published_parsed', None)
            
            if not title or not link:
                return None
                
            # Generate unique ID
            article_id = hashlib.md5(f"{source_name}_{title}_{link}".encode()).hexdigest()
            
            # Parse published date
            published_date = None
            if published:
                try:
                    published_date = datetime(*published[:6], tzinfo=timezone.utc)
                except:
                    published_date = datetime.now(timezone.utc)
            else:
                published_date = datetime.now(timezone.utc)
                
            # Extract content if available
            content = description
            if hasattr(entry, 'content') and entry.content:
                content = entry.content[0].value if isinstance(entry.content, list) else str(entry.content)
                
            # Clean HTML content
            content = self._clean_html_content(content)
            
            # Extract category/tags with enhanced categorization
            category = self._extract_enhanced_category(entry, title, content, link)
            
            return {
                'id': article_id,
                'title': title,
                'content': content,
                'url': link,
                'source': source_name,
                'source_url': feed_url,
                'published': published_date.isoformat(),
                'category': category,
                'scraped_at': datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error processing RSS entry: {str(e)}")
            return None
            
    async def scrape_web_article(self, url: str, source_name: str) -> Optional[Dict[str, Any]]:
        """Scrape a full article from a web page"""
        try:
            logger.info(f"Scraping web article: {url}")
            
            async with self.session.get(url) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Extract article content
                    title = self._extract_title(soup)
                    content = self._extract_content(soup)
                    published = self._extract_published_date(soup)
                    
                    if not title or not content:
                        return None
                        
                    # Generate unique ID
                    article_id = hashlib.md5(f"{source_name}_{title}_{url}".encode()).hexdigest()
                    
                    return {
                        'id': article_id,
                        'title': title,
                        'content': content,
                        'url': url,
                        'source': source_name,
                        'published': published.isoformat() if published else datetime.now(timezone.utc).isoformat(),
                        'category': self._extract_enhanced_category_from_content(title, content, url),
                        'scraped_at': datetime.now(timezone.utc).isoformat()
                    }
                else:
                    logger.error(f"Failed to fetch article {url}: {response.status}")
                    
        except Exception as e:
            logger.error(f"Error scraping web article {url}: {str(e)}")
            
        return None
        
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract article title from HTML"""
        # Try various title selectors
        title_selectors = [
            'h1.article-title',
            'h1.headline',
            'h1.title',
            'h1',
            '.article-header h1',
            '.headline h1',
            'title'
        ]
        
        for selector in title_selectors:
            title_elem = soup.select_one(selector)
            if title_elem:
                return title_elem.get_text().strip()
                
        return ""
        
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract article content from HTML"""
        # Try various content selectors
        content_selectors = [
            '.article-content',
            '.article-body',
            '.story-body',
            '.entry-content',
            '.post-content',
            'article',
            '.content'
        ]
        
        for selector in content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                # Remove script and style elements
                for script in content_elem(["script", "style"]):
                    script.decompose()
                    
                return content_elem.get_text().strip()
                
        return ""
        
    def _extract_published_date(self, soup: BeautifulSoup) -> Optional[datetime]:
        """Extract published date from HTML"""
        # Try various date selectors
        date_selectors = [
            'time[datetime]',
            '.published-date',
            '.article-date',
            '.date',
            'meta[property="article:published_time"]'
        ]
        
        for selector in date_selectors:
            date_elem = soup.select_one(selector)
            if date_elem:
                if date_elem.name == 'meta':
                    date_str = date_elem.get('content', '')
                else:
                    date_str = date_elem.get('datetime') or date_elem.get_text()
                    
                if date_str:
                    try:
                        # Try to parse the date
                        from dateutil import parser
                        return parser.parse(date_str)
                    except:
                        continue
                        
        return None
        
    def _extract_enhanced_category(self, entry: Any, title: str, content: str, url: str) -> str:
        """Extract enhanced category from RSS entry with specific tech categories"""
        # Combine title, content, and URL for better categorization
        text_to_analyze = f"{title} {content} {url}".lower()
        
        # AI and Machine Learning keywords (more specific)
        ai_keywords = ['artificial intelligence', 'machine learning', 'neural network', 
                      'deep learning', 'chatgpt', 'openai', 'gpt-', 'llm', 'generative ai', 
                      'automation', 'robotics', 'algorithm', 'nlp', 'computer vision',
                      'ai model', 'ai system', 'ai technology']
        
        # Technology keywords
        tech_keywords = ['technology', 'software', 'hardware', 'computer', 'digital', 
                        'internet', 'web', 'mobile app', 'programming', 'coding', 'developer',
                        'startup', 'innovation', 'cyber', 'security', 'blockchain', 'crypto',
                        'tech company', 'tech industry']
        
        # Business and Finance keywords
        business_keywords = ['business', 'finance', 'economy', 'market', 'stock', 'investment',
                           'banking', 'trading', 'cryptocurrency', 'bitcoin', 'company earnings',
                           'business news', 'financial', 'economic']
        
        # Science keywords
        science_keywords = ['science', 'research', 'study', 'discovery', 'space', 'climate',
                          'environment', 'health', 'medical', 'biology', 'physics', 'chemistry',
                          'scientific', 'research study', 'climate change']
        
        # Politics keywords
        politics_keywords = ['politics', 'government', 'election', 'policy', 'law', 'legal',
                           'parliament', 'minister', 'president', 'vote', 'democracy',
                           'political', 'government policy', 'election result']
        
        # Sports keywords
        sports_keywords = ['sport', 'football', 'soccer', 'basketball', 'tennis', 'olympics',
                         'championship', 'tournament', 'player', 'team', 'match', 'game',
                         'sports news', 'football match', 'basketball game']
        
        # Entertainment keywords
        entertainment_keywords = ['entertainment', 'movie', 'film', 'music', 'celebrity', 'actor',
                                'director', 'show', 'series', 'netflix', 'hollywood', 'award',
                                'entertainment news', 'movie review', 'music album']
        
        # Check for specific categories with more precise matching
        # AI/Tech categories (most specific first)
        ai_score = sum(1 for keyword in ai_keywords if keyword in text_to_analyze)
        tech_score = sum(1 for keyword in tech_keywords if keyword in text_to_analyze)
        business_score = sum(1 for keyword in business_keywords if keyword in text_to_analyze)
        science_score = sum(1 for keyword in science_keywords if keyword in text_to_analyze)
        politics_score = sum(1 for keyword in politics_keywords if keyword in text_to_analyze)
        sports_score = sum(1 for keyword in sports_keywords if keyword in text_to_analyze)
        entertainment_score = sum(1 for keyword in entertainment_keywords if keyword in text_to_analyze)
        
        # Return category with highest score, but require at least 1 match
        scores = {
            'AI & Machine Learning': ai_score,
            'Technology': tech_score,
            'Business & Finance': business_score,
            'Science & Research': science_score,
            'Politics': politics_score,
            'Sports': sports_score,
            'Entertainment': entertainment_score
        }
        
        # Find category with highest score
        best_category = max(scores, key=scores.get)
        best_score = scores[best_category]
        
        # Only return specific category if score > 0, otherwise use URL-based categorization
        if best_score > 0:
            return best_category
        
        # Fallback to URL-based categorization
        return self._extract_category_from_url(url)
        
    def _extract_enhanced_category_from_content(self, title: str, content: str, url: str) -> str:
        """Extract enhanced category from content analysis"""
        return self._extract_enhanced_category(None, title, content, url)
        
    def _categorize_rss_category(self, category: str) -> str:
        """Categorize RSS category into our enhanced categories"""
        category_lower = category.lower()
        
        if any(word in category_lower for word in ['tech', 'technology', 'science']):
            return "Technology"
        elif any(word in category_lower for word in ['business', 'finance', 'economy']):
            return "Business & Finance"
        elif any(word in category_lower for word in ['politics', 'government']):
            return "Politics"
        elif any(word in category_lower for word in ['sport', 'sports']):
            return "Sports"
        elif any(word in category_lower for word in ['entertainment', 'culture']):
            return "Entertainment"
        else:
            return "General"
        
    def _extract_category_from_url(self, url: str) -> str:
        """Extract category from URL path with enhanced categorization"""
        try:
            path = urlparse(url).path.lower()
            
            # AI and Tech specific paths
            if any(word in path for word in ['/ai/', '/artificial-intelligence/', '/machine-learning/', '/automation/']):
                return "AI & Machine Learning"
            elif any(word in path for word in ['/tech/', '/technology/', '/software/', '/hardware/']):
                return "Technology"
            elif any(word in path for word in ['/business/', '/finance/', '/economy/', '/market/']):
                return "Business & Finance"
            elif any(word in path for word in ['/politics/', '/government/', '/political/']):
                return "Politics"
            elif any(word in path for word in ['/sports/', '/sport/']):
                return "Sports"
            elif any(word in path for word in ['/entertainment/', '/culture/', '/arts/']):
                return "Entertainment"
            elif any(word in path for word in ['/science/', '/research/', '/health/']):
                return "Science & Research"
            else:
                return "General"
        except:
            return "General"
            
    def _clean_html_content(self, content: str) -> str:
        """Clean HTML content and extract text"""
        if not content:
            return ""
            
        # Remove HTML tags
        soup = BeautifulSoup(content, 'html.parser')
        text = soup.get_text()
        
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
        
    async def scrape_all_sources(self, sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Scrape articles from all configured sources"""
        all_articles = []
        
        for source in sources:
            if not source.get('enabled', True):
                continue
                
            source_name = source.get('name', 'Unknown')
            source_url = source.get('url', '')
            source_type = source.get('type', 'rss')
            
            if source_type == 'rss':
                articles = await self.scrape_rss_feed(source_url, source_name)
                all_articles.extend(articles)
            elif source_type == 'web':
                # For web sources, we'd need a list of URLs to scrape
                # This is a placeholder for future implementation
                pass
                
        return all_articles
    
    async def process_articles_with_translation_and_summary(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process articles with translation and enhanced summaries"""
        processed_articles = []
        
        for article in articles:
            try:
                # Step 1: Translate if needed
                translated_article = await translation_service.translate_article(article)
                
                # Step 2: Create enhanced summary
                enhanced_article = await summary_service.create_detailed_summary(translated_article)
                
                processed_articles.append(enhanced_article)
                
            except Exception as e:
                logger.error(f"Error processing article {article.get('title', 'Unknown')}: {e}")
                # Add original article if processing fails
                processed_articles.append(article)
        
        return processed_articles

# Example usage
async def main():
    """Example usage of the news scraper"""
    sources = [
        {
            "name": "BBC News",
            "url": "https://feeds.bbci.co.uk/news/rss.xml",
            "type": "rss",
            "enabled": True
        }
    ]
    
    async with NewsScraper() as scraper:
        articles = await scraper.scrape_all_sources(sources)
        print(f"Scraped {len(articles)} articles")
        for article in articles[:3]:  # Show first 3 articles
            print(f"- {article['title']} ({article['source']}) - {article['category']}")

if __name__ == "__main__":
    asyncio.run(main())