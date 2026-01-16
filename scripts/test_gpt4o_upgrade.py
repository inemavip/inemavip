"""
Test GPT-4o upgrade and pedagogical prompts
"""
import requests
import json

API_URL = "http://localhost:8001"

print("\n" + "="*60)
print("🧪 TESTANDO GPT-4O UPGRADE + PROMPTS PEDAGÓGICOS")
print("="*60 + "\n")

# Test 1: Check if API responding
print("1️⃣ Testando conexão API...")
try:
    response = requests.get(f"{API_URL}/")
    if response.status_code == 200:
        print("   ✅ API respondendo")
    else:
        print(f"   ❌ API retornou {response.status_code}")
except Exception as e:
    print(f"   ❌ Erro: {e}")

# Test 2: Get stats
print("\n2️⃣ Verificando stats...")
try:
    response = requests.get(f"{API_URL}/stats")
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Mensagens: {data['total_messages']}")
        print(f"   ✅ Conceitos: {data['total_concepts']}")
        print(f"   ✅ Evolução: {data['total_evolution_events']}")
    else:
        print(f"   ❌ Erro: {response.status_code}")
except Exception as e:
    print(f"   ❌ Erro: {e}")

# Test 3: Make a pedagogical query
print("\n3️⃣ Testando consulta pedagógica com GPT-4o...")
try:
    query_data = {
        "question": "Me explique o conceito System Initialized de forma didática"
    }
    
    response = requests.post(
        f"{API_URL}/query",
        json=query_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print("   ✅ Query processada com sucesso!")
        print(f"\n   📝 RESPOSTA:\n")
        print(f"   {result['answer']}\n")
        print(f"   📚 Fontes: {len(result['sources'])} conceitos")
        print(f"   🎯 Confiança: {result['confidence']}")
        
        # Analyze response quality
        answer_length = len(result['answer'])
        has_explanation = any(word in result['answer'].lower() for word in ['porque', 'pois', 'portanto', 'significa', 'ou seja'])
        
        print(f"\n   📊 Qualidade da resposta:")
        print(f"      - Tamanho: {answer_length} caracteres")
        print(f"      - Explicativa: {'✅ Sim' if has_explanation else '❌ Não'}")
        print(f"      - Pedagógica: {'✅ Provável' if answer_length > 100 and has_explanation else '⚠️ Verificar'}")
        
    else:
        print(f"   ❌ Erro: {response.status_code}")
        print(f"   Detalhes: {response.text}")
        
except Exception as e:
    print(f"   ❌ Erro na query: {e}")

print("\n" + "="*60)
print("✅ TESTES CONCLUÍDOS")
print("="*60 + "\n")
