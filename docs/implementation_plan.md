# Sistema de Memória Semântica Evolutiva para Telegram
## Plano de Implementação Técnica

---

## ⚠️ REGRA FUNDAMENTAL: PROJETO 100% NOVO

> **CRÍTICO:** Este projeto usa apenas **contas novas** e **repositórios novos**.  
> ❌ Nenhuma conta existente  
> ❌ Nenhum repositório existente  
> ✅ Tudo criado exclusivamente para este sistema

---

## Visão Geral

Sistema de IA autônoma que monitora 10+ grupos do Telegram sobre **Inteligência Artificial**, processa todo conteúdo (mensagens HTML, vídeos YouTube, PDFs), e constrói uma **memória semântica evolutiva** em 3 camadas que permite consultas inteligentes com raciocínio lógico e contexto temporal.

### Características Principais
- ✅ Operação **on-demand** (sincroniza quando você liga a máquina)
- ✅ Backend **self-hosted** (Windows, 16GB RAM, i5, SSD) + **Cloudflare Tunnel**
- ✅ Frontend **Netlify** (grátis, acessível de qualquer navegador)
- ✅ Memória evolutiva **autônoma** (resolve contradições sem intervenção)
- ✅ Interface **web** para pesquisas profundas com visualizações
- ✅ Custo **~$21/mês** (apenas API o1-mini)
- ✅ Bootstrap de **2-4 meses** de histórico (~$62 one-time)

---

## Arquitetura do Sistema

```mermaid
graph TB
    subgraph "TELEGRAM"
        TG[Grupos/Subgrupos]
    end
    
    subgraph "INGESTÃO (Local)"
        UB[Userbot<br/>Telethon]
        SYNC[Sync Manager<br/>Checkpoint System]
    end
    
    subgraph "PROCESSAMENTO (Local)"
        PARSE[Parser HTML]
        YT[YouTube Extractor<br/>Transcripts API]
        PDF[PDF Processor]
        EMBED[Embeddings<br/>OpenAI]
    end
    
    subgraph "DECISÃO AUTÔNOMA (Local)"
        O1[o1-mini<br/>Reasoning Engine]
        COMP[Comparador<br/>Semântico]
    end
    
    subgraph "MEMÓRIA (Local - Windows)"
        L1[(Layer 1<br/>Histórico Imutável<br/>PostgreSQL)]
        L2[(Layer 2<br/>Estado Atual<br/>PostgreSQL)]
        L3[(Layer 3<br/>Timeline Evolutiva<br/>PostgreSQL)]
        VDB[(Vector DB<br/>Qdrant)]
    end
    
    subgraph "BACKEND (Local)"
        API[FastAPI<br/>localhost:8000]
        RAG[RAG System<br/>Retrieval]
        CF[Cloudflare Tunnel<br/>URL pública]
    end
    
    subgraph "FRONTEND (Netlify - Cloud)"
        WEB[React App<br/>Build Estático]
    end
    
    TG -->|mensagens| UB
    UB --> SYNC
    SYNC -->|HTML| PARSE
    SYNC -->|YouTube URLs| YT
    SYNC -->|PDFs| PDF
    
    PARSE --> EMBED
    YT --> EMBED
    PDF --> EMBED
    
    EMBED --> VDB
    EMBED --> COMP
    
    COMP --> O1
    O1 -->|decisão autônoma| L1
    O1 -->|atualiza| L2
    O1 -->|registra evolução| L3
    
    API --> RAG
    RAG --> VDB
    RAG --> L1
    RAG --> L2
    RAG --> L3
    RAG --> O1
    
    API --> CF
    CF -->|HTTPS público| WEB
    WEB -->|consultas usuário| CF
```

---

## Componentes Detalhados

### 1. Userbot Telegram (Telethon)

**Responsabilidades:**
- Conectar em 10+ grupos/subgrupos simultaneamente
- Detectar novas mensagens desde o último checkpoint
- Classificar conteúdo (texto HTML, YouTube, PDF)
- Enviar para fila de processamento

**Tecnologias:**
- `Telethon` (biblioteca async para Telegram)
- `SQLite` (checkpoint: última msg processada por grupo)

**Fluxo:**
```python
# Pseudocódigo
async def sync_groups():
    for group in monitored_groups:
        last_checkpoint = get_checkpoint(group.id)
        new_messages = await client.get_messages(
            group, 
            min_id=last_checkpoint
        )
        
        for msg in new_messages:
            content_type = detect_type(msg)  # HTML, YouTube, PDF
            queue.add({
                'group_id': group.id,
                'msg_id': msg.id,
                'timestamp': msg.date,
                'type': content_type,
                'content': msg.text or msg.media
            })
        
        update_checkpoint(group.id, new_messages[-1].id)
```

---

### 2. Pipeline de Processamento

#### 2.1 Parser HTML
**Entrada:** Mensagem HTML do Telegram  
**Saída:** Texto limpo em Markdown + conceitos extraídos

**Stack:**
- `beautifulsoup4` (parsing HTML)
- `html2text` ou `markdownify` (conversão)
- `DOMPurify` (sanitização)

**Processo:**
1. Remove tags desnecessárias (`<script>`, `<style>`)
2. Converte para Markdown limpo
3. Remove emojis excessivos (configurável)
4. Extrai URLs, menções, hashtags

---

#### 2.2 YouTube Extractor
**Entrada:** URL do YouTube  
**Saída:** Transcrição completa + metadados

**Stack:**
- `youtube-transcript-api` (legendas grátis)
- `yt-dlp` (metadados sem download)

**Fluxo:**
```python
def process_youtube(url):
    video_id = extract_video_id(url)
    
    # Tenta obter transcrição
    try:
        transcript = YouTubeTranscriptApi.get_transcript(
            video_id, 
            languages=['pt', 'pt-BR', 'en']
        )
        text = ' '.join([t['text'] for t in transcript])
    except:
        text = None  # Marca como "sem transcrição"
    
    # Metadados (grátis)
    metadata = yt_dlp.extract_info(url, download=False)
    
    return {
        'video_id': video_id,
        'title': metadata['title'],
        'description': metadata['description'],
        'duration': metadata['duration'],
        'transcript': text
    }
```

**Custo:** $0 (100% grátis)

---

#### 2.3 PDF Processor
**Entrada:** Arquivo PDF  
**Saída:** Texto completo extraído

**Stack:**
- `pypdf2` ou `pdfplumber` (extração)
- `pytesseract` (OCR se necessário)

---

### 3. Sistema de Memória Evolutiva (3 Camadas)

#### Layer 1: Histórico Imutável
**Schema PostgreSQL:**
```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY,
    group_id VARCHAR(255),
    subgroup_id VARCHAR(255),
    timestamp TIMESTAMPTZ,
    author VARCHAR(255),
    content_type VARCHAR(50), -- 'text', 'youtube', 'pdf'
    raw_content TEXT,
    processed_content TEXT,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_messages_timestamp ON messages(timestamp);
CREATE INDEX idx_messages_group ON messages(group_id, subgroup_id);
```

**Propósito:** Arquivo histórico completo, nunca deletado ou modificado.

---

#### Layer 2: Estado Atual do Conhecimento
**Schema PostgreSQL:**
```sql
CREATE TABLE knowledge_current (
    concept_id UUID PRIMARY KEY,
    concept_name VARCHAR(500),
    category VARCHAR(255),
    current_understanding TEXT, -- Verdade vigente
    confidence_score FLOAT, -- 0-1
    last_updated TIMESTAMPTZ,
    sources JSONB, -- Array de message_ids que sustentam isso
    metadata JSONB
);

CREATE INDEX idx_knowledge_category ON knowledge_current(category);
CREATE INDEX idx_knowledge_updated ON knowledge_current(last_updated);
```

**Propósito:** Representação atual do que a comunidade acredita/sabe.

---

#### Layer 3: Timeline Evolutiva
**Schema PostgreSQL:**
```sql
CREATE TABLE knowledge_evolution (
    evolution_id UUID PRIMARY KEY,
    concept_id UUID REFERENCES knowledge_current(concept_id),
    timestamp TIMESTAMPTZ,
    event_type VARCHAR(50), -- 'created', 'updated', 'corrected', 'contradicted'
    previous_state TEXT,
    new_state TEXT,
    reason TEXT, -- Por que mudou
    source_message_id UUID REFERENCES messages(id),
    metadata JSONB
);

CREATE INDEX idx_evolution_concept ON knowledge_evolution(concept_id, timestamp);
```

**Propósito:** Rastreamento completo de como as ideias evoluíram.

---

### 4. Motor de Decisão Autônomo (o1-mini)

**Responsabilidade:** Para cada mensagem nova, decidir:
- **Substituir** conhecimento antigo?
- **Corrigir** informação errada?
- **Complementar** com nova perspectiva?
- **Contradizer** (marcar debate)?
- **Criar** novo conceito?

**Prompt System:**
```python
async def analyze_message(message, current_knowledge):
    prompt = f"""
Você é um analista autônomo de conhecimento evolutivo.

CONTEXTO ATUAL DA COMUNIDADE:
{json.dumps(current_knowledge, indent=2)}

NOVA MENSAGEM CAPTURADA:
- Grupo: {message.group}
- Timestamp: {message.timestamp}
- Autor: {message.author}
- Conteúdo: {message.content}

TAREFA:
Analise se essa mensagem:
1. SUBSTITUI conhecimento antigo (nova informação mais precisa)
2. CORRIGE erro anterior (contradiz com fonte confiável)
3. COMPLEMENTA (adiciona perspectiva)
4. CONTRADIZ (opinião divergente sem consenso)
5. CRIA novo conceito (tema inédito)

RESPONDA EM JSON:
{{
  "action": "substituir|corrigir|complementar|contradizer|criar",
  "concept_id": "uuid ou null se novo",
  "concept_name": "nome do conceito",
  "reasoning": "explicação lógica da decisão",
  "confidence": 0.0-1.0,
  "extract": {{
    "key_concepts": ["conceito1", "conceito2"],
    "category": "categoria",
    "summary": "resumo curto em 1-2 linhas"
  }}
}}
"""
    
    response = await openai.ChatCompletion.create(
        model="o1-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    
    decision = json.loads(response.choices[0].message.content)
    
    # Executa ação automaticamente
    await execute_action(decision, message)
```

**Custo por mensagem:** ~$0.009 (eficiente)

---

### 5. Sistema de Consulta (RAG + o1-mini)

**Fluxo de Consulta do Usuário:**

```python
async def answer_query(user_question):
    # 1. Busca semântica no Qdrant
    query_embedding = get_embedding(user_question)
    relevant_docs = qdrant.search(
        collection_name="knowledge",
        query_vector=query_embedding,
        limit=10
    )
    
    # 2. Busca timeline se houver palavra-chave temporal
    if contains_temporal_keyword(user_question):
        timeline = get_evolution_timeline(extract_concept(user_question))
    else:
        timeline = None
    
    # 3. Contexto atual
    current_state = get_current_knowledge(extract_concepts(user_question))
    
    # 4. Prompt para o1-mini
    prompt = f"""
Você é um assistente analítico que responde perguntas baseado APENAS na memória semântica da comunidade.

PERGUNTA DO USUÁRIO:
{user_question}

CONHECIMENTO ATUAL DA COMUNIDADE:
{json.dumps(current_state, indent=2)}

DOCUMENTOS RELEVANTES:
{format_docs(relevant_docs)}

{f"EVOLUÇÃO TEMPORAL:\n{format_timeline(timeline)}" if timeline else ""}

INSTRUÇÕES:
- Responda de forma clara, analítica e precisa
- Cite fontes (mensagens originais) quando relevante
- Se a pergunta envolve evolução, explique cronologicamente
- Se houver contradições, apresente ambos os lados
- NUNCA alucine ou invente informações
- Use raciocínio lógico

RESPOSTA:
"""
    
    response = await openai.ChatCompletion.create(
        model="o1-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    
    return {
        'answer': response.choices[0].message.content,
        'sources': [doc.metadata for doc in relevant_docs],
        'timeline': timeline if timeline else None
    }
```

---

## Interface Web

### Funcionalidades

#### 1. Barra de Consulta
- Search bar inteligente
- Autocompletar com conceitos existentes
- Histórico de perguntas

#### 2. Visualização de Timeline
```javascript
// Exemplo com D3.js ou Recharts
<TimelineChart 
  concept="GPT-5"
  events={[
    { date: '2024-01-10', state: 'Lançamento previsto março' },
    { date: '2024-02-02', state: 'Adiamento confirmado' },
    { date: '2024-03-15', state: 'Nova data: junho' }
  ]}
/>
```

#### 3. Mapa Hierárquico
```
Comunidade IA
├─ Grupo: IA para Marketing
│  ├─ Subgrupo: Copywriting
│  ├─ Subgrupo: Anúncios
│  └─ Subgrupo: SEO
├─ Grupo: IA para Código
│  ├─ Subgrupo: Python
│  └─ Subgrupo: JavaScript
└─ Grupo: IA Generativa
   ├─ Subgrupo: Imagens
   └─ Subgrupo: Vídeos
```

#### 4. Dashboard de Insights
- Conceitos mais discutidos (ranking)
- Debates ativos (contradições não resolvidas)
- Evolução de ideias (gráficos)
- Autores mais influentes

---

## Stack Tecnológico Completo

### Backend
- **Python 3.11+**
- **FastAPI** (API REST)
- **Telethon** (Telegram userbot)
- **PostgreSQL 15** (bancos relacionais)
- **Qdrant** (vector database local)
- **youtube-transcript-api** (transcrições)
- **beautifulsoup4** (parsing HTML)
- **pypdf2** (PDFs)

### Frontend
- **React** (ou Vue.js)
- **Recharts** ou **D3.js** (visualizações)
- **TailwindCSS** (styling)
- **React Query** (state management)

### APIs Externas
- **OpenAI o1-mini** (raciocínio)
- **OpenAI Embeddings** (text-embedding-3-small)

### Infraestrutura
- **Windows 11** (host)
- **Docker** (opcional, para isolar serviços)
- **Nginx** (reverse proxy local)

---

## Custos Detalhados

### Bootstrap (One-Time) - ESTRATÉGIA MANUAL

**Método:** Processamento manual via Claude (Antigravity Inner)

| Item | Método | Custo |
|------|--------|-------|
| Exportar histórico Telegram | Manual (JSON export) | $0 |
| Processar via Claude Inner | Ctrl+C/V + Prompt robusto | $0 |
| Estruturar e salvar no PostgreSQL | Script Python local | $0 |
| **TOTAL BOOTSTRAP** | | **$0** ✅ |

**Tempo estimado:** 2-4 horas (trabalho manual único)

---

### Operação Mensal (Automática com o1-mini)

| Item | Volume | Custo Unitário | Total |
|------|--------|----------------|-------|
| **Processamento Automático** | | | |
| Processar 2.250 msgs/mês | 5.6M tokens input | $3/1M | $16.80 |
| Gerar decisões autônomas | 340k tokens output | $12/1M | $4.08 |
| **Consultas Usuário** | | | |
| Perguntas (50/mês) | 1M tokens input | $3/1M | $3.00 |
| Respostas elaboradas | 500k tokens output | $12/1M | $6.00 |
| **Embeddings** | | | |
| Novos embeddings | 3M tokens | $0.020/1M | $0.06 |
| **TOTAL MENSAL** | | | **$29.94** |

> **Otimização realista:** Com prompts otimizados, custo pode cair para **$20-25/mês**.

---

### Comparação de Estratégias de Bootstrap

| Estratégia | Custo | Tempo | Qualidade | Escolhida |
|------------|-------|-------|-----------|----------|
| o1-mini automático | $62 | 4-6h (processando) | Excelente | ❌ |
| Gemini Flash automático | $0.02 | 2-3h | Muito boa | ❌ |
| **Claude Inner manual** | **$0** | **2-4h (você)** | **Excelente** | **✅** |
| Sem bootstrap | $0 | 0h | Cresce gradualmente | ❌ |

---

## Bootstrap Manual com Claude (Antigravity Inner)

### Fluxo Completo

**1. Exportar Histórico do Telegram**
```
Telegram Desktop → Abrir grupo → Menu (⋮) → Export chat history
- Formato: JSON
- Período: últimos 2-4 meses  
- Incluir: Mensagens, vídeos (URLs), PDFs
```

**2. Processar com Claude (Antigravity)**

Use este **prompt robusto** ao colar o histórico no Claude:

```markdown
Você é um analista de conhecimento evolutivo especializado em IA.

TAREFA: Processar histórico de mensagens e extrair conhecimento estruturado.

HISTÓRICO (colar aqui o JSON exportado):
[HISTÓRICO]

EXTRAIR:
1. CONCEITOS PRINCIPAIS (tópicos, categorias, relevância)
2. CONHECIMENTO ATUAL (verdade vigente da comunidade)
3. EVOLUÇÃO TEMPORAL (como conceitos mudaram)
4. CONTRADIÇÕES (debates ativos vs resolvidos)
5. FONTES IMPORTANTES (vídeos, mensagens-chave, autores)

FORMATO JSON:
{
  "concepts": [
    {
      "id": "uuid",
      "name": "Nome Conceito",
      "category": "categoria",
      "current_understanding": "o que comunidade sabe HOJE",
      "confidence": 0.0-1.0,
      "evolution_timeline": [
        {"date": "YYYY-MM-DD", "event": "mudança", "state": "como estava"}
      ],
      "sources": [{"type": "message|youtube", "id": "ref", "relevance": "alta|média"}],
      "debates": [{"question": "ponto", "positions": [], "resolved": true|false}]
    }
  ],
  "summary": {
    "total_concepts": 0,
    "top_categories": [],
    "evolution_highlights": [],
    "active_debates": []
  }
}

INSTRUÇÕES:
- Seja factual, NÃO invente
- Debates sem consenso = "resolved": false
- Use timestamps reais
- Mantenha rastreabilidade
```

**3. Importar para PostgreSQL**

Script Python:
```python
# import_bootstrap.py
import json, psycopg2
from datetime import datetime

with open('claude_output.json') as f:
    data = json.load(f)

conn = psycopg2.connect("dbname=telegram_ai user=postgres")
cur = conn.cursor()

for concept in data['concepts']:
    # Layer 2: Estado Atual
    cur.execute("""
        INSERT INTO knowledge_current 
        (concept_id, concept_name, category, current_understanding, confidence_score)
        VALUES (%s, %s, %s, %s, %s)
    """, (concept['id'], concept['name'], concept['category'], 
          concept['current_understanding'], concept['confidence']))
    
    # Layer 3: Timeline
    for event in concept['evolution_timeline']:
        cur.execute("""
            INSERT INTO knowledge_evolution
            (concept_id, timestamp, event_type, new_state, reason)
            VALUES (%s, %s, 'historical', %s, %s)
        """, (concept['id'], event['date'], event['state'], event['event']))

conn.commit()
print(f"✅ {len(data['concepts'])} conceitos importados")
```

**Custo:** $0 | **Tempo:** 2-4 horas

---

## Roadmap de Implementação

### Sprint 1 (Setup) - 3-5 dias
- [x] Escolher tecnologias
- [ ] Configurar ambiente local (Python, PostgreSQL, Qdrant)
- [ ] Criar schemas de banco de dados
- [ ] Configurar API keys OpenAI

### Sprint 2 (Bootstrap Manual) - 1-2 dias
- [ ] Exportar histórico Telegram (JSON)
- [ ] Processar com Claude (Antigravity Inner) + prompt robusto
- [ ] Executar script de importação Python
- [ ] Validar dados no PostgreSQL
- [ ] Gerar embeddings iniciais

### Sprint 3 (MVP Processing) - 7-10 dias
- [ ] Userbot Telegram (sync incremental)
- [ ] Motor de decisão autônomo (o1-mini)
- [ ] Sistema de 3 camadas funcionando
- [ ] Checkpoint system

### Sprint 4 (Interface) - 7-10 dias
- [ ] Backend FastAPI (endpoints básicos)
- [ ] Frontend web (consulta + visualização)
- [ ] Sistema RAG funcional
- [ ] Timeline interativa

### Sprint 5 (Otimização) - 5-7 dias
- [ ] Cache e performance
- [ ] Testes end-to-end
- [ ] Documentação
- [ ] Deploy local finalizado

**Tempo total estimado: 4-6 semanas**

---

## Riscos e Mitigações

| Risco | Probabilidade | Impacto | Mitigação |
|-------|---------------|---------|-----------|
| YouTube sem legendas | Média | Médio | Aceitar como "sem transcrição" |
| o1-mini decide errado | Baixa | Alto | Permitir correção manual via UI |
| Backlog muito grande | Baixa | Médio | Processar em batches menores |
| Custo API maior que previsto | Média | Baixo | Monitorar uso + ajustar prompts |

---

## Setup Completo (Do Zero)

### Contas Novas Necessárias

#### 1. GitHub (NOVO)
- [ ] Criar conta GitHub nova ou usar secundária dedicada
- [ ] Criar repositório: `telegram-ai-memory-system` (privado)
- [ ] Configurar `.gitignore` (não commitar API keys)
- [ ] Estrutura inicial:
  ```
  telegram-ai-memory-system/
  ├── backend/          # FastAPI + processamento
  ├── frontend/         # React (para Netlify)
  ├── scripts/          # Bootstrap e utilitários
  └── README.md
  ```

#### 2. Netlify (NOVA)
- [ ] Criar conta Netlify nova: https://app.netlify.com/signup
- [ ] Conectar com repositório GitHub novo
- [ ] Configurar build settings:
  - Base directory: `frontend`
  - Build command: `npm run build`
  - Publish directory: `frontend/dist`
- [ ] Configurar variável de ambiente: `VITE_API_URL` (URL do Cloudflare Tunnel)

#### 3. Cloudflare (NOVA - opcional, mas recomendado)
- [ ] Criar conta Cloudflare: https://dash.cloudflare.com/sign-up
- [ ] Instalar `cloudflared` no Windows
- [ ] Configurar tunnel persistente (opcional) ou usar quick tunnel

#### 4. Telegram Developer (NOVA)
- [ ] Criar conta Telegram API: https://my.telegram.org
- [ ] Criar nova aplicação
- [ ] Obter `api_id` e `api_hash`
- [ ] **IMPORTANTE:** Use conta Telegram secundária para o userbot (não sua principal)

#### 5. OpenAI (NOVA ou API key isolada)
- [ ] Acessar: https://platform.openai.com
- [ ] Criar projeto novo: "Telegram AI Memory System"
- [ ] Gerar API key dedicada: `sk-proj-...`
- [ ] Configurar billing alert ($30/mês)
- [ ] Habilitar modelos: `o1-mini` e `text-embedding-3-small`

---

## Deployment Strategy

### Backend Local + Cloudflare Tunnel

**Setup do Cloudflare Tunnel:**

```powershell
# 1. Instalar cloudflared (Windows)
winget install cloudflare.cloudflared

# 2. Quando o backend estiver rodando (localhost:8000)
cloudflared tunnel --url http://localhost:8000

# Output exemplo:
# Your quick Tunnel has been created! Visit it at:
# https://random-name-abc123.trycloudflare.com
```

**Persistir o Tunnel (opcional, para URL fixa):**

```powershell
# Login
cloudflared tunnel login

# Criar tunnel nomeado
cloudflared tunnel create telegram-ai-backend

# Configurar (criar config.yml em %USERPROFILE%\.cloudflared\)
# config.yml:
# tunnel: telegram-ai-backend
# credentials-file: C:\Users\<USER>\.cloudflared\<tunnel-id>.json
# ingress:
#   - hostname: api.seudominio.com  # Se tiver domínio próprio
#     service: http://localhost:8000
#   - service: http_status:404

# Rodar persistente
cloudflared tunnel run telegram-ai-backend
```

**Custo:** $0 (100% grátis, sem limites)

---

### Frontend Netlify

**Estrutura do Projeto Frontend:**

```
frontend/
├── src/
│   ├── components/
│   │   ├── SearchBar.jsx
│   │   ├── TimelineView.jsx
│   │   ├── ConceptMap.jsx
│   │   └── InsightsDashboard.jsx
│   ├── pages/
│   │   ├── Home.jsx
│   │   ├── Query.jsx
│   │   └── Timeline.jsx
│   ├── services/
│   │   └── api.js  # Conecta com backend via Cloudflare URL
│   ├── App.jsx
│   └── main.jsx
├── .env.production
├── netlify.toml
├── package.json
└── vite.config.js
```

**`.env.production`:**
```bash
# Atualizar com URL do Cloudflare Tunnel
VITE_API_URL=https://random-name-abc123.trycloudflare.com
```

**`netlify.toml`:**
```toml
[build]
  command = "npm run build"
  publish = "dist"

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200

[build.environment]
  NODE_VERSION = "20"
```

**`src/services/api.js`:**
```javascript
const API_URL = import.meta.env.VITE_API_URL;

export const queryAI = async (question) => {
  const response = await fetch(`${API_URL}/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question })
  });
  return response.json();
};

export const getTimeline = async (concept) => {
  const response = await fetch(`${API_URL}/timeline/${concept}`);
  return response.json();
};
```

**Deploy:**
```bash
# Push para GitHub
git add .
git commit -m "Initial frontend setup"
git push origin main

# Netlify detecta automaticamente e faz deploy
# Acesse: https://<seu-site>.netlify.app
```

**Custo:** $0 (free tier: 100GB bandwidth/mês)

---

## Workflow de Desenvolvimento

### 1. Quando Ligar a Máquina

```powershell
# Terminal 1: Ativar ambiente Python
cd C:\projetos\telegram-ai-memory-system\backend
.\venv\Scripts\activate
python main.py  # Inicia FastAPI + sync Telegram

# Terminal 2: Iniciar Cloudflare Tunnel
cloudflared tunnel --url http://localhost:8000
# Copiar URL gerada: https://xyz.trycloudflare.com
```

### 2. Atualizar Frontend (se URL mudou)

```bash
# Atualizar .env.production com nova URL
# Push para GitHub → deploy automático no Netlify
```

### 3. Acessar Sistema

- Frontend: `https://<seu-site>.netlify.app`
- Backend: `https://xyz.trycloudflare.com` (acessível globalmente)

---

## Limitações Free Tier

| Serviço | Limite Free | Seu Uso Estimado | Suficiente? |
|---------|-------------|------------------|-------------|
| **Netlify** | 100GB bandwidth/mês | ~500MB/mês | ✅ Sim |
| **Netlify** | 300 build minutes/mês | ~30 min/mês | ✅ Sim |
| **Cloudflare Tunnel** | Ilimitado | N/A | ✅ Sempre grátis |
| **GitHub** | Repos privados ilimitados | 1 repo | ✅ Sim |
| **OpenAI o1-mini** | Pay-as-you-go | $20-30/mês | ⚠️ Único custo |

**Custo Total Hospedagem:** $0  
**Custo Total APIs:** ~$21/mês (somente OpenAI)

---

## Próximos Passos Imediatos

1. **Aprovar este plano atualizado**
2. **Criar todas as contas novas** (GitHub, Netlify, Cloudflare, Telegram, OpenAI)
3. **Configurar ambiente local** (Python, PostgreSQL, Qdrant, Node.js)
4. **Exportar histórico do Telegram** (2-4 meses)
5. **Iniciar Sprint 1** (setup completo + bootstrap)

---

> **Este plano está pronto para execução.** Aguardando sua aprovação para iniciar a implementação.
