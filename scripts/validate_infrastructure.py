"""
Infrastructure Validation Script
Tests all connections and dependencies before starting development
"""
import sys
import os
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / 'backend'
sys.path.insert(0, str(backend_path))

# Color output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_success(msg):
    print(f"{Colors.GREEN}✅ {msg}{Colors.END}")

def print_error(msg):
    print(f"{Colors.RED}❌ {msg}{Colors.END}")

def print_warning(msg):
    print(f"{Colors.YELLOW}⚠️  {msg}{Colors.END}")

def print_info(msg):
    print(f"{Colors.BLUE}ℹ️  {msg}{Colors.END}")

def test_postgresql():
    """Test PostgreSQL connection"""
    print_info("Testing PostgreSQL...")
    try:
        from database import db
        with db.get_cursor() as cursor:
            cursor.execute("SELECT version();")
            version = cursor.fetchone()['version']
            print_success(f"PostgreSQL connected: {version.split(',')[0]}")
        
        # Test if database exists and has tables
        with db.get_cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)
            count = cursor.fetchone()['count']
            print_success(f"Found {count} tables in database")
        
        return True
    except Exception as e:
        print_error(f"PostgreSQL failed: {e}")
        return False

def test_qdrant():
    """Test Qdrant connection"""
    print_info("Testing Qdrant...")
    try:
        from qdrant_client import QdrantClient
        from config import settings
        
        client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
        collections = client.get_collections()
        print_success(f"Qdrant connected: {len(collections.collections)} collections")
        return True
    except Exception as e:
        print_error(f"Qdrant failed: {e}")
        return False

def test_openai():
    """Test OpenAI API"""
    print_info("Testing OpenAI API...")
    try:
        from openai import OpenAI
        from config import settings
        
        client = OpenAI(api_key=settings.openai_api_key)
        
        # Test with a simple completion
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Use cheaper model for test
            messages=[{"role": "user", "content": "Say 'API working'"}],
            max_tokens=10
        )
        
        result = response.choices[0].message.content
        print_success(f"OpenAI API connected: '{result}'")
        return True
    except Exception as e:
        print_error(f"OpenAI API failed: {e}")
        return False

def test_telegram():
    """Test Telegram API credentials"""
    print_info("Testing Telegram API credentials...")
    try:
        from config import settings
        
        if not settings.telegram_api_id or not settings.telegram_api_hash:
            raise ValueError("Telegram credentials not configured")
        
        print_success(f"Telegram API ID: {settings.telegram_api_id}")
        print_success(f"Telegram Phone: {settings.telegram_phone}")
        print_warning("Note: Full Telegram connection will require phone verification")
        return True
    except Exception as e:
        print_error(f"Telegram credentials failed: {e}")
        return False

def test_python_packages():
    """Test if all required packages are installed"""
    print_info("Testing Python packages...")
    required_packages = [
        'telethon', 'fastapi', 'uvicorn', 'psycopg2',
        'qdrant_client', 'openai', 'pydantic', 'pydantic_settings',
        'bs4',   # beautifulsoup4 imports as 'bs4'
        'markdownify', 'youtube_transcript_api',
        'yt_dlp', 'PyPDF2', 'aiofiles', 'httpx'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    if missing:
        print_error(f"Missing packages: {', '.join(missing)}")
        return False
    else:
        print_success(f"All {len(required_packages)} packages installed")
        return True

def main():
    """Run all validation tests"""
    print("\n" + "="*60)
    print("🔍 INFRASTRUCTURE VALIDATION")
    print("="*60 + "\n")
    
    tests = [
        ("Python Packages", test_python_packages),
        ("PostgreSQL Database", test_postgresql),
        ("Qdrant Vector DB", test_qdrant),
        ("OpenAI API", test_openai),
        ("Telegram API", test_telegram),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            print_error(f"{name} crashed: {e}")
            results[name] = False
        print()  # Newline
    
    # Summary
    print("="*60)
    print("📊 VALIDATION SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, status in results.items():
        status_str = f"{Colors.GREEN}PASS{Colors.END}" if status else f"{Colors.RED}FAIL{Colors.END}"
        print(f"{name:.<40} {status_str}")
    
    print(f"\n{Colors.BLUE}Total: {passed}/{total} tests passed{Colors.END}")
    
    if passed == total:
        print_success("\n🎉 ALL TESTS PASSED! Infrastructure ready for development.")
        return 0
    else:
        print_error(f"\n⚠️  {total - passed} test(s) failed. Fix issues before proceeding.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
