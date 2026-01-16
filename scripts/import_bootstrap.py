"""
Bootstrap Import Script
Imports Claude-processed data into PostgreSQL database
"""
import sys
import json
import uuid
from pathlib import Path
from datetime import datetime

# Add backend to path
backend_path = Path(__file__).parent.parent / 'backend'
sys.path.insert(0, str(backend_path))

from database import db
from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from config import settings

# Initialize clients
openai_client = OpenAI(api_key=settings.openai_api_key)
qdrant_client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)

# Ensure Qdrant collection exists
COLLECTION_NAME = "knowledge_embeddings"

def create_qdrant_collection():
    """Create Qdrant collection if it doesn't exist"""
    try:
        qdrant_client.get_collection(COLLECTION_NAME)
        print(f"ℹ️  Collection '{COLLECTION_NAME}' already exists")
    except:
        qdrant_client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=1536, distance=Distance.COSINE)
        )
        print(f"✅ Created collection '{COLLECTION_NAME}'")

def generate_embedding(text: str) -> list:
    """Generate embedding using OpenAI"""
    response = openai_client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

def import_concepts(data: dict):
    """Import concepts from Claude output"""
    print(f"\\n📊 Starting import...")
    print(f"Total concepts to import: {len(data['concepts'])}")
    
    concepts_imported = 0
    evolution_events = 0
    debates_created = 0
    embeddings_created = 0
    
    with db.get_cursor() as cursor:
        for concept in data['concepts']:
            # Generate UUID if not present
            concept_id = concept.get('id')
            if not concept_id or concept_id == 'uuid' or concept_id == 'uuid-gerado':
                concept_id = str(uuid.uuid4())
            
            # Layer 2: Knowledge Current
            cursor.execute("""
                INSERT INTO knowledge_current 
                (concept_id, concept_name, category, current_understanding, confidence_score, metadata)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (concept_id) DO UPDATE SET
                    current_understanding = EXCLUDED.current_understanding,
                    confidence_score = EXCLUDED.confidence_score,
                    last_updated = NOW()
            """, (
                concept_id,
                concept['name'],
                concept.get('category', 'geral'),
                concept['current_understanding'],
                concept.get('confidence', 0.8),
                json.dumps({
                    'sources': concept.get('sources', []),
                    'debates': concept.get('debates', [])
                })
            ))
            concepts_imported += 1
            
            # Layer 3: Evolution Timeline
            for event in concept.get('evolution_timeline', []):
                cursor.execute("""
                    INSERT INTO knowledge_evolution
                    (concept_id, timestamp, event_type, new_state, reason)
                    VALUES (%s, %s, 'historical', %s, %s)
                """, (
                    concept_id,
                    event.get('date', datetime.now()),
                    event.get('state', ''),
                    event.get('event', '')
                ))
                evolution_events += 1
            
            # Debates
            for debate in concept.get('debates', []):
                cursor.execute("""
                    INSERT INTO debates
                    (concept_id, question, positions, resolved)
                    VALUES (%s, %s, %s, %s)
                """, (
                    concept_id,
                    debate.get('question', ''),
                    json.dumps(debate.get('positions', [])),
                    debate.get('resolved', False)
                ))
                debates_created += 1
            
            # Generate and store embedding
            embedding_text = f"{concept['name']}: {concept['current_understanding']}"
            embedding = generate_embedding(embedding_text)
            
            qdrant_client.upsert(
                collection_name=COLLECTION_NAME,
                points=[PointStruct(
                    id=concept_id,
                    vector=embedding,
                    payload={
                        'concept_name': concept['name'],
                        'category': concept.get('category', 'geral'),
                        'understanding': concept['current_understanding']
                    }
                )]
            )
            embeddings_created += 1
            
            print(f"  ✅ {concept['name']} ({concept.get('category', 'geral')})")
    
    print(f"\\n📊 Import Summary:")
    print(f"  ✅ Concepts imported: {concepts_imported}")
    print(f"  ✅ Evolution events: {evolution_events}")
    print(f"  ✅ Debates created: {debates_created}")
    print(f"  ✅ Embeddings generated: {embeddings_created}")

def main():
    """Main import function"""
    if len(sys.argv) < 2:
        print("Usage: python import_bootstrap.py <claude_output.json>")
        sys.exit(1)
    
    input_file = Path(sys.argv[1])
    
    if not input_file.exists():
        print(f"❌ File not found: {input_file}")
        sys.exit(1)
    
    print(f"\\n🔍 Loading data from: {input_file}")
    
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Validate structure
    if 'concepts' not in data:
        print("❌ Invalid JSON structure. Missing 'concepts' key.")
        sys.exit(1)
    
    # Create Qdrant collection
    create_qdrant_collection()
    
    # Import concepts
    import_concepts(data)
    
    print(f"\\n✅ Bootstrap import completed successfully!")
    print(f"\\nNext steps:")
    print(f"  1. Validate data: psql -U postgres -d telegram_ai")
    print(f"  2. Test queries: SELECT * FROM v_knowledge_summary;")
    print(f"  3. Process more groups or start development")

if __name__ == '__main__':
    main()
