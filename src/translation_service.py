#!/usr/bin/env python3
"""
Translation Service for News Automation
Handles language detection and translation of news articles
"""

import logging
import asyncio
from typing import Optional, Dict, Any
from googletrans import Translator, LANGUAGES
from langdetect import detect, LangDetectException
import re

logger = logging.getLogger(__name__)

class TranslationService:
    """Service for detecting and translating news articles"""
    
    def __init__(self):
        self.translator = Translator()
        self.supported_languages = LANGUAGES
        self.target_language = 'en'  # English
        
    async def detect_language(self, text: str) -> Optional[str]:
        """
        Detect the language of the given text
        
        Args:
            text: Text to detect language for
            
        Returns:
            Language code (e.g., 'en', 'es', 'fr') or None if detection fails
        """
        try:
            # Clean text for better detection
            clean_text = self._clean_text_for_detection(text)
            if len(clean_text) < 10:  # Too short for reliable detection
                return None
                
            detected_lang = detect(clean_text)
            logger.debug(f"Detected language: {detected_lang} for text: {clean_text[:50]}...")
            return detected_lang
            
        except LangDetectException as e:
            logger.warning(f"Language detection failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Error in language detection: {e}")
            return None
    
    async def translate_text(self, text: str, source_lang: str = None, target_lang: str = 'en') -> Dict[str, Any]:
        """
        Translate text from source language to target language
        
        Args:
            text: Text to translate
            source_lang: Source language code (auto-detect if None)
            target_lang: Target language code (default: 'en')
            
        Returns:
            Dictionary with translation results
        """
        try:
            if not text or len(text.strip()) < 5:
                return {
                    'success': False,
                    'error': 'Text too short for translation',
                    'original_text': text,
                    'translated_text': text,
                    'source_language': source_lang,
                    'target_language': target_lang
                }
            
            # Clean text for translation
            clean_text = self._clean_text_for_translation(text)
            
            # Perform translation
            result = self.translator.translate(
                clean_text, 
                src=source_lang, 
                dest=target_lang
            )
            
            return {
                'success': True,
                'original_text': text,
                'translated_text': result.text,
                'source_language': result.src,
                'target_language': result.dest,
                'confidence': getattr(result, 'confidence', None)
            }
            
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'original_text': text,
                'translated_text': text,
                'source_language': source_lang,
                'target_language': target_lang
            }
    
    async def translate_article(self, article: Dict[str, Any]) -> Dict[str, Any]:
        """
        Translate an entire article if it's not in English
        
        Args:
            article: Article dictionary with title, content, etc.
            
        Returns:
            Updated article with translations
        """
        try:
            # Combine title and content for language detection
            full_text = f"{article.get('title', '')} {article.get('content', '')}"
            
            # Detect language
            detected_lang = await self.detect_language(full_text)
            
            if not detected_lang:
                logger.warning(f"Could not detect language for article: {article.get('title', 'Unknown')}")
                return article
            
            # If already in English, return as is
            if detected_lang == 'en':
                article['language'] = 'en'
                article['translation_status'] = 'original'
                return article
            
            # Translate title
            title_result = await self.translate_text(
                article.get('title', ''), 
                source_lang=detected_lang
            )
            
            # Translate content/summary
            content_result = await self.translate_text(
                article.get('content', ''), 
                source_lang=detected_lang
            )
            
            # Update article with translations
            article['language'] = detected_lang
            article['translation_status'] = 'translated'
            article['original_title'] = article.get('title', '')
            article['original_content'] = article.get('content', '')
            
            if title_result['success']:
                article['title'] = title_result['translated_text']
            
            if content_result['success']:
                article['content'] = content_result['translated_text']
            
            # Add translation metadata
            article['translation_metadata'] = {
                'source_language': detected_lang,
                'target_language': 'en',
                'title_translation_success': title_result['success'],
                'content_translation_success': content_result['success']
            }
            
            logger.info(f"Translated article from {detected_lang} to English: {article.get('title', 'Unknown')[:50]}...")
            return article
            
        except Exception as e:
            logger.error(f"Error translating article: {e}")
            article['translation_status'] = 'failed'
            article['translation_error'] = str(e)
            return article
    
    def _clean_text_for_detection(self, text: str) -> str:
        """Clean text for better language detection"""
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _clean_text_for_translation(self, text: str) -> str:
        """Clean text for better translation"""
        # Remove HTML tags but preserve structure
        text = re.sub(r'<[^>]+>', ' ', text)
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '[URL]', text)
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def get_language_name(self, lang_code: str) -> str:
        """Get human-readable language name from code"""
        return self.supported_languages.get(lang_code, lang_code)
    
    def is_supported_language(self, lang_code: str) -> bool:
        """Check if language is supported for translation"""
        return lang_code in self.supported_languages

# Global instance
translation_service = TranslationService()
