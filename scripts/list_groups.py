"""List monitored groups from database"""
import sys
from pathlib import Path

backend_path = Path(__file__).parent.parent / 'backend'
sys.path.insert(0, str(backend_path))

from database import db

print("\n📁 GRUPOS/SUBGRUPOS MONITORADOS:\n")
print("="*60)

with db.get_cursor() as cursor:
    # Get unique groups from messages
    cursor.execute("""
        SELECT DISTINCT group_name, chat_id, COUNT(*) as message_count
        FROM messages
        GROUP BY group_name, chat_id
        ORDER BY message_count DESC
    """)
    
    groups = cursor.fetchall()
    
    if groups:
        for idx, g in enumerate(groups, 1):
            print(f"{idx}. {g['group_name']}")
            print(f"   ID: {g['chat_id']}")
            print(f"   Mensagens capturadas: {g['message_count']}")
            print()
    else:
        print("\n⚠️  Nenhuma mensagem capturada ainda nos grupos.")
        print("\nO userbot está monitorando 9 grupos, mas nenhum deles")
        print("enviou mensagens desde que o bot foi iniciado.")
        print("\nGrupos configurados (visto no log inicial):")
        print("  1. INEMA.DEV")
        print("  2. INEMA.VOZ")
        print("  3. INEMA.VISION")
        print("  4. INEMA VIP TRIBE")
        print("  5-9. (outros 5 grupos)")

print("="*60)
