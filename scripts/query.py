"""
Knowledge Query Tool - CLI Interface
Interactive tool to query and explore the knowledge base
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
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.CYAN}{'='*60}\n{text}\n{'='*60}{Colors.END}")

def print_concept(concept):
    print(f"\n{Colors.GREEN}✨ {concept['concept_name']}{Colors.END}")
    print(f"   {Colors.YELLOW}Categoria:{Colors.END} {concept['category']}")
    print(f"   {Colors.YELLOW}Entendimento:{Colors.END} {concept['current_understanding']}")
    print(f"   {Colors.YELLOW}Confiança:{Colors.END} {concept['confidence_score']:.2f}")
    print(f"   {Colors.YELLOW}Atualizado:{Colors.END} {concept['last_updated']}")

def list_all_concepts():
    """List all concepts in knowledge base"""
    print_header("📚 TODOS OS CONCEITOS")
    
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT concept_name, category, current_understanding, 
                   confidence_score, last_updated
            FROM knowledge_current
            ORDER BY last_updated DESC
        """)
        concepts = cursor.fetchall()
        
        if concepts:
            for c in concepts:
                print_concept(c)
            print(f"\n{Colors.BLUE}Total: {len(concepts)} conceitos{Colors.END}")
        else:
            print(f"\n{Colors.YELLOW}⚠️  Nenhum conceito no banco ainda.{Colors.END}")
            print("   O sistema está capturando mensagens. Aguarde processamento.")

def search_concepts(query):
    """Search concepts by keyword"""
    print_header(f"🔍 BUSCA: '{query}'")
    
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT concept_name, category, current_understanding, 
                   confidence_score, last_updated
            FROM knowledge_current
            WHERE concept_name ILIKE %s
               OR category ILIKE %s
               OR current_understanding ILIKE %s
            ORDER BY confidence_score DESC
        """, (f'%{query}%', f'%{query}%', f'%{query}%'))
        
        results = cursor.fetchall()
        
        if results:
            for c in results:
                print_concept(c)
            print(f"\n{Colors.BLUE}Encontrados: {len(results)} conceitos{Colors.END}")
        else:
            print(f"\n{Colors.YELLOW}❌ Nenhum resultado para '{query}'{Colors.END}")

def view_by_category(category):
    """View concepts by category"""
    print_header(f"📁 CATEGORIA: {category}")
    
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT concept_name, current_understanding, confidence_score, last_updated
            FROM knowledge_current
            WHERE category = %s
            ORDER BY confidence_score DESC
        """, (category,))
        
        results = cursor.fetchall()
        
        if results:
            for c in results:
                print(f"\n{Colors.GREEN}• {c['concept_name']}{Colors.END}")
                print(f"  {c['current_understanding'][:100]}...")
                print(f"  Confiança: {c['confidence_score']:.2f} | {c['last_updated']}")
            print(f"\n{Colors.BLUE}Total: {len(results)} conceitos{Colors.END}")
        else:
            print(f"\n{Colors.YELLOW}❌ Nenhum conceito na categoria '{category}'{Colors.END}")

def list_categories():
    """List all categories"""
    print_header("📂 CATEGORIAS DISPONÍVEIS")
    
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT category, COUNT(*) as count
            FROM knowledge_current
            GROUP BY category
            ORDER BY count DESC
        """)
        categories = cursor.fetchall()
        
        if categories:
            for cat in categories:
                print(f"  {Colors.MAGENTA}▸ {cat['category']}{Colors.END}: {cat['count']} conceitos")
        else:
            print(f"\n{Colors.YELLOW}⚠️  Nenhuma categoria ainda{Colors.END}")

def view_evolution(concept_name):
    """View evolution timeline of a concept"""
    print_header(f"📈 EVOLUÇÃO: {concept_name}")
    
    with db.get_cursor() as cursor:
        # Get concept_id
        cursor.execute("""
            SELECT concept_id FROM knowledge_current
            WHERE concept_name ILIKE %s
            LIMIT 1
        """, (concept_name,))
        
        concept = cursor.fetchone()
        
        if not concept:
            print(f"\n{Colors.YELLOW}❌ Conceito '{concept_name}' não encontrado{Colors.END}")
            return
        
        # Get evolution
        cursor.execute("""
            SELECT event_type, old_state, new_state, reason, timestamp
            FROM knowledge_evolution
            WHERE concept_id = %s
            ORDER BY timestamp ASC
        """, (concept['concept_id'],))
        
        events = cursor.fetchall()
        
        if events:
            for e in events:
                print(f"\n{Colors.CYAN}➜ {e['timestamp']}{Colors.END}")
                print(f"   {Colors.YELLOW}Tipo:{Colors.END} {e['event_type']}")
                if e['old_state']:
                    print(f"   {Colors.YELLOW}Estado anterior:{Colors.END} {e['old_state'][:80]}...")
                print(f"   {Colors.GREEN}Novo estado:{Colors.END} {e['new_state'][:80]}...")
                if e['reason']:
                    print(f"   {Colors.YELLOW}Razão:{Colors.END} {e['reason'][:80]}...")
            
            print(f"\n{Colors.BLUE}Total: {len(events)} eventos{Colors.END}")
        else:
            print(f"\n{Colors.YELLOW}⚠️  Nenhuma evolução registrada ainda{Colors.END}")

def view_debates():
    """View active debates"""
    print_header("⚔️  DEBATES ATIVOS")
    
    with db.get_cursor() as cursor:
        cursor.execute("""
            SELECT d.question, d.positions, kc.concept_name, d.created_at
            FROM debates d
            JOIN knowledge_current kc ON d.concept_id = kc.concept_id
            WHERE d.resolved = false
            ORDER BY d.created_at DESC
        """)
        
        debates = cursor.fetchall()
        
        if debates:
            for debate in debates:
                print(f"\n{Colors.MAGENTA}❓ {debate['question']}{Colors.END}")
                print(f"   {Colors.YELLOW}Conceito:{Colors.END} {debate['concept_name']}")
                print(f"   {Colors.YELLOW}Posições:{Colors.END}")
                
                positions = json.loads(debate['positions']) if isinstance(debate['positions'], str) else debate['positions']
                for pos in positions:
                    print(f"     • {pos.get('position', 'Unknown')}: {pos.get('understanding', '')[:60]}...")
                
                print(f"   {Colors.YELLOW}Criado:{Colors.END} {debate['created_at']}")
            
            print(f"\n{Colors.BLUE}Total: {len(debates)} debates ativos{Colors.END}")
        else:
            print(f"\n{Colors.GREEN}✅ Nenhum debate ativo{Colors.END}")

def show_stats():
    """Show system statistics"""
    print_header("📊 ESTATÍSTICAS DO SISTEMA")
    
    with db.get_cursor() as cursor:
        # Messages
        cursor.execute("SELECT COUNT(*) as count FROM messages")
        msg_count = cursor.fetchone()['count']
        print(f"{Colors.YELLOW}Mensagens capturadas:{Colors.END} {msg_count}")
        
        # Concepts
        cursor.execute("SELECT COUNT(*) as count FROM knowledge_current")
        concept_count = cursor.fetchone()['count']
        print(f"{Colors.YELLOW}Conceitos extraídos:{Colors.END} {concept_count}")
        
        # Evolution events
        cursor.execute("SELECT COUNT(*) as count FROM knowledge_evolution")
        evolution_count = cursor.fetchone()['count']
        print(f"{Colors.YELLOW}Eventos de evolução:{Colors.END} {evolution_count}")
        
        # Debates
        cursor.execute("SELECT COUNT(*) as count FROM debates WHERE resolved = false")
        debate_count = cursor.fetchone()['count']
        print(f"{Colors.YELLOW}Debates ativos:{Colors.END} {debate_count}")
        
        # Recent activity
        cursor.execute("""
            SELECT COUNT(*) as count FROM messages
            WHERE timestamp > NOW() - INTERVAL '1 hour'
        """)
        recent = cursor.fetchone()['count']
        print(f"{Colors.YELLOW}Mensagens (última hora):{Colors.END} {recent}")

def show_menu():
    """Show interactive menu"""
    print(f"\n{Colors.CYAN}{'='*60}")
    print("🧠 TELEGRAM AI MEMORY SYSTEM - QUERY TOOL")
    print(f"{'='*60}{Colors.END}")
    print(f"\n{Colors.GREEN}Comandos disponíveis:{Colors.END}")
    print("  1. list              - Listar todos os conceitos")
    print("  2. search <termo>    - Buscar por palavra-chave")
    print("  3. categories        - Ver categorias disponíveis")
    print("  4. category <nome>   - Ver conceitos de uma categoria")
    print("  5. evolution <nome>  - Ver evolução de um conceito")
    print("  6. debates           - Ver debates ativos")
    print("  7. stats             - Estatísticas do sistema")
    print("  8. help              - Mostrar este menu")
    print("  9. exit              - Sair")
    print()

def main():
    """Main interactive loop"""
    show_menu()
    
    while True:
        try:
            cmd = input(f"{Colors.BLUE}query> {Colors.END}").strip()
            
            if not cmd:
                continue
            
            parts = cmd.split(maxsplit=1)
            command = parts[0].lower()
            arg = parts[1] if len(parts) > 1 else None
            
            if command in ['exit', 'quit', 'q']:
                print(f"\n{Colors.GREEN}👋 Até logo!{Colors.END}\n")
                break
            
            elif command in ['help', 'h', '?']:
                show_menu()
            
            elif command in ['list', 'l', '1']:
                list_all_concepts()
            
            elif command in ['search', 's', '2']:
                if arg:
                    search_concepts(arg)
                else:
                    print(f"{Colors.YELLOW}Uso: search <termo>{Colors.END}")
            
            elif command in ['categories', 'cats', '3']:
                list_categories()
            
            elif command in ['category', 'cat', '4']:
                if arg:
                    view_by_category(arg)
                else:
                    print(f"{Colors.YELLOW}Uso: category <nome>{Colors.END}")
            
            elif command in ['evolution', 'evo', '5']:
                if arg:
                    view_evolution(arg)
                else:
                    print(f"{Colors.YELLOW}Uso: evolution <nome_conceito>{Colors.END}")
            
            elif command in ['debates', 'd', '6']:
                view_debates()
            
            elif command in ['stats', 'st', '7']:
                show_stats()
            
            else:
                print(f"{Colors.YELLOW}❌ Comando desconhecido. Digite 'help' para ver os comandos.{Colors.END}")
        
        except KeyboardInterrupt:
            print(f"\n{Colors.GREEN}👋 Até logo!{Colors.END}\n")
            break
        except Exception as e:
            print(f"{Colors.YELLOW}❌ Erro: {e}{Colors.END}")

if __name__ == '__main__':
    main()
