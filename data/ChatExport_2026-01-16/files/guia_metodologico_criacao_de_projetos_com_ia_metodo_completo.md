# Guia de Instrução
## Método Completo para Criar Qualquer Projeto com IA

---

## 1. Objetivo do Método

Este documento descreve um **método completo, reproduzível e controlável** para criar **qualquer tipo de projeto com IA**, desde protótipos simples até sistemas complexos de pesquisa, educação ou produtos digitais.

O método foi desenhado para:
- evitar caos e retrabalho
- manter controle humano
- escalar projetos sem perder consistência
- permitir substituição de tecnologias

> **Princípio central:** você não constrói “com IA”; você constrói um **sistema que governa a IA**.

---

## 2. Princípios Inegociáveis

Antes de iniciar qualquer projeto, aceite estas regras:

1. **API-first sempre** – tudo deve existir como função chamável
2. **Backend orquestra, IA executa** – IA nunca controla o fluxo
3. **IA gera estrutura, não artefato final**
4. **Tudo deve ser persistido**
5. **Tudo deve ser substituível**

Se um projeto viola qualquer uma dessas regras, ele não está pronto para escalar.

---

## 3. Etapa 0 – Preparação Mental (antes do código)

### 3.1 Defina o propósito do projeto
Responda por escrito:
- Que problema real este projeto resolve?
- Quem é o usuário?
- O que *não* será feito?

### 3.2 Defina o tipo de sistema
Classifique o projeto:
- Educacional
- Pesquisa
- Produto digital
- Automação interna
- Infraestrutura de conhecimento

Isso orientará decisões futuras.

---

## 4. Etapa 1 – Definir o Contrato do Sistema (API-first)

### 4.1 Liste capacidades, não telas
Exemplo:
- criar projeto
- adicionar fonte
- gerar análise
- exportar resultado

Cada capacidade deve virar um **endpoint**.

### 4.2 Crie o mapa de APIs
Para cada endpoint, defina:
- entrada
- saída
- estado persistido

Não avance sem isso.

---

## 5. Etapa 2 – Arquitetura Base

### 5.1 Separe claramente os papéis

- **Frontend**: interação
- **Backend**: lógica e controle
- **IA**: cognição
- **Banco**: memória
- **Storage**: arquivos

Nada deve misturar responsabilidades.

### 5.2 Escolha tecnologias substituíveis
Prefira serviços com:
- APIs claras
- custo baixo inicial
- possibilidade de troca futura

---

## 6. Etapa 3 – Pipeline Universal de Execução

Todo recurso do sistema deve seguir este pipeline:

1. Usuário solicita ação
2. Backend valida acesso
3. Backend coleta contexto
4. Backend normaliza dados
5. Backend chama IA
6. IA retorna **estrutura (JSON)**
7. Backend persiste resultado
8. Sistema materializa saída
9. Frontend apresenta resultado

Nunca pule etapas.

---

## 7. Etapa 4 – Regra das Duas Fases (obrigatória)

### Fase 1 – IA (cognição)
- gerar estrutura
- gerar raciocínio
- gerar organização

### Fase 2 – Sistema (execução)
- criar arquivos
- gerar mídia
- formatar documentos

> **Regra:** se a IA gera o arquivo final, o método foi quebrado.

---

## 8. Etapa 5 – Persistência Total

Tudo deve ser salvo:
- entradas
- saídas
- estados
- custos

Resultados devem poder:
- ser reutilizados
- virar novas fontes
- ser auditados

Nada é descartável.

---

## 9. Etapa 6 – Governança Cognitiva (Personas)

### 9.1 Defina personas como regras de pensamento
Exemplos:
- crítico
- explicador
- técnico
- criativo

### 9.2 Centralize as personas
- salvas no backend
- injetadas automaticamente em toda chamada

O usuário **não escreve prompts repetidos**.

---

## 10. Etapa 7 – Preferências de Saída

Transforme em parâmetros:
- tamanho da resposta
- tom
- estilo de citação
- uso de exemplos

Essas preferências devem:
- persistir
- ser reaplicadas sempre

---

## 11. Etapa 8 – Construção Incremental

### Regra de ouro
> **1 conversa = 1 feature**

Nunca:
- misture autenticação com UI
- misture banco com mídia
- misture múltiplos recursos no mesmo contexto

---

## 12. Etapa 9 – Feature Request Padronizado

Toda feature deve conter:

- User story
- Critérios de aceitação
- Persistência garantida
- Tratamento de erro
- Loading states

Sem isso, não implemente.

---

## 13. Etapa 10 – Separar Construção de Validação

Crie uma fase exclusiva de **Quality Control**:

Checklist mínimo:
- dados reais
- endpoints funcionais
- erros tratados
- autenticação aplicada
- performance aceitável

Simulação = falha.

---

## 14. Etapa 11 – UI/UX como Refinamento

A interface só é refinada após o sistema funcionar.

Feedback deve ser:
- específico
- acionável
- comparativo

Nunca “deixe bonito” antes de estar correto.

---

## 15. Etapa 12 – Exploração Guiada

Use a IA para:
- analisar produtos similares
- mapear fluxos
- identificar lacunas

Sempre com foco definido e documentação.

---

## 16. Checklist Final do Método

- [ ] APIs definidas
- [ ] Pipeline único aplicado
- [ ] IA gera estrutura
- [ ] Persistência total
- [ ] Personas ativas
- [ ] Preferências centralizadas
- [ ] Features incrementais
- [ ] Validação independente

---

## 17. Conclusão

Este método transforma IA de ferramenta imprevisível em **componente governado de um sistema maior**.

> **Projetos bem-sucedidos com IA não dependem de prompts melhores.
Dependem de sistemas melhores.**

---

**Fim do guia metodológico.**

