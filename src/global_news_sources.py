#!/usr/bin/env python3
"""
Global News Sources Configuration
Comprehensive list of news sources from around the world
"""

from typing import List, Dict, Any

# Global news sources organized by region and language
GLOBAL_NEWS_SOURCES = [
    # English Sources
    {
        "name": "BBC News",
        "url": "https://feeds.bbci.co.uk/news/rss.xml",
        "type": "rss",
        "language": "en",
        "region": "UK",
        "category": "General",
        "enabled": True
    },
    {
        "name": "CNN",
        "url": "https://rss.cnn.com/rss/edition.rss",
        "type": "rss",
        "language": "en",
        "region": "USA",
        "category": "General",
        "enabled": True
    },
    {
        "name": "Reuters",
        "url": "https://feeds.reuters.com/reuters/topNews",
        "type": "rss",
        "language": "en",
        "region": "Global",
        "category": "General",
        "enabled": True
    },
    {
        "name": "The Guardian",
        "url": "https://www.theguardian.com/world/rss",
        "type": "rss",
        "language": "en",
        "region": "UK",
        "category": "General",
        "enabled": True
    },
    {
        "name": "Al Jazeera English",
        "url": "https://www.aljazeera.com/xml/rss/all.xml",
        "type": "rss",
        "language": "en",
        "region": "Middle East",
        "category": "General",
        "enabled": True
    },
    {
        "name": "Associated Press",
        "url": "https://feeds.apnews.com/rss/apf-topnews",
        "type": "rss",
        "language": "en",
        "region": "USA",
        "category": "General",
        "enabled": True
    },
    
    # Asian Sources (English)
    {
        "name": "The Star Malaysia",
        "url": "https://www.thestar.com.my/rss/News/",
        "type": "rss",
        "language": "en",
        "region": "Malaysia",
        "category": "General",
        "enabled": True
    },
    {
        "name": "New Straits Times",
        "url": "https://www.nst.com.my/rss.xml",
        "type": "rss",
        "language": "en",
        "region": "Malaysia",
        "category": "General",
        "enabled": True
    },
    {
        "name": "South China Morning Post",
        "url": "https://www.scmp.com/rss/91/feed",
        "type": "rss",
        "language": "en",
        "region": "Hong Kong",
        "category": "General",
        "enabled": True
    },
    {
        "name": "The Japan Times",
        "url": "https://www.japantimes.co.jp/rss/news/",
        "type": "rss",
        "language": "en",
        "region": "Japan",
        "category": "General",
        "enabled": True
    },
    {
        "name": "The Korea Herald",
        "url": "http://www.koreaherald.com/rss/S1.xml",
        "type": "rss",
        "language": "en",
        "region": "South Korea",
        "category": "General",
        "enabled": True
    },
    {
        "name": "The Straits Times",
        "url": "https://www.straitstimes.com/news/singapore/rss.xml",
        "type": "rss",
        "language": "en",
        "region": "Singapore",
        "category": "General",
        "enabled": True
    },
    
    # European Sources (Non-English - will be translated)
    {
        "name": "Le Monde",
        "url": "https://www.lemonde.fr/rss/une.xml",
        "type": "rss",
        "language": "fr",
        "region": "France",
        "category": "General",
        "enabled": True
    },
    {
        "name": "Der Spiegel",
        "url": "https://www.spiegel.de/schlagzeilen/index.rss",
        "type": "rss",
        "language": "de",
        "region": "Germany",
        "category": "General",
        "enabled": True
    },
    {
        "name": "El País",
        "url": "https://feeds.elpais.com/mrss-s/pages/ep/site/elpais.com/portada",
        "type": "rss",
        "language": "es",
        "region": "Spain",
        "category": "General",
        "enabled": True
    },
    {
        "name": "La Repubblica",
        "url": "https://www.repubblica.it/rss/homepage/rss2.0.xml",
        "type": "rss",
        "language": "it",
        "region": "Italy",
        "category": "General",
        "enabled": True
    },
    {
        "name": "De Volkskrant",
        "url": "https://www.volkskrant.nl/nieuws-achtergrond/rss.xml",
        "type": "rss",
        "language": "nl",
        "region": "Netherlands",
        "category": "General",
        "enabled": True
    },
    {
        "name": "Aftonbladet",
        "url": "https://www.aftonbladet.se/rss.xml",
        "type": "rss",
        "language": "sv",
        "region": "Sweden",
        "category": "General",
        "enabled": True
    },
    {
        "name": "Dagens Nyheter",
        "url": "https://www.dn.se/rss/",
        "type": "rss",
        "language": "sv",
        "region": "Sweden",
        "category": "General",
        "enabled": True
    },
    {
        "name": "VG",
        "url": "https://www.vg.no/rss/feed/forsiden/?format=rss",
        "type": "rss",
        "language": "no",
        "region": "Norway",
        "category": "General",
        "enabled": True
    },
    {
        "name": "Politiken",
        "url": "https://politiken.dk/rss/",
        "type": "rss",
        "language": "da",
        "region": "Denmark",
        "category": "General",
        "enabled": True
    },
    {
        "name": "Helsingin Sanomat",
        "url": "https://www.hs.fi/rss/",
        "type": "rss",
        "language": "fi",
        "region": "Finland",
        "category": "General",
        "enabled": True
    },
    
    # Asian Sources (Non-English - will be translated)
    {
        "name": "Xinhua News",
        "url": "http://www.xinhuanet.com/english/rss/worldrss.xml",
        "type": "rss",
        "language": "en",  # Xinhua has English version
        "region": "China",
        "category": "General",
        "enabled": True
    },
    {
        "name": "People's Daily",
        "url": "http://en.people.cn/rss/world.xml",
        "type": "rss",
        "language": "en",  # People's Daily has English version
        "region": "China",
        "category": "General",
        "enabled": True
    },
    {
        "name": "NHK World",
        "url": "https://www3.nhk.or.jp/nhkworld/en/news/rss.xml",
        "type": "rss",
        "language": "en",  # NHK World is in English
        "region": "Japan",
        "category": "General",
        "enabled": True
    },
    {
        "name": "Yonhap News",
        "url": "https://en.yna.co.kr/rss/news.xml",
        "type": "rss",
        "language": "en",  # Yonhap has English version
        "region": "South Korea",
        "category": "General",
        "enabled": True
    },
    
    # Middle East & Africa
    {
        "name": "Al Arabiya",
        "url": "https://english.alarabiya.net/rss.xml",
        "type": "rss",
        "language": "en",
        "region": "Middle East",
        "category": "General",
        "enabled": True
    },
    {
        "name": "Gulf News",
        "url": "https://gulfnews.com/rss",
        "type": "rss",
        "language": "en",
        "region": "UAE",
        "category": "General",
        "enabled": True
    },
    {
        "name": "The National",
        "url": "https://www.thenational.ae/rss",
        "type": "rss",
        "language": "en",
        "region": "UAE",
        "category": "General",
        "enabled": True
    },
    
    # Americas
    {
        "name": "Globo",
        "url": "https://g1.globo.com/rss/g1/",
        "type": "rss",
        "language": "pt",
        "region": "Brazil",
        "category": "General",
        "enabled": True
    },
    {
        "name": "Clarín",
        "url": "https://www.clarin.com/rss/",
        "type": "rss",
        "language": "es",
        "region": "Argentina",
        "category": "General",
        "enabled": True
    },
    {
        "name": "El Universal",
        "url": "https://www.eluniversal.com.mx/rss.xml",
        "type": "rss",
        "language": "es",
        "region": "Mexico",
        "category": "General",
        "enabled": True
    },
    {
        "name": "The Globe and Mail",
        "url": "https://www.theglobeandmail.com/rss/",
        "type": "rss",
        "language": "en",
        "region": "Canada",
        "category": "General",
        "enabled": True
    },
    
    # Technology & Business Sources
    {
        "name": "TechCrunch",
        "url": "https://techcrunch.com/feed/",
        "type": "rss",
        "language": "en",
        "region": "Global",
        "category": "Technology",
        "enabled": True
    },
    {
        "name": "Ars Technica",
        "url": "https://feeds.arstechnica.com/arstechnica/index/",
        "type": "rss",
        "language": "en",
        "region": "Global",
        "category": "Technology",
        "enabled": True
    },
    {
        "name": "MIT Technology Review",
        "url": "https://www.technologyreview.com/feed/",
        "type": "rss",
        "language": "en",
        "region": "Global",
        "category": "Technology",
        "enabled": True
    },
    {
        "name": "Wired",
        "url": "https://www.wired.com/feed/rss",
        "type": "rss",
        "language": "en",
        "region": "Global",
        "category": "Technology",
        "enabled": True
    },
    {
        "name": "Bloomberg",
        "url": "https://feeds.bloomberg.com/markets/news.rss",
        "type": "rss",
        "language": "en",
        "region": "Global",
        "category": "Business & Finance",
        "enabled": True
    },
    {
        "name": "Financial Times",
        "url": "https://www.ft.com/rss/home",
        "type": "rss",
        "language": "en",
        "region": "Global",
        "category": "Business & Finance",
        "enabled": True
    },
    {
        "name": "Wall Street Journal",
        "url": "https://feeds.a.dj.com/rss/RSSWorldNews.xml",
        "type": "rss",
        "language": "en",
        "region": "Global",
        "category": "Business & Finance",
        "enabled": True
    },
    
    # Science & Health
    {
        "name": "Nature News",
        "url": "https://www.nature.com/nature.rss",
        "type": "rss",
        "language": "en",
        "region": "Global",
        "category": "Health & Science",
        "enabled": True
    },
    {
        "name": "Science Daily",
        "url": "https://www.sciencedaily.com/rss/all.xml",
        "type": "rss",
        "language": "en",
        "region": "Global",
        "category": "Health & Science",
        "enabled": True
    },
    {
        "name": "Medical News Today",
        "url": "https://www.medicalnewstoday.com/rss",
        "type": "rss",
        "language": "en",
        "region": "Global",
        "category": "Health & Science",
        "enabled": True
    }
]

def get_global_sources() -> List[Dict[str, Any]]:
    """Get all global news sources"""
    return GLOBAL_NEWS_SOURCES

def get_sources_by_region(region: str) -> List[Dict[str, Any]]:
    """Get sources filtered by region"""
    return [source for source in GLOBAL_NEWS_SOURCES if source.get('region') == region]

def get_sources_by_language(language: str) -> List[Dict[str, Any]]:
    """Get sources filtered by language"""
    return [source for source in GLOBAL_NEWS_SOURCES if source.get('language') == language]

def get_sources_by_category(category: str) -> List[Dict[str, Any]]:
    """Get sources filtered by category"""
    return [source for source in GLOBAL_NEWS_SOURCES if source.get('category') == category]

def get_enabled_sources() -> List[Dict[str, Any]]:
    """Get only enabled sources"""
    return [source for source in GLOBAL_NEWS_SOURCES if source.get('enabled', True)]

def get_translation_required_sources() -> List[Dict[str, Any]]:
    """Get sources that require translation (non-English)"""
    return [source for source in GLOBAL_NEWS_SOURCES if source.get('language') != 'en' and source.get('enabled', True)]

def get_english_sources() -> List[Dict[str, Any]]:
    """Get English language sources"""
    return [source for source in GLOBAL_NEWS_SOURCES if source.get('language') == 'en' and source.get('enabled', True)]

# Statistics
def get_source_statistics() -> Dict[str, Any]:
    """Get statistics about news sources"""
    total_sources = len(GLOBAL_NEWS_SOURCES)
    enabled_sources = len(get_enabled_sources())
    english_sources = len(get_english_sources())
    translation_required = len(get_translation_required_sources())
    
    regions = {}
    languages = {}
    categories = {}
    
    for source in GLOBAL_NEWS_SOURCES:
        region = source.get('region', 'Unknown')
        language = source.get('language', 'Unknown')
        category = source.get('category', 'Unknown')
        
        regions[region] = regions.get(region, 0) + 1
        languages[language] = languages.get(language, 0) + 1
        categories[category] = categories.get(category, 0) + 1
    
    return {
        'total_sources': total_sources,
        'enabled_sources': enabled_sources,
        'english_sources': english_sources,
        'translation_required': translation_required,
        'regions': regions,
        'languages': languages,
        'categories': categories
    }
