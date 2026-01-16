# Instruções para Adicionar Pesquisa Web ao Agente V3

## Visão Geral
Este documento fornece instruções detalhadas para atualizar o **Agente LiveKit V3** para incluir capacidade de pesquisa na web, baseado na implementação da **V4**.

---

## 📋 Pré-requisitos

### 1. Dependências Python
Adicione ao seu `requirements.txt`:
```txt
aiohttp>=3.8.0
```

Para usar DuckDuckGo (opcional, gratuito):
```txt
duckduckgo-search>=3.9.0
```

### 2. API Keys (Providers Pagos)
Escolha um provedor e configure a API key no arquivo `.env`:

**Opção 1 - Serper API (Recomendado):**
```env
SERPER_API_KEY=sua_chave_aqui
```
- Site: https://serper.dev
- Custo: $5 para 5.000 pesquisas
- Resultados rápidos e precisos

**Opção 2 - Google Custom Search:**
```env
GOOGLE_SEARCH_API_KEY=sua_chave_aqui
GOOGLE_SEARCH_ENGINE_ID=seu_engine_id_aqui
```
- Site: https://developers.google.com/custom-search
- Custo: Grátis até 100 pesquisas/dia, depois $5 por 1.000 pesquisas

**Opção 3 - DuckDuckGo (Gratuito):**
Não requer API key, mas é menos estável e pode ter limitações.

---

## 🛠️ Passo 1: Criar o Módulo de Integração Web

Crie o arquivo `web_search.py` na mesma pasta do seu `agent.py`:

```python
# web_search.py
"""
Integração com APIs de busca web.
Suporta: Serper, Google Custom Search, DuckDuckGo
"""

import os
import aiohttp
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class WebSearchIntegration:
    """
    Integração com APIs de busca web.

    Providers suportados:
    - serper: Serper API (recomendado)
    - google: Google Custom Search API
    - duckduckgo: DuckDuckGo (grátis, sem API key)
    """

    def __init__(self, provider: str = "serper"):
        """
        Inicializa integração de busca web.

        Args:
            provider: 'serper', 'google', ou 'duckduckgo'
        """
        self.provider = provider.lower()

        if self.provider == "serper":
            self.api_key = os.getenv("SERPER_API_KEY")
            if not self.api_key:
                raise ValueError("SERPER_API_KEY não encontrada no .env")
            self.base_url = "https://google.serper.dev/search"
            logger.info("✅ WebSearch inicializado com Serper API")

        elif self.provider == "google":
            self.api_key = os.getenv("GOOGLE_SEARCH_API_KEY")
            self.search_engine_id = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
            if not self.api_key or not self.search_engine_id:
                raise ValueError("GOOGLE_SEARCH_API_KEY ou GOOGLE_SEARCH_ENGINE_ID não encontrado")
            self.base_url = "https://www.googleapis.com/customsearch/v1"
            logger.info("✅ WebSearch inicializado com Google Custom Search")

        elif self.provider == "duckduckgo":
            self.api_key = None
            logger.info("✅ WebSearch inicializado com DuckDuckGo")

        else:
            raise ValueError(f"Provider inválido: {provider}. Use: serper, google, ou duckduckgo")

    async def search(
        self,
        query: str,
        num_results: int = 5,
        country: str = "br"
    ) -> List[Dict[str, str]]:
        """
        Faz busca na web.

        Args:
            query: Termo de busca
            num_results: Número de resultados (padrão: 5)
            country: Código do país (padrão: 'br' para Brasil)

        Returns:
            Lista de dicionários com 'title', 'snippet', 'link'
        """
        if not query or len(query.strip()) < 2:
            logger.warning("Query muito curta ou vazia")
            return []

        logger.info(f"🔍 Buscando na web ({self.provider}): {query}")

        try:
            if self.provider == "serper":
                return await self._search_serper(query, num_results, country)
            elif self.provider == "google":
                return await self._search_google(query, num_results)
            elif self.provider == "duckduckgo":
                return await self._search_duckduckgo(query, num_results)
        except Exception as e:
            logger.error(f"❌ Erro na busca web: {e}", exc_info=True)
            return []

    async def _search_serper(
        self,
        query: str,
        num_results: int,
        country: str
    ) -> List[Dict[str, str]]:
        """Busca via Serper API."""

        headers = {
            'X-API-KEY': self.api_key,
            'Content-Type': 'application/json'
        }

        payload = {
            'q': query,
            'num': num_results,
            'gl': country,  # geo location
            'hl': 'pt-br'   # language
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.base_url,
                    json=payload,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status == 200:
                        data = await response.json()

                        # Formata resultados
                        results = []
                        for item in data.get('organic', [])[:num_results]:
                            results.append({
                                'title': item.get('title', 'Sem título'),
                                'snippet': item.get('snippet', 'Sem descrição'),
                                'link': item.get('link', '')
                            })

                        logger.info(f"✅ Serper: {len(results)} resultados encontrados")
                        return results

                    elif response.status == 429:
                        logger.error("⚠️ Rate limit atingido na Serper API")
                        return []

                    else:
                        error_text = await response.text()
                        logger.error(f"❌ Serper API erro {response.status}: {error_text}")
                        return []

        except Exception as e:
            logger.error(f"❌ Erro Serper: {e}", exc_info=True)
            return []

    async def _search_google(
        self,
        query: str,
        num_results: int
    ) -> List[Dict[str, str]]:
        """Busca via Google Custom Search API."""

        params = {
            'key': self.api_key,
            'cx': self.search_engine_id,
            'q': query,
            'num': min(num_results, 10),  # Google limita a 10
            'lr': 'lang_pt',  # Preferência por português
            'gl': 'br'        # Brasil
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    self.base_url,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status == 200:
                        data = await response.json()

                        results = []
                        for item in data.get('items', [])[:num_results]:
                            results.append({
                                'title': item.get('title', 'Sem título'),
                                'snippet': item.get('snippet', 'Sem descrição'),
                                'link': item.get('link', '')
                            })

                        logger.info(f"✅ Google: {len(results)} resultados encontrados")
                        return results
                    else:
                        logger.error(f"❌ Google API erro: {response.status}")
                        return []

        except Exception as e:
            logger.error(f"❌ Erro Google: {e}", exc_info=True)
            return []

    async def _search_duckduckgo(
        self,
        query: str,
        num_results: int
    ) -> List[Dict[str, str]]:
        """Busca via DuckDuckGo (requer: pip install duckduckgo-search)."""

        try:
            from duckduckgo_search import AsyncDDGS
        except ImportError:
            logger.error("❌ duckduckgo-search não instalado. Execute: pip install duckduckgo-search")
            return []

        try:
            results = []
            async with AsyncDDGS() as ddgs:
                search_results = ddgs.text(
                    query,
                    region='br-pt',
                    safesearch='moderate',
                    max_results=num_results
                )

                async for result in search_results:
                    results.append({
                        'title': result.get('title', 'Sem título'),
                        'snippet': result.get('body', 'Sem descrição'),
                        'link': result.get('href', '')
                    })

                    if len(results) >= num_results:
                        break

            logger.info(f"✅ DuckDuckGo: {len(results)} resultados encontrados")
            return results

        except Exception as e:
            logger.error(f"❌ Erro DuckDuckGo: {e}", exc_info=True)
            return []
```

---

## 🔧 Passo 2: Atualizar o Agent.py (Versão V3)

Adicione a função de busca web ao seu arquivo `agent.py`:

### 2.1 Adicionar Imports
No topo do arquivo, adicione:
```python
from web_search import WebSearchIntegration
```

### 2.2 Modificar a Classe Assistant

Atualize a classe `Assistant` para incluir a integração web e a nova ferramenta:

```python
class Assistant(Agent):
    """Assistente de voz em português com ferramentas aprimoradas."""

    def __init__(self):
        # Inicializa integração de busca web
        try:
            self.web_search = WebSearchIntegration(provider="serper")
            self.web_search_enabled = True
            logger.info("🌐 Busca Web habilitada")
        except Exception as e:
            self.web_search_enabled = False
            logger.warning(f"⚠️ Busca Web desabilitada: {e}")

        super().__init__(
            instructions="""Você é um assistente de voz brasileiro chamado LiveKit Assistant.

Características:
- Fale SEMPRE em português brasileiro natural
- Seja simpático, educado e prestativo
- Use linguagem coloquial mas profissional
- Respostas curtas e diretas (máximo 2-3 frases)
- Quando usar ferramentas, explique o que está fazendo

Suas capacidades:
- Informar hora e data atual (qualquer localização)
- Consultar previsão do tempo (simulado)
- **BUSCAR INFORMAÇÕES NA INTERNET** (use search_web para informações atuais)
- Conversar naturalmente sobre diversos assuntos

**IMPORTANTE sobre busca web:**
- Use search_web() quando precisar de informações atuais ou que você não conhece
- Use para notícias, eventos atuais, dados específicos
- Se o usuário pedir "pesquise", "busque na internet" → use search_web()
- Após buscar, SEMPRE resuma os resultados e cite as fontes"""
        )

    @function_tool
    async def get_current_time(self, context: RunContext, location: str = None) -> str:
        """Obtém a hora e data atual."""
        # ... código existente ...

    @function_tool
    async def get_weather(self, context: RunContext, city: str) -> str:
        """Consulta a previsão do tempo para uma cidade."""
        # ... código existente ...

    @function_tool
    async def search_web(self, context: RunContext, query: str, num_results: int = 5) -> str:
        """
        Busca informações na internet.

        Use esta ferramenta quando:
        - O usuário pedir informações atuais ou recentes
        - Perguntar sobre notícias, eventos, dados específicos
        - Solicitar explicitamente "pesquise", "busque na internet"
        - Precisar de informações que você não conhece

        Args:
            query: O que buscar (ex: "notícias sobre IA 2025")
            num_results: Quantos resultados retornar (padrão: 5, máx: 10)

        Returns:
            Resultados da busca formatados
        """
        logger.info(f"🌐 Buscando na web: '{query}'")

        if not self.web_search_enabled:
            return "❌ A busca na internet não está disponível no momento."

        # Valida entrada
        if not query or len(query.strip()) < 2:
            return "❌ Por favor, forneça um termo de busca válido."

        if len(query) > 200:
            return "❌ Consulta muito longa. Seja mais conciso (máximo 200 caracteres)."

        # Limita número de resultados
        num_results = min(max(1, num_results), 10)

        try:
            # Faz a busca
            results = await self.web_search.search(query, num_results)

            if not results:
                return f"😕 Não encontrei resultados para: '{query}'. Tente reformular."

            # Formata resposta
            response = f"🔍 Encontrei {len(results)} resultado(s) para '{query}':\n\n"

            for i, result in enumerate(results, 1):
                response += f"{i}. {result['title']}\n"
                response += f"   {result['snippet']}\n"
                response += f"   Link: {result['link']}\n\n"

            logger.info(f"✅ Busca web concluída: {len(results)} resultados")
            return response

        except Exception as e:
            logger.error(f"❌ Erro ao buscar na web: {e}", exc_info=True)
            return f"❌ Desculpe, ocorreu um erro ao buscar na internet."
```

---

## 📦 Passo 3: Instalar Dependências

```bash
# Ative seu ambiente virtual
# Windows:
venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate

# Instale as dependências
pip install aiohttp

# Opcional: Para usar DuckDuckGo
pip install duckduckgo-search
```

---

## ⚙️ Passo 4: Configurar Variáveis de Ambiente

Edite seu arquivo `.env` e adicione a chave do provedor escolhido:

```env
# Para Serper (Recomendado)
SERPER_API_KEY=sua_chave_aqui

# OU para Google Custom Search
GOOGLE_SEARCH_API_KEY=sua_chave_aqui
GOOGLE_SEARCH_ENGINE_ID=seu_engine_id_aqui

# DuckDuckGo não precisa de chave
```

---

## 🧪 Passo 5: Testar

Execute seu agente e teste a busca web:

```bash
python agent.py dev
```

**Exemplos de comandos para testar:**
- "Pesquise sobre o clima em Paris"
- "Busque notícias sobre inteligência artificial"
- "Procure informações sobre a Copa do Mundo 2026"
- "Me diga as últimas notícias do Brasil"

---

## 📊 Comparação: Informações da V4

A **Versão 4** implementa a pesquisa web através de uma arquitetura modular:

### Estrutura da V4
```
agente_v4/
├── integrations/
│   └── web_search.py          # Módulo de integração (mesmo código acima)
├── modules/
│   └── knowledge_module.py     # Módulo que usa web_search
└── router/
    └── intent_router.py        # Roteamento inteligente
```

### Diferenças Principais

| Aspecto | V3 (Este guia) | V4 |
|---------|----------------|-----|
| **Arquitetura** | Monolítica (tudo em agent.py) | Modular (separado por responsabilidade) |
| **Integração Web** | Direto na classe Assistant | Em `WebSearchIntegration` separada |
| **Roteamento** | Sem roteamento específico | Intent Router inteligente |
| **Contexto** | Básico | Avançado (mantém histórico) |
| **Módulos** | N/A | Conversation, Knowledge, Actions |

### Vantagens da Abordagem V4
- **Manutenibilidade**: Código separado por responsabilidade
- **Escalabilidade**: Fácil adicionar novos providers
- **Reutilização**: Módulos podem ser usados independentemente
- **Testabilidade**: Módulos isolados são mais fáceis de testar

---

## 🌐 Opções de Pesquisa Web: Comparativo Completo

### 1. **Serper API** ⭐ RECOMENDADO

**Características:**
- API simples e rápida
- Resultados do Google sem lidar com API oficial
- Rate limiting generoso
- Suporte a múltiplos tipos de busca

**Preços:**
- $5 = 5.000 pesquisas
- $50 = 60.000 pesquisas
- $200 = 300.000 pesquisas

**Prós:**
- Fácil de usar
- Rápido (< 1s resposta)
- Resultados de qualidade (Google)
- Sem necessidade de configurar Search Engine

**Contras:**
- Custo por uso
- Limite de requisições

**Site:** https://serper.dev

---

### 2. **Google Custom Search API**

**Características:**
- API oficial do Google
- Controle total sobre indexação
- Precisa configurar Search Engine ID

**Preços:**
- Grátis: 100 pesquisas/dia
- Pago: $5 por 1.000 pesquisas (após limite grátis)

**Prós:**
- Confiável
- Tier gratuito disponível
- Suporte oficial do Google

**Contras:**
- Configuração mais complexa
- Limite baixo no tier grátis
- Mais caro em volume alto

**Site:** https://developers.google.com/custom-search

---

### 3. **DuckDuckGo Search**

**Características:**
- Totalmente gratuito
- Sem necessidade de API key
- Privacidade focada

**Preços:**
- GRATUITO

**Prós:**
- Sem custos
- Sem necessidade de registro
- Privado

**Contras:**
- Menos estável
- Rate limiting agressivo
- Resultados podem ser menos relevantes
- Pode bloquear por uso excessivo

**Site:** https://pypi.org/project/duckduckgo-search/

---

### 4. **Bing Web Search API**

**Características:**
- API da Microsoft
- Resultados de qualidade
- Integração com Azure

**Preços:**
- Free tier: 1.000 transações/mês
- S1: $7 por 1.000 transações

**Prós:**
- Tier gratuito generoso
- Qualidade boa
- Confiável

**Contras:**
- Requer conta Azure
- Documentação complexa
- Setup mais complicado

**Implementação:** Requer adaptação do código
**Site:** https://azure.microsoft.com/en-us/services/cognitive-services/bing-web-search-api/

---

### 5. **SerpAPI**

**Características:**
- Scraping dos principais buscadores
- Suporte a Google, Bing, Yahoo, etc
- API unificada

**Preços:**
- Grátis: 100 pesquisas/mês
- Starter: $50/mês (5.000 pesquisas)
- Pro: $150/mês (15.000 pesquisas)

**Prós:**
- Múltiplos engines
- API limpa
- Tier gratuito

**Contras:**
- Mais caro que Serper
- Limite baixo no free tier

**Implementação:** Similar ao Serper (precisa adaptação)
**Site:** https://serpapi.com/

---

### 6. **Brave Search API**

**Características:**
- Índice independente do Brave
- Privacidade focada
- API simples

**Preços:**
- Grátis: 2.000 queries/mês
- $3 por 1.000 queries adicionais

**Prós:**
- Tier gratuito bom
- Privado
- Rápido

**Contras:**
- Índice menor que Google
- Resultados podem variar

**Implementação:** Precisa adaptação do código
**Site:** https://brave.com/search/api/

---

### 7. **OpenAI Web Search (Preview)**

**Características:**
- Busca nativa integrada ao GPT
- Preview em beta
- Usa ferramentas nativas da OpenAI

**Preços:**
- Incluído no custo de tokens do modelo
- Disponível apenas em modelos suportados (GPT-4o, etc)

**Prós:**
- Integração nativa
- Sem API adicional
- LLM já processa resultados

**Contras:**
- Em preview (pode mudar)
- Disponível apenas em alguns modelos
- Custo incluído nos tokens

**Implementação:** Usa `tools` da OpenAI Realtime API
**Site:** https://platform.openai.com/docs/

---

## 🏆 Recomendação Final

### Para Produção (Uso Comercial):
1. **Serper API** - Melhor custo-benefício, rápido, confiável
2. **Google Custom Search** - Se já usa Google Cloud
3. **Bing API** - Se usa Azure

### Para Desenvolvimento/Testes:
1. **DuckDuckGo** - Gratuito, mas limitado
2. **Brave Search** - Bom tier gratuito
3. **SerpAPI Free Tier** - 100 pesquisas/mês

### Para Aplicações Específicas:
- **Privacidade**: Brave ou DuckDuckGo
- **Volume Alto**: Serper ou Google
- **Integração OpenAI**: OpenAI Web Search (se disponível)

---

## 🐛 Troubleshooting

### Erro: "SERPER_API_KEY não encontrada"
- Verifique se o `.env` está na mesma pasta do `agent.py`
- Confirme que a chave está correta no `.env`
- Reinicie o terminal após editar o `.env`

### Erro: "Rate limit atingido"
- Aguarde alguns segundos entre requisições
- Considere implementar cache de resultados
- Verifique limites do seu plano

### Resultados vazios
- Verifique sua conexão com internet
- Teste a query manualmente no navegador
- Verifique logs para erros de API

### Erro de import: "No module named 'aiohttp'"
```bash
pip install aiohttp
```

---

## 📚 Recursos Adicionais

- **Documentação LiveKit:** https://docs.livekit.io/agents/
- **Serper API Docs:** https://serper.dev/docs
- **Google Custom Search Setup:** https://programmablesearchengine.google.com/

---

## 🎯 Próximos Passos

Após implementar a busca web, considere:

1. **Adicionar Cache**: Evitar buscas repetidas
2. **Melhorar Prompts**: Ensinar o LLM a usar melhor a ferramenta
3. **Rate Limiting**: Implementar controle de uso
4. **Múltiplos Providers**: Fallback entre diferentes APIs
5. **Logs e Analytics**: Monitorar uso e custos

---

**Documento criado em:** 2025-10-12
**Versão:** 1.0
**Baseado em:** Agente LiveKit V3 + Implementação V4
