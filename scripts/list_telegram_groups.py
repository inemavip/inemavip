"""
List all monitored Telegram groups
Uses Telethon to get actual group list
"""
import asyncio
import sys
from pathlib import Path

backend_path = Path(__file__).parent.parent / 'backend'
sys.path.insert(0, str(backend_path))

from telethon import TelegramClient
from config import settings

SESSION_NAME = 'telegram_ai_session'

async def list_groups():
    """List all groups being monitored"""
    client = TelegramClient(
        SESSION_NAME,
        settings.telegram_api_id,
        settings.telegram_api_hash
    )
    
    await client.start(phone=settings.telegram_phone)
    
    print("\n" + "="*60)
    print("📁 GRUPOS/SUBGRUPOS MONITORADOS")
    print("="*60 + "\n")
    
    dialogs = await client.get_dialogs()
    
    monitored = []
    for dialog in dialogs:
        if dialog.is_group or dialog.is_channel:
            monitored.append({
                'name': dialog.name,
                'id': dialog.id,
                'type': 'Canal' if dialog.is_channel else 'Grupo'
            })
    
    for idx, group in enumerate(monitored, 1):
        print(f"{idx}. {group['name']}")
        print(f"   Tipo: {group['type']}")
        print(f"   ID: {group['id']}")
        print()
    
    print("="*60)
    print(f"\n✅ Total: {len(monitored)} grupos/canais monitorados\n")
    
    await client.disconnect()

if __name__ == '__main__':
    asyncio.run(list_groups())
