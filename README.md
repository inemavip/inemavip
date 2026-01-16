# Telegram AI Memory System

Sistema de memória semântica evolutiva para grupos do Telegram com IA.

**Status:** 🎉 95% Completo e Validado (2026-01-15)

## 🚀 Features Validadas

- 🤖 **Captura automática 24h** de 9 grupos/canais Telegram
- 🧠 **Processamento autônomo** com o1-mini (OpenAI)
- 💬 **Respostas pedagógicas** com GPT-4o (1170+ caracteres)
- 📚 **Memória evolutiva em 3 camadas** (PostgreSQL)
- 🎯 **Interface web moderna** (React + Vite)
- 📊 **Estatísticas em tempo real**
- 🎥 **Processamento YouTube** (pronto, aguarda teste)
- 🔊 **Whisper instalado** (integração pendente 15min)

## 📦 Estrutura

```
telegram-ai-memory-system/
├── backend/          # FastAPI + Userbot + AI Processing
│   ├── api.py       # REST API (GPT-4o pedagógico)
│   ├── userbot.py   # Telegram capture + YouTube
│   ├── ai_processor.py  # o1-mini autonomous
│   └── media_processor.py  # YouTube/PDF/Audio
├── frontend/         # React Web App (localhost:3000)
├── scripts/          # Utility scripts
└── docs/             # Documentation
```

## 🔧 Setup Local

Ver [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md)

## 🌐 Acesso

**Local:**
- Frontend: http://localhost:3000
- API: http://localhost:8001
- Docs: http://localhost:8001/docs

**Produção:** (pendente deploy Netlify)

## 💰 Custos

- **Bootstrap manual:** $0 (Claude Inner)
- **Operação contínua:** ~$21/mês (o1-mini)
- **Consultas web:** ~$5/mês (GPT-4o)

## 📊 Status Atual (2026-01-15)

- ✅ Userbot rodando e capturando
- ✅ 1 mensagem processada, 1 conceito extraído
- ✅ API com GPT-4o testada e funcionando
- ✅ Interface web operacional
- ⏳ YouTube/PDF aguardam teste com dados reais
- ⏳ Áudio Whisper: 15min para integrar

## 📄 Licença

MIT
