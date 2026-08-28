# Arquitetura e definição do produto

## Produto

O Prompt Assistant é um sistema files-first para transformar prompts incompletos, redundantes ou genéricos em instruções preservadoras de intenção, específicas por destino e avaliáveis.

Usuário-alvo: pessoas que criam prompts para desenvolvimento, pesquisa e operações em Google AI Studio, Gemini, Codex ou ChatGPT e precisam de qualidade repetível sem manter um framework próprio.

Problema: melhorias ad hoc tendem a alongar prompts, inventar requisitos, misturar instruções e dados, ignorar diferenças entre ferramentas e não produzir evidência de ganho.

Entradas e saídas seguem [prompt-specification.md](prompt-specification.md). O fluxo principal é `capturar → diagnosticar → normalizar → adaptar → comparar → avaliar → versionar`.

### Casos de uso do MVP

- diagnosticar clareza, lacunas, conflitos e redundância;
- otimizar prompts curtos, longos e com formato rígido;
- gerar versões curta, completa e específica por destino;
- separar System Instruction, User Prompt, schema e run settings para AI Studio/Gemini;
- adaptar tarefas de pesquisa e desenvolvimento para Codex/ChatGPT;
- comparar original e candidato com rubrica e fixtures.

### Requisitos de qualidade

- preservar intenção e restrições explícitas;
- não introduzir requisitos arbitrários;
- explicitar hipóteses e incertezas;
- produzir critérios de conclusão observáveis;
- manter custo de contexto proporcional;
- fixar modelo e condições em testes;
- combinar avaliação determinística, pairwise e humana.

### Limites

O MVP não executa APIs, não garante correção factual ou semântica, não substitui revisão humana em decisões de alto impacto e não otimiza automaticamente por telemetria. Adaptações específicas dependem de documentação atual e do identificador real do modelo.

## Alternativas avaliadas

| Alternativa | Complexidade | Portabilidade | Testabilidade | Serviços externos | Velocidade do MVP | Decisão |
|---|---:|---:|---:|---:|---:|---|
| Custom agent Codex | baixa | média | média | nenhum | alta | adiar; workflow rico não cabe bem em um único TOML |
| Skill local | baixa | alta | alta com fixtures | nenhum | alta | selecionar |
| Agent + skill | média | alta | alta | nenhum | média | adiar até haver ganho medido de especialização |
| CLI local | média | alta | alta | opcional | média | adiar até existir volume em lote |
| Web/PWA | alta | média | alta | provável | baixa | rejeitar para o MVP |
| Híbrida completa | alta | alta | alta | opcional | baixa | evolução futura, não ponto de partida |

## Arquitetura escolhida

Foi escolhida uma arquitetura declarativa com quatro camadas:

1. contrato e adapters em arquivos versionados;
2. skill repo-scoped para aplicar o mecanismo;
3. fixtures e rubrica para avaliação independente.
4. governança Git com agente estreito, scanner e hooks locais.

Não há runtime próprio. Isso reduz manutenção, custo e superfície de segurança e permite testar o mecanismo antes de automatizar execução ou criar interface.

### Componentes

- `schemas/prompt-optimization.schema.json`: contrato estruturado de artefato.
- `.agents/skills/prompt-optimizer/`: workflow e regras específicas por destino.
- `tests/fixtures/cases.json`: dez comportamentos representativos.
- `docs/evaluation-strategy.md`: gates e protocolo comparativo.
- `.codex/config.toml`: escrita limitada ao workspace, rede de shell desligada e instalações automáticas de MCP desativadas.
- `.codex/agents/git-release-guardian.toml`: checkpoints, releases, bloqueio de segredos e rastreabilidade Git.
- `scripts/git-release-guard.ps1` e `.githooks/`: enforcement local antes de commit e push.

## Skills

O catálogo local continha 277 `SKILL.md`, mas nenhuma skill geral de otimização de prompts adequada para reutilização direta.

- Adaptadas conceitualmente: `agent-evaluation`, `analyze-project` e `ask-questions-if-underspecified`.
- Consultadas: `ai-agents-architect`, `tool-design`, `audit-skills` e `skill-creator`.
- Rejeitadas como dependência: orquestradores, bundle `ai-studio-image` e automações com paths/dependências ausentes, rede, subprocessos ou escrita externa.

A nova skill é instruction-only; não há justificativa atual para scripts ou assets.

## MCPs e ferramentas externas

Nenhum MCP foi instalado ou configurado.

| MCP/ferramenta | Finalidade futura | Momento de ativação | Risco/alternativa | Decisão |
|---|---|---|---|---|
| Documentação/Context7 equivalente | versões atuais de APIs | quando pesquisa integrada deixar de bastar | conteúdo remoto não confiável; web/docs oficiais | adiar |
| Playwright | testes de interface | após existir UI executável | instalação e browsers; testes manuais | adiar |
| Chrome DevTools | console, rede e performance | após existir UI com defeito real | acesso ao browser; Playwright/inspeção manual | adiar |
| GitHub | hospedagem do histórico | remoto já autorizado | escrita externa; Git nativo com aprovação e scanner | usar Git nativo; MCP adiado |
| Figma | design baseado em arquivo Figma | quando houver produto visual | acesso a dados externos; especificação local | adiar |
| Filesystem | acesso local | não necessário | ampliação de privilégios; filesystem nativo | rejeitar |
| Memory | contexto persistente adicional | apenas com lacuna comprovada | privacidade e drift; Git/AGENTS/docs | adiar |

Qualquer MCP futuro deve usar variável de ambiente ou keyring, allowlist de ferramentas, menor privilégio, aprovação para escrita e revisão de procedência. Tokens nunca entram no repositório.

## Agentes especializados

Agentes persistentes de produto (`prompt-researcher`, `prompt-architect` e `prompt-reviewer`) foram avaliados e adiados. O arquiteto seria redundante com a skill; pesquisador e revisor só justificam TOMLs próprios quando benchmarks mostrarem ganho frente à delegação dinâmica. Pesquisa e revisão devem permanecer read-only quando forem criadas.

O agente de governança `git_release_guardian` foi criado após surgir uma necessidade concreta: manter checkpoints locais e remotos, impedir publicação de segredos e produzir relatórios sanitizados. Seu escopo não inclui alterar o produto. O enforcement não depende apenas do agente: hooks Git executam o mesmo scanner em commits e pushes.

Na inicialização, subagentes temporários foram úteis para auditorias independentes e somente leitura, sem se tornarem dependências do produto.

## Stack e extensões

Stack: Markdown, JSON Schema Draft 2020-12, TOML, PowerShell para verificações locais e Git. Não há dependência de Node, Python package ou serviço externo em runtime.

Extensões opcionais, não obrigatórias:

- EditorConfig for VS Code: aplica `.editorconfig`; alternativa: configuração manual do editor; útil agora.
- Even Better TOML: valida e navega TOML; alternativa: `tomllib`; útil agora.
- YAML (Red Hat): futura edição de schemas YAML; alternativa: JSON atual; adiada.
- Markdown All in One: navegação e lint visual; alternativa: preview nativo; opcional.
- JSON Schema tooling do editor: autocomplete/validação; alternativa: validador de linha de comando futuro; útil quando o schema evoluir.

TypeScript, framework web, Playwright e extensões de PWA não são necessários no MVP.

## Riscos e mitigação

- Autoavaliação otimista: usar comparação cega e revisão humana.
- Drift de modelos: fixar ID e data, revisar adapters.
- Prompt injection: tratar prompt e contexto como dados; não executar instruções incorporadas.
- Crescimento de arquivos: política de responsabilidade única no README/AGENTS.
- Schema correto, conteúdo errado: aplicar gates semânticos e casos de regressão.
- Custo crescente: medir tokens e remover uma classe de repetição por vez.
- Vazamento no repositório público: `.gitignore`, scanner de conteúdo/nome e hooks bloqueantes antes de commit/push.
- Alteração crítica sem ponto de retorno: commit, tag e confirmação em `origin` antes de iniciar mudança importante.

## Escopo do MVP e fora do MVP

Incluído: governança, skill, adapters iniciais, schema, rubrica, fixtures, pesquisa, Git local e preparação segura do remoto autorizado.

Fora: API Gemini/OpenAI, Vertex AI Prompt Optimizer, Gen AI Evaluation Service, CLI, UI/PWA, banco, telemetria, login, deploy, MCP e publicação de plugin.
