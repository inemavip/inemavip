# Guia de Configuração Inicial
## Sprint 1 - Passo a Passo

Este guia detalha EXATAMENTE o que você precisa fazer para configurar o ambiente de desenvolvimento.

---

## ✅ Etapa 1: Instalação de Software

### 1.1 Python 3.11+
```powershell
# Verificar instalação
python --version

# Se não tiver, baixar de: https://www.python.org/downloads/
# IMPORTANTE: Marcar "Add Python to PATH" na instalação
```

### 1.2 PostgreSQL 15
```powershell
# Baixar: https://www.postgresql.org/download/windows/
# Instalador EDB recomendado
# Durante instalação:
# - Anotar senha do usuário postgres
# - Porta padrão: 5432
# - Locale: Portuguese, Brazil

# Testar instalação
psql --version
```

### 1.3 Node.js 20
```powershell
# Baixar: https://nodejs.org/
# Versão LTS recomendada

# Testar
node --version
npm --version
```

### 1.4 Cloudflare Tunnel
```powershell
# Instalar via winget
winget install cloudflare.cloudflared

# Testar
cloudflared --version
```

### 1.5 Qdrant (Vector Database)
```powershell
# Opção 1: Docker (recomendado)
docker run -p 6333:6333 qdrant/qdrant

# Opção 2: Standalone
# Baixar: https://github.com/qdrant/qdrant/releases
# Executar: qdrant.exe
```

---

## ✅ Etapa 2: Configurar Contas (Novas!)

### 2.1 OpenAI API
1. Acessar: https://platform.openai.com
2. Criar projeto: "Telegram AI Memory System"
3. Gerar API key: Settings → API keys → Create new secret key
4. Anotar: `sk-proj-...`
5. Configurar billing: Settings → Billing → Add payment method
6. Criar alert: $30/mês

### 2.2 Telegram Developer
1. Acessar: https://my.telegram.org
2. Login com **conta secundária** (não use sua conta principal!)
3. API Development Tools
4. Criar app:
   - App title: "Telegram AI Memory Bot"
   - Short name: "ai-memory"
   - Platform: Desktop
5. Anotar: `api_id` e `api_hash`

### 2.3 GitHub (Novo Repositório)
1. Criar conta nova ou usar secundária
2. Novo repositório privado: `telegram-ai-memory-system`
3. NÃO inicializar com README (já temos o projeto)
4. Anotar URL: `https://github.com/seu-usuario/telegram-ai-memory-system.git`

### 2.4 Netlify
1. Criar conta: https://app.netlify.com/signup
2. Não conectar repositório ainda (faremos depois)

### 2.5 Cloudflare
1. Criar conta: https://dash.cloudflare.com/sign-up
2. Só criar conta, configuração vem depois

---

## ✅ Etapa 3: Configurar Projeto Local

### 3.1 Navegar para o Projeto
```powershell
cd "C:\INEMA VIP\telegram-ai-memory-system"
```

### 3.2 Criar Ambiente Virtual Python
```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
```

Você verá `(venv)` no prompt. Isso significa que está ativado.

### 3.3 Instalar Dependências
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

### 3.4 Configurar Variáveis de Ambiente
```powershell
# Voltar para raiz do projeto
cd ..

# Copiar template
copy .env.example .env

# Editar .env (abrir com Notepad ou VSCode)
notepad .env
```

**Preencher no `.env`:**
```bash
# OpenAI
OPENAI_API_KEY=sk-proj-sua-chave-aqui

# Telegram
TELEGRAM_API_ID=12345678
TELEGRAM_API_HASH=abcdef123456789
TELEGRAM_PHONE=+5511999999999

# PostgreSQL
DATABASE_URL=postgresql://postgres:SUA_SENHA_AQUI@localhost:5432/telegram_ai

# Qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333
```

---

## ✅ Etapa 4: Inicializar Banco de Dados

### 4.1 Criar Database
```powershell
# Conectar ao PostgreSQL
psql -U postgres

# Dentro do psql:
CREATE DATABASE telegram_ai;
\q
```

### 4.2 Executar Schema
```powershell
# Ativar venv se não estiver ativado
cd backend
.\venv\Scripts\activate

# Executar script de inicialização
cd ..\scripts
python init_db.py
```

**Saída esperada:**
```
INFO - Initializing database schema...
INFO - Schema executed successfully
INFO - Created tables: debates, knowledge_current, knowledge_evolution, messages, ...
INFO - ✅ Database initialized successfully!
```

---

## ✅ Etapa 5: Verificar Instalação

### 5.1 Testar Conexão PostgreSQL
```powershell
psql -U postgres -d telegram_ai -c "\dt"
```

Deve listar todas as tabelas criadas.

### 5.2 Testar Conexão Qdrant
```powershell
# Em outro terminal, iniciar God (se não estiver rodando)
# Depois testar:
curl http://localhost:6333/collections
```

---

## ✅ Próximos Passos

Após concluir a configuração acima:

1. **Exportar histórico do Telegram** (2-4 meses)
2. **Processar com Claude** (bootstrap manual)
3. **Implementar Userbot** (Sprint 3)
4. **Criar Frontend** (Sprint 4)

---

## 🆘 Problemas Comuns

### Python não encontrado
- Reinstalar marcando "Add to PATH"
- Ou adicionar manualmente: `C:\Python311\` e `C:\Python311\Scripts\`

### PostgreSQL erro de conexão
- Verificar se serviço está rodando: `services.msc` → procurar "postgresql"
- Verificar senha no `.env`

### Qdrant não conecta
- Verificar se porta 6333 está ocupada: `netstat -ano | findstr 6333`
- Reiniciar Docker/Qdrant

### pip install falha
- Atualizar pip: `python -m pip install --upgrade pip`
- Usar `--no-cache-dir`: `pip install --no-cache-dir -r requirements.txt`

---

**Quando terminar essa configuração, você estará pronto para o Sprint 2 (Bootstrap Manual)!**
