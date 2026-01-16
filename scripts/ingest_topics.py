import asyncio
import json
import os
import argparse
from pathlib import Path
from typing import List, Dict
import sys

# Add backend to path
sys.path.append(str(Path(__file__).parent.parent / 'backend'))

from database import db
from config import settings
from openai import OpenAI
import uuid

# Initialize OpenAI
client = OpenAI(api_key=settings.openai_api_key)
model = settings.openai_model  # o1-mini

async def process_topic_file(file_path: Path):
    print(f"\n📖 Reading {file_path.name}...")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return

    topic_name = data.get('topic', 'Unknown')
    messages = data.get('messages', [])
    
    if not messages:
        print("   ⚠️ Empty topic.")
        return

    print(f"   📊 {len(messages)} messages found. Preparing for AI analysis...")

    # 1. Prepare Transcript
    transcript = f"TÓPICO: {topic_name}\n\n"
    for msg in messages:
        date = msg.get('date', '')
        sender = msg.get('from', 'Unknown')
        text = msg.get('text', '')
        
        # Skip empty or service messages without text (unless useful)
        if not text or isinstance(text, list): 
            # Handle list text (entities) if simple
            if isinstance(text, list):
                text_parts = []
                for part in text:
                    if isinstance(part, str): text_parts.append(part)
                    elif isinstance(part, dict): text_parts.append(part.get('text', ''))
                text = "".join(text_parts)
            else:
                continue
                
        transcript += f"[{date}] {sender}: {text}\n"

    # 2. Split into chunks if too huge (o1-mini has 128k context, usually enough for a topic)
    # But let's limit to ~50k characters per chunk to be safe and efficient
    MAX_CHARS = 100000
    chunks = [transcript[i:i+MAX_CHARS] for i in range(0, len(transcript), MAX_CHARS)]
    
    print(f"   🧩 Split into {len(chunks)} chunks for processing.")

    for i, chunk in enumerate(chunks):
        print(f"   🤖 Processing chunk {i+1}/{len(chunks)} with {model}...")
        await analyze_and_save(chunk, topic_name)

async def analyze_and_save(transcript_chunk: str, topic_name: str):
    prompt = f"""Você é um analista de conhecimento especializado em engenharia reversa de comunidades técnicas.

TAREFA: Analisar o seguinte histórico de chat do grupo "{topic_name}" e extrair CONCEITOS TÉCNICOS e INSIGHTS.

HISTÓRICO:
{transcript_chunk}

OBJETIVO: Identificar conhecimento que vale a pena ser salvo na memória de longo prazo da IA.
Foque em: Ferramentas, Configurações, Soluções de Erros, Melhores Práticas, Opiniões Consubstanciadas, Links Relevantes.
Ignore: Conversa furada, "bom dia", mensagens curtas sem contexto.

RETORNE APENAS UM JSON (sem markdown) com a seguinte estrutura:
{{
  "concepts": [
    {{
      "name": "Nome do Conceito (Curto e Único)",
      "category": "Categoria (ex: LLMs, Dev, Tools, VibeCode)",
      "description": "Explicação detalhada e técnica do que foi aprendido sobre isso neste chat.",
      "confidence": 0.9
    }}
  ]
}}
"""

    models_to_try = [model, "gpt-4o", "gpt-4o-mini"]
    
    for current_model in models_to_try:
        try:
            print(f"   🤖 Processing chunk with {current_model}...")
            response = client.chat.completions.create(
                model=current_model,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.choices[0].message.content
            # Clean markdown if present
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
                
            result = json.loads(content)
            concepts = result.get('concepts', [])
            
            print(f"   ✅ Extracted {len(concepts)} concepts using {current_model}.")
            
            # Save to DB
            save_concepts(concepts, topic_name)
            return # Success, stop trying models
            
        except Exception as e:
            # Check if it is a model error
            error_msg = str(e)
            if "model_not_found" in error_msg or "404" in error_msg:
                print(f"   ⚠️ Model {current_model} not available. Trying next...")
                continue
            else:
                print(f"   ❌ Error in AI processing: {e}")
                break # Non-model error, stop

def save_concepts(concepts: List[Dict], source_topic: str):
    with db.get_cursor() as cursor:
        for c in concepts:
            # Check if exists
            cursor.execute("SELECT concept_id, current_understanding FROM knowledge_current WHERE concept_name ILIKE %s", (c['name'],))
            existing = cursor.fetchone()
            
            if existing:
                # Update (append info)
                new_understanding = existing['current_understanding'] + "\n\n[Update " + source_topic + "]: " + c['description']
                cursor.execute("""
                    UPDATE knowledge_current 
                    SET current_understanding = %s, last_updated = NOW()
                    WHERE concept_id = %s
                """, (new_understanding, existing['concept_id']))
                # print(f"      Updated: {c['name']}")
            else:
                # Insert
                new_id = str(uuid.uuid4())
                cursor.execute("""
                    INSERT INTO knowledge_current (concept_id, concept_name, category, current_understanding, confidence_score, metadata)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (new_id, c['name'], c['category'], c['description'], c.get('confidence', 0.8), json.dumps({"source": source_topic})))
                # print(f"      Created: {c['name']}")

async def main():
    parser = argparse.ArgumentParser(description='Ingest topic JSON files')
    parser.add_argument('target', help='Path to topic file or directory')
    args = parser.parse_args()
    
    target = Path(args.target)
    
    if target.is_file():
        await process_topic_file(target)
    elif target.is_dir():
        files = list(target.glob("*.json"))
        print(f"Found {len(files)} files in {target}")
        for f in files:
            await process_topic_file(f)
    else:
        print("Invalid path")

if __name__ == "__main__":
    asyncio.run(main())
