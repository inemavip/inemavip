# Guia Completo – Como Criar um Projeto com Claude Code (Método do Vídeo)

Este documento consolida **todas as instruções, práticas, prompts e etapas** que o autor descreve no vídeo para **criar QUALQUER projeto independente** usando Claude Code, MCPs e APIs modernas. Não é específico do NotebookLM — é o **método geral**.

---

## 1. Mentalidade Correta (Antes de Começar)

### 1.1 Nada de One‑Shot
- Projetos reais **não são criados com um prompt gigante**.
- Construção é **incremental**, feature por feature.
- Cada funcionalidade deve ser tratada como um mini‑projeto.

### 1.2 IA como Engenheiro Júnior Incansável
- Você define direção, contexto e critérios.
- A IA executa, itera e implementa.
- Qualidade vem da **clareza das instruções**.

---

## 2. Definição da Ideia do Projeto

Antes de código, responda (em texto):
- Qual problema estou resolvendo?
- Quem é o usuário?
- Por que isso precisa existir?
- Isso precisa ser usado **fora da UI** (API)?

👉 Explique o *porquê* para a IA, não apenas o *o quê*.

---

## 3. Criação dos Documentos Fundamentais (Obrigatório)

O autor sempre cria **3 documentos-base**:

### 3.1 Vision Document
Define:
- Objetivo do produto
- Princípios de design
- O que o projeto **é** e **não é**
- Filosofia (API-first, modular, custo, etc.)

### 3.2 Project Specification
Define:
- Funcionalidades principais
- Sub‑features
- Serviços externos usados
- Modelos de IA por feature

### 3.3 Implementation Guide
Define:
- Pré‑requisitos
- Ordem de implementação
- Checklists
- Critérios de conclusão

👉 Esses arquivos são escritos em **Markdown**, legíveis pela IA.

---

## 4. Uso de Ferramentas de Pesquisa (Opcional, mas Recomendado)

O autor usa:
- **Perplexity Labs** para:
  - Buscar documentação atualizada
  - Custos de APIs
  - Limites técnicos

Depois:
- Otimiza tudo para o **contexto do Claude Code**.

---

## 5. Inicialização do Projeto no Claude Code

### 5.1 Estrutura Inicial
1. Crie uma pasta vazia do projeto
2. Cole os 3 documentos dentro
3. Rode:
```
/initialize
```

Isso faz Claude:
- Ler tudo
- Criar um resumo interno (`CLAUDE.md`)

---

## 6. Prompt de Início do Projeto (PROJECT KICKOFF)

Prompt padrão usado:

> Execute o plano de implementação em CLAUDE.md do início ao fim.
>
> Você tem autonomia total para:
> - Configurar banco de dados
> - Criar scaffolding do frontend
> - Implementar funcionalidades principais
> - Testar em localhost
>
> Faça commits incrementalmente.
> Sinalize bloqueios imediatamente.

---

## 7. Infraestrutura (Padrão Recomendado)

### 7.1 Backend
- FastAPI
- Arquitetura baseada em **routers**

### 7.2 Frontend
- Next.js

### 7.3 Infra
- Supabase (DB, Auth, Storage)
- Vercel (Hosting + APIs)

### 7.4 MCPs
- Supabase MCP
- Vercel MCP
- Chrome MCP (exploração)

👉 Sempre pedir **comando one‑liner** de instalação do MCP + links de tokens.

---

## 8. Construção Incremental (Regra de Ouro)

### 8.1 Uma Feature por Sessão
Nunca:
- auth + UI + feature + bug fix no mesmo chat

Sempre:
- Uma sessão = uma feature

---

## 9. Prompt para Banco de Dados & Backend

Template:

> Design and implement the database schema for [feature].
>
> Requirements:
> - Foreign keys + indexes
> - Row Level Security
> - created_at / updated_at
> - API endpoints
> - Test via Supabase MCP
>
> Reference existing patterns.

---

## 10. Prompt para Nova Funcionalidade (FEATURE REQUEST)

Template:

> Implement [feature name]
>
> User Story:
> As a user, I want [action] so that [benefit].
>
> Acceptance Criteria:
> - Accessible from [location]
> - Data persists
> - Loading states handled
> - Friendly errors

---

## 11. UI / UX Feedback

Template:

> The current UI needs improvement.
>
> Issues:
> - [Component] cluttered
> - Loading jarring
> - Icons generic
> - Spacing inconsistent
>
> Create before/after spec.
> Reference [competitor].

---

## 12. Quality Control (Muito Importante)

Template:

> Audit [feature/system] for production readiness.
>
> Check:
> - No mocks
> - Errors covered
> - API matches docs
> - DB optimized
> - Auth enforced
>
> Test programmatically.

👉 A IA **costuma mentir com dados fake**. Sempre auditar.

---

## 13. Bug Fix (Forma Correta de Pedir)

Template:

> [Feature] is not working as expected.
>
> Current behavior:
> Expected behavior:
> Steps to reproduce:
>
> Investigate root cause before fixing.
> Add logging.

---

## 14. Exploração de Concorrentes (Exploration)

Template:

> Analyze [competitor]
>
> Focus:
> - User flow start → end
> - Feature handling
> - UI patterns
> - Missing features
>
> Use Chrome MCP.

---

## 15. Commits e Controle de Risco

Boas práticas:
- Commit frequente
- Pequenos checkpoints
- Reverter cedo > corrigir tarde

---

## 16. Prompting Avançado (Dicas Críticas)

- Fale como humano
- Explique contexto
- Diga o que NÃO quer
- Separe sessões
- Peça plano antes de código

---

## 17. Regra 80/20

- Primeiro: funcional
- Depois: performance
- Depois: polish

Perguntas finais:
- Por que isso demora 10s?
- O que quebra sob carga?

---

## 18. Encerramento

Esse método permite construir:
- SaaS
- Ferramentas internas
- APIs
- Produtos comerciais

Com IA como força de execução.

> O limite não é a IA.
> É a clareza das instruções.

