"""
AI Processor - o1-mini Integration
Autonomous knowledge extraction and evolution tracking
"""
import json
import logging
from typing import Dict, List, Optional
from datetime import datetime
import uuid

from openai import OpenAI
from database import db
from config import settings

logger = logging.getLogger(__name__)


class AIProcessor:
    """AI-powered message processor using o1-mini"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model
    
    async def process_message(self, message_data: Dict) -> Dict:
        """
        Process a message with o1-mini
        Returns decision on how to update knowledge layers
        """
        logger.info(f"🤖 Processing message with {self.model}...")
        
        # Get existing knowledge context
        context = self._get_knowledge_context()
        
        # Analyze message
        analysis = await self._analyze_with_o1(message_data, context)
        
        # Execute decision
        if analysis['action'] != 'ignore':
            await self._update_knowledge(analysis)
        
        return analysis
    
    def _get_knowledge_context(self) -> str:
        """Get current knowledge state for context"""
        try:
            with db.get_cursor() as cursor:
                cursor.execute("""
                    SELECT concept_name, category, current_understanding, confidence_score
                    FROM knowledge_current
                    ORDER BY last_updated DESC
                    LIMIT 50
                """)
                concepts = cursor.fetchall()
            
            if not concepts:
                return "No existing knowledge in database."
            
            context_parts = []
            for c in concepts:
                context_parts.append(
                    f"- {c['concept_name']} ({c['category']}): {c['current_understanding'][:100]}..."
                )
            
            return "\n".join(context_parts)
        
        except Exception as e:
            logger.error(f"Error getting context: {e}")
            return "Error retrieving context."
    
    async def _analyze_with_o1(self, message_data: Dict, context: str) -> Dict:
        """Analyze message with o1-mini"""
        
        prompt = f"""Você é um sistema de análise de conhecimento evolutivo especializado em IA.

MENSAGEM NOVA:
Grupo: {message_data['group_name']}
Autor: {message_data['author_id']}
Data: {message_data['timestamp']}
Conteúdo: {message_data['content']}

CONHECIMENTO ATUAL NO SISTEMA:
{context}

TAREFA: Analise esta mensagem e decida:

1. A mensagem contém conhecimento relevante? (sim/não)
2. Se sim, qual ação tomar:
   - "add": Adicionar novo conceito (não existe ainda)
   - "update": Atualizar conceito existente (nova informação)
   - "contradict": Contradiz conhecimento atual (registrar debate)
   - "complement": Complementa conceito existente (adicionar contexto)
   - "ignore": Não é relevante

3. Se relevante, extraia:
   - Nome do conceito
   - Categoria (LLMs, Automação, Prompts, Ferramentas, etc)
   - Conhecimento/entendimento atual
   - Confiança (0.0-1.0)
   - Se contradiz algo, qual conceito e por quê

RESPONDA APENAS COM JSON VÁLIDO:
{{
  "relevant": true|false,
  "action": "add|update|contradict|complement|ignore",
  "concept": {{
    "name": "Nome Conceito",
    "category": "categoria",
    "understanding": "descrição clara",
    "confidence": 0.8,
    "sources": [{{"type": "message", "id": {message_data['message_id']}}}]
  }},
  "reasoning": "Por que esta decisão foi tomada",
  "contradiction": {{
    "existing_concept": "nome",
    "reason": "por que contradiz"
  }}
}}
"""
        
        try:
            # Note: o1-mini doesn't support system messages
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            result_text = response.choices[0].message.content
            
            # Parse JSON response
            result = json.loads(result_text)
            
            logger.info(f"   Action: {result.get('action', 'unknown')}")
            logger.info(f"   Reasoning: {result.get('reasoning', '')[:100]}...")
            
            return result
        
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse o1-mini response as JSON: {e}")
            return {"relevant": False, "action": "ignore"}
        
        except Exception as e:
            logger.error(f"Error in o1-mini analysis: {e}")
            return {"relevant": False, "action": "ignore"}
    
    async def _update_knowledge(self, analysis: Dict):
        """Update knowledge layers based on analysis"""
        
        if not analysis.get('relevant') or 'concept' not in analysis:
            return
        
        action = analysis['action']
        concept = analysis['concept']
        
        try:
            with db.get_cursor() as cursor:
                if action == 'add':
                    # Add new concept
                    concept_id = str(uuid.uuid4())
                    
                    cursor.execute("""
                        INSERT INTO knowledge_current
                        (concept_id, concept_name, category, current_understanding, confidence_score, metadata)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (
                        concept_id,
                        concept['name'],
                        concept['category'],
                        concept['understanding'],
                        concept.get('confidence', 0.8),
                        json.dumps({'sources': concept.get('sources', [])})
                    ))
                    
                    # Record evolution
                    cursor.execute("""
                        INSERT INTO knowledge_evolution
                        (concept_id, event_type, new_state, reason)
                        VALUES (%s, 'creation', %s, %s)
                    """, (
                        concept_id,
                        concept['understanding'],
                        analysis.get('reasoning', '')
                    ))
                    
                    logger.info(f"   ✅ Added new concept: {concept['name']}")
                
                elif action in ['update', 'complement']:
                    # Update existing concept
                    # Find concept_id first
                    cursor.execute("""
                        SELECT concept_id, current_understanding
                        FROM knowledge_current
                        WHERE concept_name ILIKE %s
                        LIMIT 1
                    """, (concept['name'],))
                    
                    existing = cursor.fetchone()
                    
                    if existing:
                        old_understanding = existing['current_understanding']
                        
                        # Update
                        cursor.execute("""
                            UPDATE knowledge_current
                            SET current_understanding = %s,
                                confidence_score = %s,
                                last_updated = NOW()
                            WHERE concept_id = %s
                        """, (
                            concept['understanding'],
                            concept.get('confidence', 0.8),
                            existing['concept_id']
                        ))
                        
                        # Record evolution
                        cursor.execute("""
                            INSERT INTO knowledge_evolution
                            (concept_id, event_type, old_state, new_state, reason)
                            VALUES (%s, %s, %s, %s, %s)
                        """, (
                            existing['concept_id'],
                            'update' if action == 'update' else 'complement',
                            old_understanding,
                            concept['understanding'],
                            analysis.get('reasoning', '')
                        ))
                        
                        logger.info(f"   ✅ Updated concept: {concept['name']}")
                
                elif action == 'contradict':
                    # Register contradiction/debate
                    contradiction = analysis.get('contradiction', {})
                    
                    # Find existing concept
                    cursor.execute("""
                        SELECT concept_id FROM knowledge_current
                        WHERE concept_name ILIKE %s
                        LIMIT 1
                    """, (contradiction.get('existing_concept', ''),))
                    
                    existing = cursor.fetchone()
                    
                    if existing:
                        cursor.execute("""
                            INSERT INTO debates
                            (concept_id, question, positions, resolved)
                            VALUES (%s, %s, %s, false)
                        """, (
                            existing['concept_id'],
                            contradiction.get('reason', 'Contradiction detected'),
                            json.dumps([
                                {"position": "existing", "understanding": "current state"},
                                {"position": "new", "understanding": concept['understanding']}
                            ])
                        ))
                        
                        logger.info(f"   ⚠️  Registered contradiction for: {concept['name']}")
            
            logger.info("   💾 Knowledge layers updated successfully")
        
        except Exception as e:
            logger.error(f"   ❌ Error updating knowledge: {e}")


# Global instance
ai_processor = AIProcessor()
