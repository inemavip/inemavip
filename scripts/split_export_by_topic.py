import json
import os
from pathlib import Path
from typing import Dict, List

def sanitize_filename(name: str) -> str:
    """Sanitize string for filename"""
    return "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip().replace(' ', '_')

import argparse

def split_export(input_path: str = None):
    base_path = Path(__file__).parent.parent
    data_path = base_path / 'data'
    
    if input_path:
        input_file = Path(input_path)
    else:
        input_file = data_path / 'result.json'

    # Output directory based on input filename/folder to avoid collision
    # If input is data/ChatEx../result.json -> data/topics_ChatEx...
    # If input is data/scraped/scraped_GROUP.json -> data/topics_scraped_GROUP
    
    if "ChatExport" in str(input_file.parent):
        export_name = input_file.parent.name
        output_dir = data_path / f"topics_{export_name}"
    elif input_file.name.startswith("scraped_"):
        export_name = input_file.stem # scraped_INEMA_VIBE...
        output_dir = data_path / f"topics_{export_name}"
    else:
        output_dir = data_path / 'topics'
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"📂 Loading {input_file}...")
    print(f"📂 Output to {output_dir}...")
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"❌ File not found: {input_file}")
        return
    except Exception as e:
        print(f"❌ Error loading JSON: {e}")
        return

    messages = data.get('messages', [])
    print(f"Total messages: {len(messages)}")

    # 1. Identify Topics
    # Map topic_start_message_id -> topic_name
    topics: Dict[int, str] = {}
    
    # Also generic bucket for main chat (if any)
    topics[1] = "General" 
    
    print("🔍 Scanning for topics...")
    for msg in messages:
        if msg.get('type') == 'service' and msg.get('action') == 'topic_created':
            topic_id = msg.get('id')
            title = msg.get('title', f'Topic_{topic_id}')
            topics[topic_id] = title
            print(f"   Found topic: [{topic_id}] {title}")
    
    print(f"✅ Found {len(topics)} topics.")

    # 2. Map Messages to Topics
    # We need to map every message ID to a topic ID
    # msg_id -> topic_name
    msg_topic_map: Dict[int, str] = {}
    
    # Initialize map with topic start messages themselves
    for topic_id, title in topics.items():
        msg_topic_map[topic_id] = title

    # Buckets to hold messages
    grouped_messages: Dict[str, List[dict]] = {title: [] for title in topics.values()}
    msg_topic_map_count = 0

    print("🔄 Categorizing messages...")
    
    # Sort messages by ID to ensure parents are processed first usually
    messages.sort(key=lambda x: x.get('id', 0))

    # Identify fallback topic (Assuntos Gerais or General)
    fallback_topic = "General"
    for tid, tname in topics.items():
        if "assuntos gerais" in tname.lower():
            fallback_topic = tname
            break
            
    print(f"⚠️  Default fallback topic: {fallback_topic}")

    for msg in messages:
        msg_id = msg.get('id')
        
        # If it's a topic creation message, it's already mapped
        if msg_id in topics:
            target_topic = topics[msg_id]
            msg_topic_map[msg_id] = target_topic
            grouped_messages[target_topic].append(msg)
            continue
            
        # PRIORITY 1: Explicit topic_id (from Scraped Data)
        explicit_topic_id = msg.get('topic_id')
        if explicit_topic_id:
            # If we don't know this topic name yet (e.g. scrape started in middle of topic), create a name
            if explicit_topic_id not in topics:
                # Try to fetch name or generic
                topics[explicit_topic_id] = f"Topic_{explicit_topic_id}"
                grouped_messages[f"Topic_{explicit_topic_id}"] = []
                
            target_topic = topics[explicit_topic_id]
            msg_topic_map[msg_id] = target_topic
            grouped_messages[target_topic].append(msg)
            continue

        # PRIORITY 2: Reply to Check
        reply_id = msg.get('reply_to_message_id')
        target_topic = fallback_topic # Default to fallback

        if reply_id:
            if reply_id in msg_topic_map:
                target_topic = msg_topic_map[reply_id]
            else:
                # Parent missing/deleted. Use fallback.
                # print(f"Warning: Msg {msg_id} replies to missing {reply_id}. Using fallback.")
                pass
        
        # Update map for this message so children can find it
        msg_topic_map[msg_id] = target_topic
        
        if target_topic not in grouped_messages:
            grouped_messages[target_topic] = [] # Should not happen if initialized
        grouped_messages[target_topic].append(msg)

    # 3. Write Output
    print("💾 Saving files...")
    sorted_topics = sorted(grouped_messages.keys())
    
    for title in sorted_topics:
        msgs = grouped_messages[title]
        if not msgs:
            continue
            
        count = len(msgs)
        clean_title = sanitize_filename(title)
        filename = f"telegram_history_{clean_title}.json"
        
        out_content = {
            "name": data.get('name'),
            "type": data.get('type'),
            "id": data.get('id'),
            "topic": title,
            "messages": msgs
        }
        
        save_path = output_dir / filename
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(out_content, f, indent=4, ensure_ascii=False)
            
        print(f"   📄 {filename}: {count} messages")

    print(f"\n✅ Separation complete! Created {len(sorted_topics)} files.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Split Telegram JSON export by topics')
    parser.add_argument('input_file', nargs='?', help='Path to result.json file')
    
    args = parser.parse_args()
    split_export(args.input_file)
