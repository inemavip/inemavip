"""
Telegram Userbot - Real-time Message Capture
Monitors groups and processes new messages automatically
"""
import asyncio
import logging
from datetime import datetime
from pathlib import Path
import sys

# Add backend to path
backend_path = Path(__file__).parent.parent / 'backend'
sys.path.insert(0, str(backend_path))

from telethon import TelegramClient, events
from telethon.tl.types import Message
from config import settings
from database import db
from ai_processor import ai_processor
import json

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Session file
SESSION_NAME = 'telegram_ai_session'


class TelegramUserbot:
    """Telegram userbot for monitoring groups"""
    
    def __init__(self):
        self.client = TelegramClient(
            SESSION_NAME,
            settings.telegram_api_id,
            settings.telegram_api_hash
        )
        self.monitored_groups = set()
    
    async def start(self):
        """Start the userbot"""
        logger.info("Starting Telegram Userbot...")
        
        await self.client.start(phone=settings.telegram_phone)
        
        # Get user info
        me = await self.client.get_me()
        logger.info(f"✅ Connected as: {me.first_name} ({me.phone})")
        
        # Get dialogs (groups)
        logger.info("Fetching groups...")
        dialogs = await self.client.get_dialogs()
        
        for dialog in dialogs:
            if dialog.is_group or dialog.is_channel:
                self.monitored_groups.add(dialog.id)
                logger.info(f"  📁 Monitoring: {dialog.name} (ID: {dialog.id})")
        
        logger.info(f"\\n✅ Monitoring {len(self.monitored_groups)} groups")
        logger.info("🔄 Waiting for new messages...\\n")
    
    async def handle_new_message(self, event):
        """Handle new incoming message"""
        message: Message = event.message
        
        # Only process messages from monitored groups
        if message.chat_id not in self.monitored_groups:
            return
        
        # Get chat info
        chat = await event.get_chat()
        chat_name = getattr(chat, 'title', 'Unknown')
        
        # Log message
        logger.info(f"📩 New message in '{chat_name}'")
        logger.info(f"   Author: {message.sender_id}")
        logger.info(f"   Text: {message.text[:100] if message.text else '[Media]'}...")
        
        # Save to database
        await self.save_message(message, chat_name)
        
        # Process with AI (o1-mini)
        if message.text:  # Only process text messages for now
            try:
                message_data = {
                    'message_id': message.id,
                    'group_name': chat_name,
                    'author_id': message.sender_id,
                    'timestamp': message.date.isoformat(),
                    'content': message.text
                }
                
                # Check for YouTube links and process
                if 'youtube.com' in message.text or 'youtu.be' in message.text:
                    logger.info("   🎥 YouTube link detected, processing...")
                    from media_processor import media_processor
                    
                    # Extract video ID/URL
                    import re
                    youtube_url = re.search(r'(https?://(?:www\.)?(?:youtube\.com|youtu\.be)/[^\s]+)', message.text)
                    
                    if youtube_url:
                        url = youtube_url.group(1)
                        
                        # Get transcript
                        transcript = media_processor.extract_youtube_transcript(url)
                        
                        # Get metadata
                        metadata = media_processor.get_video_metadata(url)
                        
                        if transcript:
                            # Add transcript to message content for AI processing
                            message_data['content'] += f"\n\n[TRANSCRIÇÃO DO VÍDEO]\n{transcript[:2000]}"  # Limit size
                            logger.info(f"   ✅ YouTube transcript added to processing")
                        
                        if metadata:
                            logger.info(f"   ℹ️  Video: {metadata.get('title', 'Unknown')}")
                
                await ai_processor.process_message(message_data)
            except Exception as e:
                logger.error(f"   ❌ AI processing failed: {e}")
    
    async def save_message(self, message: Message, chat_name: str):
        """Save message to PostgreSQL Layer 1"""
        try:
            # Determine content type
            content_type = 'text'
            raw_content = message.text or ''
            
            if message.media:
                content_type = 'media'
            
            # Check for YouTube links
            if 'youtube.com' in raw_content or 'youtu.be' in raw_content:
                content_type = 'youtube'
            
            # Save to database
            with db.get_cursor() as cursor:
                cursor.execute("""
                    INSERT INTO messages 
                    (message_id, chat_id, group_name, timestamp, author_id, 
                     content_type, raw_content, metadata)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (chat_id, message_id) DO NOTHING
                """, (
                    message.id,
                    message.chat_id,
                    chat_name,
                    message.date,
                    message.sender_id,
                    content_type,
                    raw_content,
                    json.dumps({
                        'has_media': message.media is not None,
                        'is_reply': message.is_reply
                    })
                ))
            
            logger.info("   ✅ Saved to database (Layer 1)")
        
        except Exception as e:
            logger.error(f"   ❌ Error saving message: {e}")
    
    async def run_async(self):
        """Run the userbot asynchronously"""
        # Register event handler
        @self.client.on(events.NewMessage())
        async def handler(event):
            await self.handle_new_message(event)
        
        # Start
        await self.start()
        logger.info("🚀 Userbot is running! Press Ctrl+C to stop.\n")
        
        # Keep running
        await self.client.run_until_disconnected()
    
    def run(self):
        """Run the userbot"""
        asyncio.run(self.run_async())


def main():
    """Main entry point"""
    try:
        bot = TelegramUserbot()
        bot.run()
    except KeyboardInterrupt:
        logger.info("\\n👋 Userbot stopped by user")
    except Exception as e:
        logger.error(f"\\n❌ Fatal error: {e}")
        raise


if __name__ == '__main__':
    main()
