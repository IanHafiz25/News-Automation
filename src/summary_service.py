#!/usr/bin/env python3
"""
Enhanced Summary Service for News Automation
Creates detailed and comprehensive summaries of news articles
"""

import logging
import re
from typing import Dict, Any, List, Optional
from datetime import datetime
import asyncio

logger = logging.getLogger(__name__)

class SummaryService:
    """Service for creating enhanced article summaries"""
    
    def __init__(self):
        self.max_summary_length = 500
        self.min_summary_length = 100
        
    async def create_detailed_summary(self, article: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a detailed summary of the article
        
        Args:
            article: Article dictionary with title, content, etc.
            
        Returns:
            Enhanced article with detailed summary
        """
        try:
            title = article.get('title', '')
            content = article.get('content', '')
            source = article.get('source', 'Unknown')
            published_date = article.get('published_date', '')
            category = article.get('category', 'General')
            
            # Create enhanced summary
            summary = await self._generate_summary(title, content, source, published_date, category)
            
            # Add summary to article
            article['detailed_summary'] = summary
            article['summary_length'] = len(summary)
            article['summary_created_at'] = datetime.now().isoformat()
            
            return article
            
        except Exception as e:
            logger.error(f"Error creating detailed summary: {e}")
            # Fallback to simple summary
            article['detailed_summary'] = self._create_fallback_summary(article)
            return article
    
    async def _generate_summary(self, title: str, content: str, source: str, published_date: str, category: str) -> str:
        """Generate a detailed summary from article components"""
        
        # Extract key information
        key_points = self._extract_key_points(content)
        location_info = self._extract_location_info(title, content)
        people_mentioned = self._extract_people_mentioned(title, content)
        numbers_facts = self._extract_numbers_facts(content)
        
        # Build comprehensive summary
        summary_parts = []
        
        # Opening with context
        summary_parts.append(f"📰 **{title}**")
        
        # Source and date context
        if published_date:
            formatted_date = self._format_date(published_date)
            summary_parts.append(f"📅 Published: {formatted_date} | 📡 Source: {source}")
        else:
            summary_parts.append(f"📡 Source: {source}")
        
        # Category context
        summary_parts.append(f"🏷️ Category: {category}")
        
        # Location context
        if location_info:
            summary_parts.append(f"📍 Location: {', '.join(location_info)}")
        
        # Key points
        if key_points:
            summary_parts.append("\n🔍 **Key Points:**")
            for i, point in enumerate(key_points[:3], 1):  # Top 3 points
                summary_parts.append(f"   {i}. {point}")
        
        # People mentioned
        if people_mentioned:
            summary_parts.append(f"\n👥 **Key People:** {', '.join(people_mentioned[:3])}")
        
        # Numbers and facts
        if numbers_facts:
            summary_parts.append(f"\n📊 **Key Facts:** {', '.join(numbers_facts[:2])}")
        
        # Main content summary
        content_summary = self._summarize_content(content)
        if content_summary:
            summary_parts.append(f"\n📝 **Summary:** {content_summary}")
        
        # Impact and implications
        impact = self._assess_impact(title, content, category)
        if impact:
            summary_parts.append(f"\n💡 **Impact:** {impact}")
        
        # Join all parts
        full_summary = "\n".join(summary_parts)
        
        # Ensure proper length
        if len(full_summary) > self.max_summary_length:
            full_summary = full_summary[:self.max_summary_length] + "..."
        elif len(full_summary) < self.min_summary_length:
            full_summary = self._create_fallback_summary({
                'title': title,
                'content': content,
                'source': source,
                'category': category
            })
        
        return full_summary
    
    def _extract_key_points(self, content: str) -> List[str]:
        """Extract key points from content"""
        if not content:
            return []
        
        # Split into sentences
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        # Look for sentences with key indicators
        key_indicators = [
            'announced', 'revealed', 'confirmed', 'reported', 'declared',
            'launched', 'introduced', 'unveiled', 'proposed', 'approved',
            'rejected', 'failed', 'succeeded', 'increased', 'decreased',
            'rising', 'falling', 'growing', 'declining', 'breaking'
        ]
        
        key_points = []
        for sentence in sentences:
            if any(indicator in sentence.lower() for indicator in key_indicators):
                key_points.append(sentence)
        
        return key_points[:5]  # Top 5 key points
    
    def _extract_location_info(self, title: str, content: str) -> List[str]:
        """Extract location information"""
        locations = []
        text = f"{title} {content}".lower()
        
        # Common location patterns
        location_patterns = [
            r'\b(?:in|at|from|to)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b',
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:city|state|country|region|province)\b',
            r'\b(?:New York|Los Angeles|London|Paris|Tokyo|Beijing|Moscow|Berlin|Rome|Madrid|Amsterdam|Stockholm|Oslo|Copenhagen|Helsinki|Warsaw|Prague|Vienna|Budapest|Athens|Lisbon|Dublin|Brussels|Luxembourg|Zurich|Geneva|Bern|Vienna|Bratislava|Ljubljana|Zagreb|Bucharest|Sofia|Sarajevo|Podgorica|Skopje|Tirana|Pristina|Valletta|Nicosia|Reykjavik)\b'
        ]
        
        for pattern in location_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            locations.extend(matches)
        
        # Remove duplicates and common false positives
        locations = list(set(locations))
        false_positives = ['the', 'and', 'or', 'but', 'for', 'with', 'by', 'from', 'to', 'in', 'on', 'at']
        locations = [loc for loc in locations if loc.lower() not in false_positives]
        
        return locations[:3]  # Top 3 locations
    
    def _extract_people_mentioned(self, title: str, content: str) -> List[str]:
        """Extract people mentioned in the article"""
        people = []
        text = f"{title} {content}"
        
        # Pattern for names (Title + First + Last)
        name_patterns = [
            r'\b(?:Mr|Ms|Mrs|Dr|Prof|President|Prime Minister|Minister|CEO|Director|Chairman|Governor|Mayor)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)\b',
            r'\b([A-Z][a-z]+\s+[A-Z][a-z]+)\s+(?:said|announced|confirmed|reported|declared|stated|explained|added|noted|mentioned)\b'
        ]
        
        for pattern in name_patterns:
            matches = re.findall(pattern, text)
            people.extend(matches)
        
        # Remove duplicates
        people = list(set(people))
        return people[:5]  # Top 5 people
    
    def _extract_numbers_facts(self, content: str) -> List[str]:
        """Extract numerical facts and statistics"""
        facts = []
        
        # Patterns for numbers with context
        number_patterns = [
            r'\$[\d,]+(?:\.\d+)?\s*(?:million|billion|trillion)?',
            r'\b\d+(?:,\d{3})*(?:\.\d+)?\s*(?:percent|%|people|users|customers|companies|countries|years|months|days|hours|minutes|seconds)\b',
            r'\b(?:increased|decreased|rose|fell|grew|dropped|jumped|surged|plummeted)\s+(?:by\s+)?\d+(?:\.\d+)?\s*(?:percent|%)\b',
            r'\b(?:up|down|from|to)\s+\d+(?:,\d{3})*(?:\.\d+)?\s*(?:to|from)\s+\d+(?:,\d{3})*(?:\.\d+)?\b'
        ]
        
        for pattern in number_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            facts.extend(matches)
        
        return facts[:3]  # Top 3 facts
    
    def _summarize_content(self, content: str) -> str:
        """Create a concise summary of the main content"""
        if not content:
            return ""
        
        # Take first few sentences that are substantial
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 30]
        
        if not sentences:
            return content[:200] + "..." if len(content) > 200 else content
        
        # Combine first 2-3 substantial sentences
        summary_sentences = sentences[:2]
        summary = '. '.join(summary_sentences)
        
        if not summary.endswith('.'):
            summary += '.'
        
        return summary
    
    def _assess_impact(self, title: str, content: str, category: str) -> str:
        """Assess the potential impact of the news"""
        text = f"{title} {content}".lower()
        
        # High impact indicators
        high_impact = ['breaking', 'urgent', 'crisis', 'emergency', 'disaster', 'attack', 'war', 'conflict', 'pandemic', 'recession', 'depression']
        medium_impact = ['significant', 'major', 'important', 'key', 'critical', 'essential', 'vital', 'crucial']
        low_impact = ['minor', 'small', 'local', 'regional', 'routine', 'regular', 'normal']
        
        if any(word in text for word in high_impact):
            return "High impact - This news could have significant global or national consequences."
        elif any(word in text for word in medium_impact):
            return "Medium impact - This news is important and worth monitoring."
        elif any(word in text for word in low_impact):
            return "Low impact - This news has limited scope and impact."
        else:
            return "Standard impact - This news provides important information in its category."
    
    def _format_date(self, date_str: str) -> str:
        """Format date string for better readability"""
        try:
            # Try to parse and format the date
            from dateutil import parser
            parsed_date = parser.parse(date_str)
            return parsed_date.strftime("%B %d, %Y at %I:%M %p")
        except:
            return date_str
    
    def _create_fallback_summary(self, article: Dict[str, Any]) -> str:
        """Create a simple fallback summary"""
        title = article.get('title', 'Untitled')
        source = article.get('source', 'Unknown Source')
        category = article.get('category', 'General')
        
        return f"📰 **{title}**\n📡 Source: {source}\n🏷️ Category: {category}\n\n{article.get('content', 'No content available')[:200]}..."
    
    async def create_email_summary(self, articles: List[Dict[str, Any]], category: str = None) -> str:
        """Create a comprehensive email summary for multiple articles"""
        if not articles:
            return "No articles available for summary."
        
        summary_parts = []
        
        # Header
        if category:
            summary_parts.append(f"# 📧 {category} News Summary")
        else:
            summary_parts.append("# 📧 Daily News Summary")
        
        summary_parts.append(f"📅 {datetime.now().strftime('%B %d, %Y')}")
        summary_parts.append(f"📊 Total Articles: {len(articles)}")
        summary_parts.append("")
        
        # Group by category if no specific category
        if not category:
            categories = {}
            for article in articles:
                cat = article.get('category', 'General')
                if cat not in categories:
                    categories[cat] = []
                categories[cat].append(article)
            
            for cat, cat_articles in categories.items():
                summary_parts.append(f"## 🏷️ {cat} ({len(cat_articles)} articles)")
                for article in cat_articles[:3]:  # Top 3 per category
                    summary_parts.append(f"### {article.get('title', 'Untitled')}")
                    summary_parts.append(f"📡 {article.get('source', 'Unknown')}")
                    if article.get('detailed_summary'):
                        summary_parts.append(article['detailed_summary'])
                    summary_parts.append("")
        else:
            # Single category summary
            for i, article in enumerate(articles[:10], 1):  # Top 10 articles
                summary_parts.append(f"## {i}. {article.get('title', 'Untitled')}")
                summary_parts.append(f"📡 {article.get('source', 'Unknown')}")
                if article.get('detailed_summary'):
                    summary_parts.append(article['detailed_summary'])
                summary_parts.append("")
        
        return "\n".join(summary_parts)

# Global instance
summary_service = SummaryService()
