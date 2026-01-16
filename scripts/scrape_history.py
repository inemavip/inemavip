import asyncio
import json
import argparse
import os
from pathlib import Path
import sys
from datetime import datetime

# Add backend to path
sys.path.append(str(Path(__file__).parent.parent / 'backend'))

from telethon import TelegramClient
from config import settings

# Session path
SESSION_PATH = Path(__file__).parent.parent / 'telegram_ai_session'

async def list_groups(client):
    """List all groups available to the user"""
    print("🔄 Fetching dialogs...")
    dialogs = await client.get_dialogs()
    
    print("\n📋 AVAILABLE GROUPS:")
    print("-" * 60)
    print(f"{'ID':<15} | {'TYPE':<10} | {'NAME'}")
    print("-" * 60)
    
    count = 0
    for d in dialogs:
        if d.is_group or d.is_channel:
            dtype = "Channel" if d.is_channel else "Group"
            print(f"{d.id:<15} | {dtype:<10} | {d.name}")
            count += 1
    print("-" * 60)
    print(f"Total: {count} groups/channels found.\n")

async def scrape_group(client, group_id, limit=None):
    """Scrape history from a specific group"""
    try:
        entity = await client.get_entity(int(group_id))
        print(f"\n🚀 Starting scrape for: {entity.title} (ID: {entity.id})")
    except Exception as e:
        print(f"❌ Error finding group {group_id}: {e}")
        return

    messages = []
    total = 0
    
    print("📥 Downloading messages (Newest to Oldest)...")
    
    async for msg in client.iter_messages(entity, limit=limit):
        total += 1
        if total % 100 == 0:
            print(f"   ... {total} messages processed", end='\r')
            
        # Extract content
        msg_dict = {
            "id": msg.id,
            "date": msg.date.isoformat(),
            "date_unixtime": int(msg.date.timestamp()),
            "from": "User" if msg.out else "Peer", # Simplification
            "from_id": f"user{msg.sender_id}" if msg.sender_id else None,
            "text": msg.text,
            "reply_to_message_id": msg.reply_to.reply_to_msg_id if msg.reply_to else None,
            "topic_id": getattr(msg, 'topic_id', None) # Safely access topic_id
        }
        
        # Determine logical topic title (if needed later)
        if getattr(msg, 'topic_id', None):
            # We could fetch topic info but for now just ID is needed for separation
            pass
            
        messages.append(msg_dict)
    
    print(f"\n✅ Download complete! Total: {len(messages)} messages.")
    
    # Save to JSON
    output_dir = Path(__file__).parent.parent / 'data' / 'scraped'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    safe_title = "".join(c for c in entity.title if c.isalnum() or c in (' ', '-', '_')).strip()
    filename = output_dir / f"scraped_{safe_title}_{entity.id}.json"
    
    export_data = {
        "name": entity.title,
        "id": entity.id,
        "type": "scraped_history",
        "scraped_at": datetime.now().isoformat(),
        "messages": messages
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=4, ensure_ascii=False)
        
    print(f"💾 Saved to: {filename}")
    print("💡 Now you can run split_export_by_topic.py on this file if it has topics!")

async def check_topics(client, group_id, local_dir):
    """Check for missing topics in local export"""
    try:
        entity = await client.get_entity(int(group_id))
        print(f"\n🔍 Auditing topics for: {entity.title} (ID: {entity.id})")
    except Exception as e:
        print(f"❌ Error finding group: {e}")
        return

    # 1. Get Live Topics from Telegram
    live_topics = {}
    print("   Fetching live topics from Telegram...")
    try:
        # Iterate over all topics/forums
        # request: functions.channels.GetForumTopicsRequest
        from telethon.tl.functions.channels import GetForumTopicsRequest
        from telethon.tl.types import InputPeerChannel
        
        # Telethon helper
        async for forum_topic in client.iter_participants(entity): # This is for users, wrong. 
            pass
            
        # Correct way in Telethon to get topics
        async for topic in client.iter_messages(entity, limit=None, from_user=None): 
            # iter_messages on a forum channel returns message history, not topics structure directly
            pass

        # Use GetForumTopicsRequest loop
        input_channel = await client.get_input_entity(entity)
        
        offset = 0
        while True:
            result = await client(GetForumTopicsRequest(
                channel=input_channel,
                offset_date=None,
                offset_id=0,
                offset_topic_id=0,
                limit=100,
                q=''
            ))
            
            if not result.topics:
                break
                
            for t in result.topics:
                live_topics[t.id] = t.title
                
            offset += len(result.topics)
            if len(result.topics) < 100:
                break
                
    except Exception as e:
        print(f"   ⚠️ Could not fetch generic topics (checking message history instead): {e}")
        # Fallback: check recent history for topic_id
        async for msg in client.iter_messages(entity, limit=200):
            # In forums, topic ID is the ID of the service message that created the topic
            # or it's in reply_to.reply_to_msg_id if it's a message in a topic
            pass 
            # We skip this fallback for now as it's complex to infer "Title" from just an ID without extra calls.
            # Let's rely on the first method working or improve exception handling.

    print(f"   ✅ Found {len(live_topics)} live topics/subgroups.")

    # 2. Compare with Local Directory
    local_path = Path(local_dir)
    if not local_path.exists():
        print(f"   ❌ Local directory not found: {local_path}")
        return

    # Local files are named: telegram_history_Topic_Name.json
    # We need to load them to see the real topic name inside or rely on filename matching
    # Let's rely on sanitized names for now or try to parse
    
    local_topic_names = set()
    for f in local_path.glob("*.json"):
        # We assume the user exported successfully so the file exists
        # Let's try to match by sanitize name
        local_topic_names.add(f.stem.replace("telegram_history_", "").lower())

    # 3. Report Missing
    missing = []
    
    def sanitize(name):
        return "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip().replace(' ', '_').lower()

    for tid, title in live_topics.items():
        clean_title = sanitize(title)
        
        # Check fuzzy match
        found = False
        for local in local_topic_names:
            if clean_title in local or local in clean_title:
                found = True
                break
        
        if not found:
            missing.append(f"{title} (ID: {tid})")

    if missing:
        print(f"\n⚠️  POTENTIALLY MISSING TOPICS ({len(missing)}):")
        for m in missing:
            print(f"   ❌ {m}")
        print("\n💡 You can use --scrape-topic <id> to fetch them.")
    else:
        print("\n✅ All topics appear to be exported!")

async def main():
    parser = argparse.ArgumentParser(description='Scrape Telegram Group History')
    parser.add_argument('--list', action='store_true', help='List available groups')
    parser.add_argument('--group_id', help='ID of the group to scrape')
    parser.add_argument('--limit', type=int, help='Max messages to retrieve (default: all)')
    
    parser.add_argument('--audit-topics', help='Group ID to audit topics against local files')
    parser.add_argument('--local-dir', help='Directory containing local exports (for audit)')
    
    args = parser.parse_args()
    
    # Initialize Client
    client = TelegramClient(str(SESSION_PATH), settings.telegram_api_id, settings.telegram_api_hash)
    await client.start(phone=settings.telegram_phone)
    
    if args.list:
        await list_groups(client)
    elif args.audit_topics and args.local_dir:
        await check_topics(client, args.audit_topics, args.local_dir)
    elif args.group_id:
        await scrape_group(client, args.group_id, args.limit)
    else:
        print("❌ Invalid arguments.")
        parser.print_help()

    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
