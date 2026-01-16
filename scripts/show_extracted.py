"""Quick script to show what was extracted"""
import sys
from pathlib import Path

backend_path = Path(__file__).parent.parent / 'backend'
sys.path.insert(0, str(backend_path))

from database import db

print("\n🔍 VERIFICANDO O QUE FOI EXTRAÍDO...\n")

# Layer 2: Conceitos
print("="*60)
print("📚 LAYER 2: Conceitos Extraídos")
print("="*60)

with db.get_cursor() as cursor:
    cursor.execute("""
        SELECT concept_name, category, current_understanding, 
               confidence_score, created_at
        FROM knowledge_current
        ORDER BY created_at DESC
    """)
    concepts = cursor.fetchall()
    
    if concepts:
        for c in concepts:
            print(f"\n✨ Conceito: {c['concept_name']}")
            print(f"   Categoria: {c['category']}")
            print(f"   Entendimento: {c['current_understanding']}")
            print(f"   Confiança: {c['confidence_score']}")
            print(f"   Criado em: {c['created_at']}")
    else:
        print("\n⚠️  Nenhum conceito extraído ainda")

# Layer 1: Mensagens
print(f"\n{'='*60}")
print("📨 LAYER 1: Mensagens Capturadas")
print("="*60)

with db.get_cursor() as cursor:
    cursor.execute("""
        SELECT group_name, content_type, LEFT(raw_content, 100) as content, 
               timestamp
        FROM messages
        ORDER BY timestamp DESC
        LIMIT 5
    """)
    messages = cursor.fetchall()
    
    if messages:
        for m in messages:
            print(f"\n📩 {m['group_name']} ({m['content_type']})")
            print(f"   {m['content']}...")
            print(f"   {m['timestamp']}")
    else:
        print("\n⚠️  Nenhuma mensagem capturada ainda")

# Layer 3: Evolução
print(f"\n{'='*60}")
print("📈 LAYER 3: Eventos de Evolução")
print("="*60)

with db.get_cursor() as cursor:
    cursor.execute("""
        SELECT event_type, new_state, reason, timestamp
        FROM knowledge_evolution
        ORDER BY timestamp DESC
        LIMIT 5
    """)
    events = cursor.fetchall()
    
    if events:
        for e in events:
            print(f"\n🔄 {e['event_type'].upper()}")
            print(f"   Estado: {e['new_state'][:100] if e['new_state'] else 'N/A'}...")
            print(f"   Razão: {e['reason'][:100] if e['reason'] else 'N/A'}...")
            print(f"   Data: {e['timestamp']}")
    else:
        print("\n⚠️  Nenhum evento de evolução ainda")

print(f"\n{'='*60}\n")
