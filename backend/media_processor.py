# Media Processing Module
# Handles YouTube transcripts, audio transcription, and PDF extraction
import logging
from typing import Optional, Dict
from youtube_transcript_api import YouTubeTranscriptApi
from yt_dlp import YoutubeDL
import PyPDF2
import re
from pathlib import Path

logger = logging.getLogger(__name__)

class MediaProcessor:
    """Process different media types for knowledge extraction"""
    
    def extract_youtube_transcript(self, url: str) -> Optional[str]:
        """Extract transcript from YouTube video"""
        try:
            # Extract video ID from various YouTube URL formats
            video_id = self._extract_video_id(url)
            if not video_id:
                return None
            
            # Get transcript
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id, languages=['pt', 'en'])
            
            # Combine transcript segments
            full_transcript = ' '.join([entry['text'] for entry in transcript_list])
            
            logger.info(f"✅ Extracted YouTube transcript: {len(full_transcript)} chars")
            return full_transcript
        
        except Exception as e:
            logger.error(f"❌ Error extracting YouTube transcript: {e}")
            return None
    
    def _extract_video_id(self, url: str) -> Optional[str]:
        """Extract video ID from YouTube URL"""
        patterns = [
            r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',  # youtube.com/watch?v=ID
            r'youtu\.be\/([0-9A-Za-z_-]{11})',    # youtu.be/ID
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None
    
    def extract_pdf_text(self, file_path: str) -> Optional[str]:
        """Extract text from PDF file"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Extract text from all pages
                text_parts = []
                for page in pdf_reader.pages:
                    text_parts.append(page.extract_text())
                
                full_text = '\n'.join(text_parts)
                
                logger.info(f"✅ Extracted PDF text: {len(full_text)} chars from {len(pdf_reader.pages)} pages")
                return full_text
        
        except Exception as e:
            logger.error(f"❌ Error extracting PDF text: {e}")
            return None
    
    def get_video_metadata(self, url: str) -> Optional[Dict]:
        """Get video metadata using yt-dlp"""
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': True,
            }
            
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                return {
                    'title': info.get('title'),
                    'description': info.get('description'),
                    'duration': info.get('duration'),
                    'uploader': info.get('uploader'),
                    'upload_date': info.get('upload_date'),
                }
        
        except Exception as e:
            logger.error(f"❌ Error getting video metadata: {e}")
            return None

# Global instance
media_processor = MediaProcessor()
