"""
REST API - FastAPI Endpoints
Query endpoints for knowledge consultation
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import sys
from pathlib import Path

backend_path = Path(__file__).parent
sys.path.insert(0, str(backend_path))

from database import db
from openai import OpenAI
from config import settings
from qdrant_client import QdrantClient
import json

# FastAPI app
app = FastAPI(
    title="Telegram AI Memory System API",
    description="Query endpoint for evolutionary knowledge base",
    version="1.0.0"
)

# CORS - Allow frontend from Netlify
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Will restrict to Netlify URL later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OpenAI client
openai_client = OpenAI(api_key=settings.openai_api_key)

# Models
class QueryRequest(BaseModel):
    question: str
    
class Concept(BaseModel):
    concept_name: str
    category: str
    current_understanding: str
    confidence_score: float
    last_updated: str

class QueryResponse(BaseModel):
    answer: str
    sources: List[Concept]
    confidence: float

class StatsResponse(BaseModel):
    total_messages: int
    total_concepts: int
    total_evolution_events: int
    active_debates: int
    categories: List[dict]

# Endpoints
@app.get("/")
async def root():
    """Health check"""
    return {
        "status": "online",
        "message": "Telegram AI Memory System API",
        "version": "1.0.0"
    }

@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get system statistics"""
    with db.get_cursor() as cursor:
        # Messages
        cursor.execute("SELECT COUNT(*) as count FROM messages")
        total_messages = cursor.fetchone()['count']
        
        # Concepts
        cursor.execute("SELECT COUNT(*) as count FROM knowledge_current")
        total_concepts = cursor.fetchone()['count']
        
        # Evolution
        cursor.execute("SELECT COUNT(*) as count FROM knowledge_evolution")
        total_evolution = cursor.fetchone()['count']
        
        # Debates
        cursor.execute("SELECT COUNT(*) as count FROM debates WHERE resolved = false")
        active_debates = cursor.fetchone()['count']
        
        # Categories
        cursor.execute("""
            SELECT category, COUNT(*) as count
            FROM knowledge_current
            GROUP BY category
            ORDER BY count DESC
        """)
        categories = [{"name": r['category'], "count": r['count']} for r in cursor.fetchall()]
    
    return StatsResponse(
        total_messages=total_messages,
        total_concepts=total_concepts,
        total_evolution_events=total_evolution,
        active_debates=active_debates,
        categories=categories
    )

@app.get("/concepts", response_model=List[Concept])
async def list_concepts(category: Optional[str] = None, limit: int = 50):
    """List all concepts, optionally filtered by category"""
    with db.get_cursor() as cursor:
        if category:
            cursor.execute("""
                SELECT concept_name, category, current_understanding, 
                       confidence_score, last_updated
                FROM knowledge_current
                WHERE category = %s
                ORDER BY confidence_score DESC
                LIMIT %s
            """, (category, limit))
        else:
            cursor.execute("""
                SELECT concept_name, category, current_understanding, 
                       confidence_score, last_updated
                FROM knowledge_current
                ORDER BY last_updated DESC
                LIMIT %s
            """, (limit,))
        
        concepts = cursor.fetchall()
        
        return [
            Concept(
                concept_name=c['concept_name'],
                category=c['category'],
                current_understanding=c['current_understanding'],
                confidence_score=c['confidence_score'],
                last_updated=str(c['last_updated'])
            )
            for c in concepts
        ]

@app.get("/search")
async def search_concepts(q: str, limit: int = 10):
    """Search concepts by keyword"""
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT concept_name, category, current_understanding, 
                   confidence_score, last_updated
            FROM knowledge_current
            WHERE concept_name ILIKE %s
               OR category ILIKE %s
               OR current_understanding ILIKE %s
            ORDER BY confidence_score DESC
            LIMIT %s
        """, (f'%{q}%', f'%{q}%', f'%{q}%', limit))
        
        results = cursor.fetchall()
        
        return [
            {
                "concept_name": r['concept_name'],
                "category": r['category'],
                "current_understanding": r['current_understanding'],
                "confidence_score": r['confidence_score'],
                "last_updated": str(r['last_updated'])
            }
            for r in results
        ]

@app.post("/query", response_model=QueryResponse)
async def query_knowledge(request: QueryRequest):
    """
    Ask a question in natural language
    System uses RAG + Claude 3.5 Sonnet for pedagogical responses
    """
    question = request.question
    
    # Get relevant concepts from database
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT concept_name, category, current_understanding, confidence_score
            FROM knowledge_current
            ORDER BY last_updated DESC
            LIMIT 20
        """)
        concepts = cursor.fetchall()
    
    if not concepts:
        return QueryResponse(
            answer="O sistema ainda não tem conhecimento extraído. Aguarde o processamento de mensagens.",
            sources=[],
            confidence=0.0
        )
    
    # Build context
    context_parts = []
    for c in concepts:
        context_parts.append(f"""
[CONCEITO: {c['concept_name']}]
Categoria: {c['category']}
Entendimento: {c['current_understanding']}
Confiança: {c['confidence_score']:.2f}
---""")
    
    context = "\n".join(context_parts)
    
    # Pedagogical prompt for Claude
    prompt = f"""Você é um ANALISTA e PROFESSOR ESPECIALIZADO em IA e tecnologia.

Sua função é ENSINAR de forma clara, didática e assertiva, baseando-se EXCLUSIVAMENTE no conhecimento registrado abaixo.

=== BASE DE CONHECIMENTO (extraída de grupos do Telegram) ===
{context}

=== PERGUNTA DO USUÁRIO ===
{question}

=== INSTRUÇÕES CRÍTICAS ===

1. ANÁLISE PEDAGÓGICA:
   - Explique o conceito como um professor experiente
   - Use analogias quando apropriado
   - Contextualize a importância do tema
   - Seja claro e objetivo

2. BASEIE-SE APENAS NOS FATOS:
   - Use SOMENTE informações da base de conhecimento acima
   - Se não houver informação suficiente, admita claramente
   - NÃO invente, NÃO especule, NÃO alucine
   - Cite os conceitos relevantes que você usou

3. ESTILO DE RESPOSTA:
   - Síntese curta e clara (2-4 parágrafos máximo)
   - Tom professoral mas acessível
   - Destaque o que IMPORTA
   - Elimine ruído e redundância

4. ESTRUTURA:
   - Responda objetivamente a pergunta
   - Explique o contexto se necessário
   - Cite as fontes (conceitos) usadas

RESPONDA AGORA:"""
    
    try:
        # Use Claude 3.5 Sonnet if API key available, otherwise fallback to GPT-4o-mini
        from anthropic import Anthropic
        
        if settings.anthropic_api_key:
            anthropic = Anthropic(api_key=settings.anthropic_api_key)
            
            response = anthropic.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            
            answer = response.content[0].text
        else:
            # Fallback to OpenAI
            response = openai_client.chat.completions.create(
                model="gpt-4o",  # Upgraded from mini
                messages=[{"role": "user", "content": prompt}],
                max_tokens=700,
                temperature=0.7
            )
            
            answer = response.choices[0].message.content
        
        # Return answer with sources
        return QueryResponse(
            answer=answer,
            sources=[
                Concept(
                    concept_name=c['concept_name'],
                    category=c['category'],
                    current_understanding=c['current_understanding'],
                    confidence_score=c['confidence_score'],
                    last_updated=str(c.get('last_updated', ''))
                )
                for c in concepts[:5]  # Top 5 most recent
            ],
            confidence=0.85
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.get("/categories")
async def list_categories():
    """List all available categories"""
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT category, COUNT(*) as count
            FROM knowledge_current
            GROUP BY category
            ORDER BY count DESC
        """)
        categories = cursor.fetchall()
        
        return [{"name": c['category'], "count": c['count']} for c in categories]

@app.get("/debates")
async def list_debates():
    """List active debates"""
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT d.question, d.positions, kc.concept_name, d.created_at
            FROM debates d
            JOIN knowledge_current kc ON d.concept_id = kc.concept_id
            WHERE d.resolved = false
            ORDER BY d.created_at DESC
            LIMIT 20
        """)
        debates = cursor.fetchall()
        
        return [
            {
                "question": d['question'],
                "concept": d['concept_name'],
                "positions": json.loads(d['positions']) if isinstance(d['positions'], str) else d['positions'],
                "created_at": str(d['created_at'])
            }
            for d in debates
        ]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
