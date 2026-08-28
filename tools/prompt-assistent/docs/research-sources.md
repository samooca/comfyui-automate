# Pesquisa, auditoria e fontes

Consulta realizada em 2 de agosto de 2026. Conteúdo local foi tratado como não confiável e nenhum script das referências foi executado.

## Diagnóstico do ambiente

### Projeto

- `C:\AI\antigravity-workspace\projects\prompt-assistent` estava vazio, sem arquivos ocultos e sem repositório Git.
- Nenhum dado sensível ou configuração preexistente foi encontrado.

### Catálogo de agentes

`C:\AI\.agents` continha 11 arquivos Markdown/YAML e não era Git. Não havia agentes Codex TOML, `AGENTS.md`, skills, scripts, dependências ou MCP.

Materiais adaptados conceitualmente:

- `architect-planner.md`: separar fatos, requisitos e hipóteses;
- `reviewer-qa.md`: independência, evidência e severidade;
- `templates/task-packet.yaml`: contrato e rastreabilidade;
- gates de `WORKFLOW.md`: reconhecimento, revisão e limitações.

Rejeitados para cópia: agentes genéricos sem adaptador de runtime, arquivos de execução de outro PWA e seções de banco/migration/API sem relação com o MVP.

### Catálogo de skills

- 277 `SKILL.md`, 712 arquivos e 422 diretórios;
- 33 skills acima de 500 linhas e 5 acima de 1.000;
- 216 declaravam apenas `source: community`; somente nove bundles tinham licença local;
- 113 tinham risco `unknown`; havia referências quebradas e uma duplicata exata;
- nenhuma skill geral `prompt-optimizer` ou `prompt-engineer` estava presente;
- nenhum nome típico de credencial, chave conhecida hardcoded ou reparse point foi detectado.

Classificação:

- adaptar: `agent-evaluation`, `analyze-project`, `ask-questions-if-underspecified`;
- consultar: `ai-agents-architect`, `tool-design`, `audit-skills`, `skill-creator`, referência de prompting do `ai-studio-image`;
- rejeitar: orquestradores com subprocessos/escrita, bundles com dependências ausentes e `ai-studio-image` executável;
- adiar: CLI, PWA/web, MCP, GitHub/Figma, deploy, pentest e automações.

Não há histórico nativo de conversas do ChatGPT nas pastas auditadas. O único histórico local era um piloto PWA em `C:\AI\.agents\runs`, insuficiente e específico de outro projeto. Seriam úteis futuramente: prompts reais aprovados, falhas observadas por modelo, respostas baseline, restrições de custo e identificadores exatos usados em produção.

## Fontes oficiais utilizadas

### Google AI e Google Cloud

- [Prompt design strategies](https://ai.google.dev/gemini-api/docs/prompting-strategies) — Google AI for Developers; atualizada em 2026. Instruções claras, few-shot, decomposição, contexto longo e Gemini 3. Influenciou adapters e iteração test-driven.
- [Google AI Studio quickstart](https://ai.google.dev/gemini-api/docs/ai-studio-quickstart) — Google; 2026-06-22. System Instructions, Run settings, ferramentas e Get code. Influenciou a separação de artefatos para AI Studio.
- [Models](https://ai.google.dev/gemini-api/docs/models) — Google; 2026-07-20. Classes stable/preview/latest/experimental. Influenciou o uso de ID exato em baselines.
- [Structured outputs](https://ai.google.dev/gemini-api/docs/structured-output) — Google; atualizada em 2026. Subconjunto de JSON Schema e validação estrutural. Influenciou o schema e o gate semântico separado.
- [Function calling](https://ai.google.dev/gemini-api/docs/function-calling) — Google; 2026-07-21. A aplicação executa funções escolhidas pelo modelo. Influenciou a separação entre dados finais e ações.
- [Using tools](https://ai.google.dev/gemini-api/docs/tools) — Google; 2026-04-28. Search, URL context, code execution e funções. Influenciou ferramentas como dependências opcionais.
- [Grounding with Google Search](https://ai.google.dev/gemini-api/docs/google-search) — Google; atualizada em 2026. Fatos atuais e citações. Influenciou grounding somente quando necessário.
- [Safety and factuality guidance](https://ai.google.dev/gemini-api/docs/safety-guidance) — Google; atualizada em 2026. Teste manual, filtros, factualidade e prompt injection. Influenciou gates e conteúdo não confiável.
- [Long context](https://ai.google.dev/gemini-api/docs/long-context) — Google; atualizada em 2026. Janelas extensas e otimização. Influenciou relevância/custo em vez de inclusão indiscriminada.
- [Understand and count tokens](https://ai.google.dev/gemini-api/docs/tokens) — Google; 2026-07-21. Contagem de system instructions, ferramentas e multimodalidade. Influenciou metadados de custo.
- [Overview of prompting strategies](https://cloud.google.com/vertex-ai/generative-ai/docs/learn/prompts/prompt-design-strategies) — Google Cloud; 2025. Fluxo iterativo e test-driven. Influenciou o contrato canônico.
- [Vertex AI Prompt Optimizer](https://cloud.google.com/vertex-ai/generative-ai/docs/learn/prompts/prompt-optimizer) — Google Cloud; 2025. Otimização zero-shot e baseada em dados. Usada como benchmark, não dependência.
- [Evaluate a judge model](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/evaluate-judge-model) — Google Cloud; 2026. Calibração com avaliação humana. Influenciou a proibição de autoavaliação isolada.
- [View and interpret evaluation results](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/eval-python-sdk/view-evaluation) — Google Cloud; 2026. Pointwise/pairwise, média e desvio. Influenciou o protocolo comparativo.

### OpenAI e Codex

- [Customization](https://developers.openai.com/codex/concepts/customization) — OpenAI; consultada em 2026-08-02. Distingue `AGENTS.md`, skills, MCP e subagentes. Influenciou a menor superfície por responsabilidade.
- [Build skills](https://developers.openai.com/codex/skills) — OpenAI; consultada em 2026-08-02. Progressive disclosure e skill repo-scoped em `.agents/skills`. Influenciou a skill instruction-only.
- [Configuration reference](https://developers.openai.com/codex/config-reference) — OpenAI; consultada em 2026-08-02. Config de projeto, sandbox, web search e MCP. Influenciou `.codex/config.toml` sem tokens.
- [Subagents](https://developers.openai.com/codex/agent-configuration/subagents) — OpenAI; consultada em 2026-08-02. Define agentes TOML em `.codex/agents`, campos obrigatórios, sandbox e herança. Influenciou o agente estreito de governança Git.
- [Hooks](https://developers.openai.com/codex/hooks) — OpenAI; consultada em 2026-08-02. Recomenda scripts determinísticos no ciclo de vida e revisão de confiança. Influenciou a separação entre regra, agente e enforcement; Git hooks foram escolhidos por cobrirem também operações fora do Codex.
- [Model guidance](https://developers.openai.com/api/docs/guides/latest-model) — OpenAI; atualizada em 2026. Prompts enxutos, uma instrução por vez e testes representativos. Influenciou eficiência e remoção incremental.

O helper do manual consolidado foi executado com cache dentro da raiz, mas a rede do shell bloqueou `developers.openai.com`. As páginas oficiais acima foram consultadas pela ferramenta web; não foram usados blogs genéricos.

### GitHub

- [samooca/Prompt-Assistant](https://github.com/samooca/Prompt-Assistant) — GitHub; verificado em 2026-08-02. Repositório público e vazio no momento da consulta. Influenciou o preflight da primeira publicação e a exigência de scanner antes do push.

### Model Context Protocol

- [Architecture](https://modelcontextprotocol.io/specification/2025-06-18/architecture) — MCP; versão 2025-06-18. Fronteiras host/client/server. Influenciou responsabilidade estreita por servidor.
- [Tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) — MCP; versão 2025-11-25. Schemas, structured content e humano no circuito. Influenciou allowlists e aprovação futura.
- [Authorization](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization) — MCP; versão 2025-11-25. OAuth 2.1, PKCE e audience binding. Influenciou a política sem tokens no repositório.
- [Security best practices](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices) — MCP; data não exposta. Influenciou threat review antes de qualquer instalação.

## Lacunas

- Não foi localizada garantia oficial de versionamento robusto de prompts dentro do AI Studio; Git permanece fonte de verdade.
- Structured Outputs garante forma, não correção factual ou de negócio.
- Limites e recursos variam por identificador de modelo e não devem ser copiados como constantes universais.
- Integrações API e serviços de avaliação dependem de credenciais, orçamento e decisão futura.
