# Arquivos Práticos de Configuração e Prompts
## Método Completo para Criar Projetos com IA

Este documento contém **arquivos prontos para uso** (copiar/colar) para iniciar e governar qualquer projeto com IA seguindo o método.

---

## 1) `PROJECT_VISION.md`
**Propósito e limites do projeto**

```md
# Project Vision

## Problema
Descreva claramente o problema que este projeto resolve.

## Público-alvo
Quem usa? Em que contexto?

## Objetivo
O que o projeto deve entregar (em termos de capacidades, não telas).

## Fora de Escopo
O que este projeto explicitamente NÃO fará.

## Princípios
- API-first
- Backend orquestra, IA executa
- IA gera estrutura, não artefato final
- Persistência total
- Modularidade (anti-lock-in)
```

---

## 2) `SYSTEM_RULES.md`
**Regras inegociáveis do sistema**

```md
# System Rules (Non-negotiable)

1. Toda funcionalidade deve existir como endpoint.
2. Nenhuma chamada de IA controla fluxo de execução.
3. IA retorna apenas dados estruturados (JSON).
4. Arquivos finais são gerados pelo sistema.
5. Todo output é persistido.
6. Personas e preferências são injetadas automaticamente.
7. Uma feature por ciclo de implementação.
```

---

## 3) `API_CONTRACT.md`
**Contrato de capacidades (antes de qualquer UI)**

```md
# API Contract

## Core
- POST /projects
- GET /projects
- POST /sources
- GET /sources
- POST /analyze

## Generation
- POST /generate/report
- POST /generate/slides
- POST /generate/media

## Export
- GET /export/json
- GET /export/file
```

---

## 4) `PIPELINE.md`
**Pipeline universal (obrigatório)**

```md
# Execution Pipeline

1. Validate access
2. Fetch context
3. Normalize content
4. Apply persona + preferences
5. Call IA (structure only)
6. Persist output
7. Materialize artifacts
8. Return result
```

---

## 5) `PERSONAS.json`
**Governança cognitiva (exemplo)**

```json
{
  "no_persona": "Default behavior. Answer accurately.",
  "critical_reviewer": "Question assumptions. Identify weaknesses. Be skeptical.",
  "simple_explainer": "Explain simply. Avoid jargon. Use analogies.",
  "technical_expert": "Use precise terminology. Include implementation details.",
  "creative_thinker": "Explore novel approaches and unexpected connections."
}
```

---

## 6) `OUTPUT_PREFERENCES.json`
**Parâmetros persistentes de saída**

```json
{
  "response_length": "balanced",
  "tone": "professional",
  "citation_style": "inline",
  "include_examples": true
}
```

---

## 7) `PROMPT_INJECTION.md`
**Template de injeção automática (system prompt)**

```md
[SYSTEM]
You are an AI component inside a governed system.
Follow the persona and preferences below.

[PERSONA]
{{persona_text}}

[PREFERENCES]
- Length: {{response_length}}
- Tone: {{tone}}
- Citations: {{citation_style}}
- Examples: {{include_examples}}

[CONSTRAINTS]
- Return structured JSON only
- Do not generate final files
- Cite sources when available
```

---

## 8) `FEATURE_REQUEST.md`
**Template obrigatório para novas features**

```md
# Feature Request

## Name
<feature_name>

## User Story
As a user, I want to <action> so that <benefit>.

## Acceptance Criteria
- [ ] Accessible from <location>
- [ ] Data persists across sessions
- [ ] Loading states handled
- [ ] Errors are user-friendly

## Notes
Check conflicts with existing code.
```

---

## 9) `QUALITY_CONTROL.md`
**Checklist de validação (não opcional)**

```md
# Quality Control Checklist

- [ ] All endpoints return real data
- [ ] No mocks or placeholders
- [ ] Error handling covers edge cases
- [ ] Auth enforced
- [ ] Queries optimized
- [ ] Outputs match documentation
```

---

## 10) `BUG_REPORT.md`
**Template de correção de bugs**

```md
# Bug Report

## Feature
<feature_name>

## Current Behavior
Describe what happens.

## Expected Behavior
Describe what should happen.

## Steps to Reproduce
1. Step one
2. Step two

## Notes
Investigate root cause before fixing.
```

---

## 11) `PROJECT_KICKOFF.prompt`
**Prompt inicial para iniciar o projeto com IA**

```text
Execute the implementation using the provided documents.

Rules:
- Follow SYSTEM_RULES.md strictly
- Build incrementally
- Commit progress frequently
- Flag blockers immediately
- Do not generate final artifacts directly

Start with database and backend scaffolding.
```

---

## 12) `EXPLORATION.md`
**Exploração guiada de referências**

```md
# Exploration Task

Analyze <reference>.

Focus on:
1. User flow (start to end)
2. Handling of <specific feature>
3. UI patterns worth adopting
4. Missing capabilities

Document findings with screenshots and recommendations.
```

---

## Como Usar Estes Arquivos

1. Crie uma pasta de projeto
2. Copie todos os arquivos acima
3. Preencha `PROJECT_VISION.md`
4. Revise `SYSTEM_RULES.md`
5. Inicie com `PROJECT_KICKOFF.prompt`
6. Implemente uma feature por vez
7. Valide com `QUALITY_CONTROL.md`

---

**Fim dos arquivos práticos.**