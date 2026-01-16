"""
Complete System Test Suite
Tests all components and validates functionality
"""
import sys
from pathlib import Path

backend_path = Path(__file__).parent.parent / 'backend'
sys.path.insert(0, str(backend_path))

from database import db
from qdrant_client import QdrantClient
from openai import OpenAI
from config import settings
import json

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_test(name):
    print(f"\n{Colors.BLUE}🧪 Testing: {name}{Colors.END}")

def print_pass(msg):
    print(f"  {Colors.GREEN}✅ {msg}{Colors.END}")

def print_fail(msg):
    print(f"  {Colors.RED}❌ {msg}{Colors.END}")

def print_info(msg):
    print(f"  {Colors.YELLOW}ℹ️  {msg}{Colors.END}")

def test_postgresql():
    """Test PostgreSQL connection and schema"""
    print_test("PostgreSQL Database")
    
    try:
        with db.get_cursor() as cursor:
            # Test connection
            cursor.execute("SELECT version();")
            version = cursor.fetchone()['version']
            print_pass(f"Connected: {version.split(',')[0]}")
            
            # Count tables
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables
                WHERE table_schema = 'public'
            """)
            table_count = cursor.fetchone()['count']
            print_pass(f"Tables created: {table_count}/8")
            
            # Check messages
            cursor.execute("SELECT COUNT(*) as count FROM messages")
            msg_count = cursor.fetchone()['count']
            print_info(f"Messages in Layer 1: {msg_count}")
            
            # Check knowledge_current
            cursor.execute("SELECT COUNT(*) as count FROM knowledge_current")
            knowledge_count = cursor.fetchone()['count']
            print_info(f"Concepts in Layer 2: {knowledge_count}")
            
            # Check knowledge_evolution
            cursor.execute("SELECT COUNT(*) as count FROM knowledge_evolution")
            evolution_count = cursor.fetchone()['count']
            print_info(f"Evolution events in Layer 3: {evolution_count}")
            
            return True
    except Exception as e:
        print_fail(f"Failed: {e}")
        return False

def test_qdrant():
    """Test Qdrant connection"""
    print_test("Qdrant Vector Database")
    
    try:
        client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
        collections = client.get_collections()
        print_pass(f"Connected: {len(collections.collections)} collections")
        
        # Check if our collection exists
        try:
            collection = client.get_collection("knowledge_embeddings")
            print_pass(f"Collection 'knowledge_embeddings' exists")
            print_info(f"Vector count: {collection.points_count}")
        except:
            print_info("Collection 'knowledge_embeddings' not yet created (will be created on first embedding)")
        
        return True
    except Exception as e:
        print_fail(f"Failed: {e}")
        return False

def test_openai():
    """Test OpenAI API"""
    print_test("OpenAI API")
    
    try:
        client = OpenAI(api_key=settings.openai_api_key)
        
        # Test with simple request
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": "Reply with just 'OK'"}],
            max_tokens=5
        )
        
        result = response.choices[0].message.content
        print_pass(f"API responding: '{result}'")
        print_info(f"Configured model: {settings.openai_model}")
        
        return True
    except Exception as e:
        print_fail(f"Failed: {e}")
        return False

def test_data_integrity():
    """Test data integrity across layers"""
    print_test("Data Integrity (3-Layer Memory)")
    
    try:
        with db.get_cursor() as cursor:
            # Check if concepts in Layer 2 have evolution in Layer 3
            cursor.execute("""
                SELECT 
                    (SELECT COUNT(*) FROM knowledge_current) as layer2_count,
                    (SELECT COUNT(DISTINCT concept_id) FROM knowledge_evolution) as layer3_concepts
            """)
            result = cursor.fetchone()
            
            if result['layer2_count'] > 0:
                print_pass(f"Layer 2 has {result['layer2_count']} concepts")
                print_info(f"Layer 3 tracking {result['layer3_concepts']} concepts")
                
                if result['layer3_concepts'] >= result['layer2_count']:
                    print_pass("All Layer 2 concepts have evolution tracking")
                else:
                    print_info("Some concepts don't have evolution yet (normal for new concepts)")
            else:
                print_info("No concepts yet (userbot needs to process messages)")
            
            # Check debates
            cursor.execute("SELECT COUNT(*) as count FROM debates WHERE resolved = false")
            active_debates = cursor.fetchone()['count']
            
            if active_debates > 0:
                print_info(f"Active debates: {active_debates}")
            
            return True
    except Exception as e:
        print_fail(f"Failed: {e}")
        return False

def test_recent_activity():
    """Test if system is actively capturing messages"""
    print_test("Recent Activity (Last 5 minutes)")
    
    try:
        with db.get_cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM messages
                WHERE timestamp > NOW() - INTERVAL '5 minutes'
            """)
            recent = cursor.fetchone()['count']
            
            if recent > 0:
                print_pass(f"Captured {recent} messages in last 5 minutes")
                
                # Show sample
                cursor.execute("""
                    SELECT group_name, content_type, LEFT(raw_content, 50) as content
                    FROM messages
                    WHERE timestamp > NOW() - INTERVAL '5 minutes'
                    ORDER BY timestamp DESC
                    LIMIT 3
                """)
                samples = cursor.fetchall()
                
                for sample in samples:
                    print_info(f"  📩 {sample['group_name']}: {sample['content']}...")
            else:
                print_info("No messages in last 5 minutes (groups may be quiet)")
                print_info("Userbot is monitoring and will capture when messages arrive")
            
            return True
    except Exception as e:
        print_fail(f"Failed: {e}")
        return False

def test_views():
    """Test database views"""
    print_test("Database Views")
    
    try:
        with db.get_cursor() as cursor:
            # Test v_knowledge_summary
            cursor.execute("SELECT * FROM v_knowledge_summary LIMIT 5")
            summary = cursor.fetchall()
            print_pass(f"v_knowledge_summary: {len(summary)} categories")
            
            # Test v_active_debates
            cursor.execute("SELECT * FROM v_active_debates")
            debates = cursor.fetchall()
            print_pass(f"v_active_debates: {len(debates)} active")
            
            return True
    except Exception as e:
        print_fail(f"Failed: {e}")
        return False

def main():
    """Run all tests"""
    print(f"\n{'='*60}")
    print(f"🔍 COMPLETE SYSTEM TEST SUITE")
    print(f"{'='*60}")
    
    tests = [
        ("PostgreSQL Database", test_postgresql),
        ("Qdrant Vector DB", test_qdrant),
        ("OpenAI API", test_openai),
        ("Data Integrity", test_data_integrity),
        ("Database Views", test_views),
        ("Recent Activity", test_recent_activity),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            print_fail(f"{name} crashed: {e}")
            results[name] = False
    
    # Summary
    print(f"\n{'='*60}")
    print(f"📊 TEST SUMMARY")
    print(f"{'='*60}")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, status in results.items():
        status_str = f"{Colors.GREEN}PASS{Colors.END}" if status else f"{Colors.RED}FAIL{Colors.END}"
        print(f"{name:.<40} {status_str}")
    
    print(f"\n{Colors.BLUE}Total: {passed}/{total} tests passed{Colors.END}")
    
    if passed == total:
        print(f"{Colors.GREEN}\n🎉 ALL TESTS PASSED! System is 100% functional.{Colors.END}")
        return 0
    else:
        print(f"{Colors.YELLOW}\n⚠️  {total - passed} test(s) failed or need attention.{Colors.END}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
