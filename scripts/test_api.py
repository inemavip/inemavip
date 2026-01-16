import requests

# Test API
print("Testing API endpoints...")

try:
    # Root
    r = requests.get("http://localhost:8000/")
    print(f"✅ Root: {r.status_code} - {r.json()}")
except Exception as e:
    print(f"❌ Root: {e}")

try:
    # Stats
    r = requests.get("http://localhost:8000/stats")
    print(f"✅ Stats: {r.status_code}")
    print(f"   Data: {r.json()}")
except Exception as e:
    print(f"❌ Stats: {e}")

try:
    # Categories
    r = requests.get("http://localhost:3000/api/stats")  # Through Vite proxy
    print(f"✅ Via Proxy: {r.status_code}")
except Exception as e:
    print(f"❌ Via Proxy: {e}")
