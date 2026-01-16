# GUIA DE BOOTSTRAP MANUAL
## Passo a Passo Completo

---

## 📋 VISÃO GERAL

Você vai exportar histórico do Telegram, processar com Claude (Antigravity Inner) e importar para o banco.

**Tempo total:** 2-4 horas  
**Custo:** $0

---

## PASSO 1: EXPORTAR HISTÓRICO DO TELEGRAM

### 1.1 Abrir Telegram Desktop
- Certifique-se de estar logado na **conta secundária** (+5511912576325)

### 1.2 Selecionar Grupo
- Escolha o grupo principal que quer começar
- Grupos sobre **Inteligência Artificial**

### 1.3 Exportar
1. Clique no **Menu (⋮)** ou nome do grupo
2. Escolha **"Export chat history"**
3. Configure:
   - **Format:** `Machine-readable JSON`
   - **Period:** `Last 3 months` (ou 2-4 meses)
   - **Media:** ✅ `Include links` (URLs de YouTube)
   - **Media:** ❌ Desmarcado (não baixar vídeos/fotos)
   - **Path:** `C:\INEMA VIP\telegram-ai-memory-system\data\`
   - **File name:** `telegram_history_[nome_do_grupo].json`

4. Clique em **"Export"**
5. Aguarde finalizar (alguns minutos)

**Arquivo gerado:** `data/telegram_history_[nome].json`

---

## PASSO 2: PROCESSAR COM CLAUDE (ANTIGRAVITY INNER)

### 2.1 Abrir o Arquivo Exportado
```powershell
notepad "C:\INEMA VIP\telegram-ai-memory-system\data\telegram_history_[nome].json"
```

### 2.2 Copiar Conteúdo
- Ctrl+A → Ctrl+C (copiar tudo)

### 2.3 Abrir Claude no Antigravity
- Alternar para Claude se não estiver usando

### 2.4 Colar o Prompt Robusto

```markdown
Você é um analista de conhecimento evolutivo especializado em IA.

TAREFA: Processar histórico de mensagens e extrair conhecimento estruturado.

HISTÓRICO (colar aqui o JSON exportado):
[COLAR O JSON COPIADO AQUI]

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
      "id": "uuid-gerado",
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

### 2.5 Aguardar Resposta do Claude
- Claude processará e retornará JSON estruturado
- Pode demorar alguns minutos dependendo do tamanho

### 2.6 Salvar Resposta
- Copiar JSON retornado por Claude
- Salvar em: `data/claude_output_[nome_grupo].json`

---

## PASSO 3: IMPORTAR PARA POSTGRESQL

### 3.1 Executar Script de Importação
```powershell
cd "C:\INEMA VIP\telegram-ai-memory-system"
.\backend\venv\Scripts\activate
python scripts\import_bootstrap.py data/claude_output_[nome_grupo].json
```

### 3.2 Verificar Importação
O script mostrará:
```
✅ Iniciando importação...
✅ Importados 45 conceitos
✅ Criados 120 eventos de evolução
✅ Registrados 12 debates
✅ Bootstrap concluído com sucesso!
```

---

## PASSO 4: VALIDAR DADOS

### 4.1 Verificar PostgreSQL
```powershell
psql -U postgres -d telegram_ai
```

```sql
-- Contar conceitos
SELECT COUNT(*) FROM knowledge_current;

-- Ver conceitos por categoria
SELECT category, COUNT(*) 
FROM knowledge_current 
GROUP BY category;

-- Ver timeline de evolução
SELECT concept_name, COUNT(*) as eventos
FROM knowledge_evolution ke
JOIN knowledge_current kc ON ke.concept_id = kc.concept_id
GROUP BY concept_name
ORDER BY eventos DESC
LIMIT 10;
```

---

## 📝 REPETIR PARA OUTROS GRUPOS

Se você tem múltiplos grupos para processar:

1. Exportar grupo 2
2. Processar com Claude
3. Importar com script
4. Repetir...

**Dica:** Processar um grupo por vez para manter organização.

---

## ⚠️ TROUBLESHOOTING

### Erro: "JSON inválido"
- Verifique se copiou JSON completo do Claude
- Certifique-se que começa com `{` e termina com `}`

### Erro: "Concept ID duplicado"
- Claude pode gerar IDs repetidos
- Edite manualmente ou reprocesse

### Claude não gera UUID
- Adicione no prompt: "Gere UUIDs únicos para cada conceito usando uuid4"

---

## ✅ PRÓXIMO PASSO

Quando terminar o bootstrap de pelo menos 1 grupo:
- Testar queries no sistema
- Desenvolver userbot para mensagens novas
- Criar frontend web para consultas

**AGUARDANDO:** Você exportar histórico, processar com Claude, e me avisar para executarmos a importação!
