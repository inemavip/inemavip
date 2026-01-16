# Sistema de Memória Semântica Evolutiva para Telegram

## ⚠️ REGRA: TUDO NOVO - Nenhuma Conta ou Repositório Existente

## Pré-Requisitos: Setup de Contas Novas

### Contas e Serviços (TUDO NOVO)
- [ ] Criar conta GitHub nova (ou usar secundária dedicada)
- [ ] Criar repositório privado: `telegram-ai-memory-system`
- [ ] Criar conta Netlify nova
- [ ] Criar conta Cloudflare (para Tunnel)
- [ ] Criar conta Telegram Developer (my.telegram.org)
- [ ] Criar/isolar API key OpenAI dedicada para este projeto

### Infraestrutura Local
- [ ] Instalar Python 3.11+
- [ ] Instalar PostgreSQL 15
- [ ] Instalar Qdrant local
- [ ] Instalar cloudflared (Cloudflare Tunnel)
- [ ] Instalar Node.js 20 (para frontend)

---

## Fase 0: Bootstrap (Importação Histórica) - Execução Única

### Configuração das Contas Novas
- [ ] Obter `api_id` e `api_hash` do Telegram Developer
- [ ] Gerar API key OpenAI dedicada
- [ ] Configurar variáveis de ambiente (.env)
- [ ] Configurar Cloudflare Tunnel (cloudflared)
- [ ] Conectar repositório GitHub com Netlify

### Exportação e Preparação do Histórico
- [ ] Exportar histórico dos grupos Telegram (2-4 meses)
- [ ] Converter exportação para formato JSON estruturado
- [ ] Validar integridade dos dados exportados
- [ ] Organizar hierarquia (comunidade → grupos → subgrupos)

### Processamento do Backlog
- [ ] Implementar script de importação em lote
- [ ] Processar mensagens HTML (parsing e limpeza)
- [ ] Processar URLs de vídeos YouTube (extração de transcrições)
- [ ] Gerar embeddings para todo conteúdo histórico
- [ ] Construir memória evolutiva retroativa (3 camadas)

---

## Fase 1: MVP - Sistema Core

### 1. Userbot Telegram
- [ ] Configurar Telethon/Pyrogram
- [ ] Implementar autenticação segura
- [ ] Detectar novos grupos/subgrupos automaticamente
- [ ] Capturar mensagens novas desde última sincronização
- [ ] Identificar tipo de conteúdo (texto, YouTube, PDF)
- [ ] Sistema de checkpoint (rastrear última msg processada)

### 2. Pipeline de Ingestão
- [ ] Parser de mensagens HTML
- [ ] Extrator de URLs YouTube
- [ ] Sanitização e limpeza de texto
- [ ] Detecção de idioma
- [ ] Geração de UUID único por mensagem
- [ ] Sistema de filas (processamento assíncrono)

### 3. Processamento de Conteúdo

#### Mensagens de Texto
- [ ] Conversão HTML → Markdown limpo
- [ ] Extração de conceitos-chave
- [ ] Classificação de categorias
- [ ] Detecção de tópicos

#### Vídeos YouTube
- [ ] Extração de video_id de URLs
- [ ] Obtenção de transcrições via youtube-transcript-api
- [ ] Fallback para legendas auto-geradas
- [ ] Extração de metadados (título, descrição, duração)
- [ ] Resumo de transcrições longas

#### PDFs (quando aparecerem)
- [ ] Download automático
- [ ] Extração de texto (PyPDF2/pdfplumber)
- [ ] OCR para PDFs escaneados (Tesseract)

### 4. Geração de Embeddings
- [ ] Integração com OpenAI Embeddings API
- [ ] Chunking inteligente de textos longos
- [ ] Cache de embeddings (evitar reprocessamento)
- [ ] Armazenamento no Qdrant

### 5. Sistema de Memória Evolutiva (3 Camadas)

#### Camada 1: Histórico Imutável
- [ ] Schema PostgreSQL para mensagens brutas
- [ ] Armazenar: timestamp, autor, grupo, subgrupo, conteúdo
- [ ] Indexação temporal
- [ ] Sistema de versionamento

#### Camada 2: Estado Atual do Conhecimento
- [ ] Schema para conceitos atuais
- [ ] Sistema de atualização dinâmica
- [ ] Tracking de "verdade vigente" por tópico
- [ ] Metadados de confiabilidade

#### Camada 3: Timeline Evolutiva
- [ ] Schema para evolução de conceitos
- [ ] Registro de mudanças (substituição, correção, complemento)
- [ ] Rastreamento de contradições resolvidas
- [ ] Visualização cronológica

### 6. Motor de Decisão Autônomo (o1-mini)
- [ ] Implementar prompt system para análise de mensagens
- [ ] Lógica de decisão: substituir/corrigir/complementar/contradizer
- [ ] Sistema de resolução de contradições
- [ ] Comparação semântica com estado atual
- [ ] Atualização automática das 3 camadas

### 7. Sistema de Sínteses
- [ ] Geração de resumos diários
- [ ] Geração de resumos semanais
- [ ] Sínteses temáticas (por grupo/subgrupo)
- [ ] Identificação de padrões e tendências
- [ ] Detecção de insights automáticos

---

## Fase 2: Interface de Consulta

### 1. Backend API
- [ ] Framework FastAPI ou Flask
- [ ] Endpoint: `/query` (perguntas do usuário)
- [ ] Endpoint: `/timeline` (evolução de conceitos)
- [ ] Endpoint: `/summary` (resumos por período)
- [ ] Endpoint: `/insights` (padrões detectados)
- [ ] Sistema de autenticação local

### 2. Frontend Web
- [ ] Interface de consulta (barra de pesquisa)
- [ ] Visualização de timeline interativa
- [ ] Gráficos de evolução de conceitos
- [ ] Mapa mental hierárquico (comunidade → grupos → subgrupos)
- [ ] Painel de insights e contradições
- [ ] Exportação de relatórios (PDF/Markdown)

### 3. Sistema de Consulta Inteligente
- [ ] RAG (Retrieval-Augmented Generation) com Qdrant
- [ ] Busca semântica por similaridade
- [ ] Contextualização temporal automática
- [ ] Citação de fontes (links para mensagens originais)
- [ ] Respostas com raciocínio lógico (o1-mini)

---

## Fase 3: Otimizações e Funcionalidades Avançadas

### Performance
- [ ] Cache de consultas frequentes
- [ ] Otimização de queries PostgreSQL
- [ ] Batch processing para sincronizações grandes
- [ ] Monitoramento de uso de API

### Funcionalidades Extras
- [ ] Sistema de alertas (opcional)
- [ ] Detecção de debates importantes
- [ ] Análise de sentimento da comunidade
- [ ] Tracking de autores influentes
- [ ] Exportação da memória completa

### Manutenção
- [ ] Sistema de backup automático
- [ ] Logs estruturados
- [ ] Monitoramento de erros
- [ ] Dashboard de status do sistema

---

## Estimativas de Custos

### Bootstrap (One-time)
- Processamento histórico: ~$62 (única vez)

### Operação Mensal
- o1-mini API: ~$21/mês
- Hosting: $0 (self-hosted)
- Storage: $0 (local)
- **Total: ~$21/mês**

### Custos Opcionais
- OpenAI Embeddings: $0.13/1M tokens (~$1-2/mês)
- Whisper API (se não usar YouTube transcripts): $0

---

## Tecnologias Confirmadas

- **Python 3.11+**
- **PostgreSQL** (banco relacional)
- **Qdrant** (banco vetorial)
- **o1-mini** (raciocínio lógico)
- **Telethon/Pyrogram** (Telegram API)
- **FastAPI** (backend)
- **React/Vue** (frontend web)
- **youtube-transcript-api** (transcrições grátis)
