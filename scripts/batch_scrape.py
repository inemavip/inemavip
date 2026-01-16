import asyncio
import sys
from pathlib import Path
import logging

# Add backend to path
sys.path.append(str(Path(__file__).parent.parent / 'backend'))

from telethon import TelegramClient
from config import settings
from scrape_history import scrape_group

# Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SESSION_PATH = Path(__file__).parent.parent / 'telegram_ai_session'

# Define target groups
TARGET_GROUPS = [
    {-1002405283087: "INEMA.VIP"},    # Main
    {-1002389955773: "INEMA.DEV"},    # Main
    {-1003650752323: "INEMA.VIBE"},   # New
    {-1002475673809: "TDNXX"},        # New
    {-1002315381358: "INEMA.PLUS"},   # New
    {-1002446461167: "INEMA.TOOLS"},  # New
    {-1002429706589: "INEMA.ADULTO"}, # New
    {-1003050253806: "INEMA.VOZ"},    # New
    {-1002356666932: "INEMA.VISION"}  # New
]

async def main():
    print("🚀 Starting Batch Scrape System...")
    
    client = TelegramClient(str(SESSION_PATH), settings.telegram_api_id, settings.telegram_api_hash)
    await client.start(phone=settings.telegram_phone)
    
    total_groups = len(TARGET_GROUPS)
    
    for i, group_dict in enumerate(TARGET_GROUPS):
        group_id = list(group_dict.keys())[0]
        group_name = list(group_dict.values())[0]
        
        print(f"\n[{i+1}/{total_groups}] Processing: {group_name} ({group_id})...")
        try:
            await scrape_group(client, group_id, limit=None) # Unlimited download
            print(f"✅ Finished: {group_name}")
        except Exception as e:
            print(f"❌ Failed to scrape {group_name}: {e}")
            
        print("⏳ Waiting 5 seconds to be kind to Telegram API...")
        await asyncio.sleep(5)

    await client.disconnect()
    print("\n🎉 BATCH SCRAPE COMPLETE!")

if __name__ == "__main__":
    asyncio.run(main())
