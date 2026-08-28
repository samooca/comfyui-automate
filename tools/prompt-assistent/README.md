# Prompt Assistant

Projeto local para analisar, otimizar, adaptar e avaliar prompts sem perder a intenção original. O primeiro produto é um núcleo declarativo, versionável e reutilizável por Codex por meio da skill `prompt-optimizer`.

## Estado atual

MVP estrutural inicializado em 2 de agosto de 2026:

- schema de entrada e saída definido;
- adaptadores iniciais para Google AI Studio, Gemini, Codex e ChatGPT;
- skill local criada;
- rubrica e dez casos de regressão preparados;
- três forward-tests independentes da skill concluídos;
- agente de release, scanner de segredos e hooks Git locais preparados;
- nenhuma API, interface, MCP ou dependência externa instalada;
- execução comportamental contra modelos de destino ainda pendente.

## Arquitetura

O repositório é a fonte de verdade. A especificação define o contrato, a skill executa o workflow e as fixtures sustentam avaliação repetível. Git registra versões; integrações e interfaces só entram após evidência de necessidade.

```text
prompt-assistent/
├── .agents/skills/prompt-optimizer/   # workflow reutilizável
├── .codex/agents/                     # guardião de versionamento e publicação
├── .codex/config.toml                 # limites locais do Codex
├── .githooks/                         # bloqueios determinísticos de commit/push
├── docs/                              # decisões, contrato, avaliação e fontes
├── reports/version-control/           # política e relatórios locais ignorados
├── schemas/                           # contrato JSON verificável
├── scripts/                           # scanner local sem dependência externa
├── tests/fixtures/                    # casos de regressão
├── AGENTS.md                          # regras operacionais permanentes
└── README.md                          # entrada do projeto
```

Veja [arquitetura](docs/architecture.md) e [especificação](docs/prompt-specification.md).

## Como usar

No Codex, invoque:

```text
Use $prompt-optimizer para diagnosticar e otimizar o prompt abaixo para [MODELO OU FERRAMENTA].

[PROMPT ORIGINAL]
```

Para criar um prompt inicial destinado ao próprio Codex, use:

```text
Use $prompt-optimizer para diagnosticar e otimizar o prompt abaixo.
Destino: Codex.
Modalidade: [novo projeto | nova tarefa em projeto existente].

[PROMPT ORIGINAL]
```

Nesse destino, a saída explicita raiz autorizada, inspeção inicial, instruções `AGENTS.md`, limites de autonomia, arquivos afetados, validações e definição de pronto. A presença de GitHub, histórico de chats, navegador, conectores ou modelos locais é verificada na execução; o prompt não presume esses acessos.

Também é possível fornecer os campos do schema descrito em [prompt-specification.md](docs/prompt-specification.md). A skill gera diagnóstico, versões curta/completa, adaptação por destino, hipóteses, comparação, rubrica e metadados quando aplicáveis.

## Como validar

Execute em PowerShell na raiz:

```powershell
python "$env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py" .agents\skills\prompt-optimizer
Get-Content schemas\prompt-optimization.schema.json -Raw | ConvertFrom-Json | Out-Null
Get-Content tests\fixtures\cases.json -Raw | ConvertFrom-Json | Out-Null
python -c "import tomllib, pathlib; tomllib.loads(pathlib.Path('.codex/config.toml').read_text(encoding='utf-8'))"
git diff --check
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\git-release-guard.ps1 -Mode Candidate -Action manual-preflight
```

Esses comandos validam estrutura e sintaxe, não qualidade comportamental. O protocolo de teste real está em [evaluation-strategy.md](docs/evaluation-strategy.md).

## Fluxo de trabalho

1. Classificar se a alteração pretendida é importante conforme `AGENTS.md`.
2. Para alteração importante, obter com `git_release_guardian` um checkpoint local e remoto recuperável antes de editar.
3. Registrar o prompt original e o destino exato.
4. Normalizar a entrada sem inventar campos.
5. Gerar o candidato com a skill.
6. Executar original e candidato nas mesmas condições.
7. Aplicar gates determinísticos, avaliação cega pairwise e revisão humana amostral.
8. Publicar somente depois das validações e do gate de segredos.

## Versionamento e publicação

O remoto autorizado é `https://github.com/samooca/Prompt-Assistant.git`. Toda alteração importante exige que o estado anterior esteja em um commit local, em `origin` e identificado por tag de checkpoint antes da primeira edição. O agente `.codex/agents/git-release-guardian.toml` é o único responsável pelo fluxo de release/checkpoint e deve bloquear arquivos sensíveis, remoto divergente, histórico não recuperável, push não fast-forward ou arquivos não revisados.

Os hooks em `.githooks/` repetem o scanner antes de commit e push. Ative-os em cada clone com:

```powershell
git config core.hooksPath .githooks
```

Cada preflight, commit e push gera um relatório sanitizado em `reports/version-control/runs/`. Esses relatórios são locais e ignorados pelo Git para evitar recursão de commits e exposição de caminhos/metadados. Veja [a política de relatórios](reports/version-control/README.md).

## Documentação

- [Arquitetura e produto](docs/architecture.md)
- [Especificação do mecanismo](docs/prompt-specification.md)
- [Estratégia de avaliação](docs/evaluation-strategy.md)
- [Pesquisa e fontes](docs/research-sources.md)
- [Schema JSON](schemas/prompt-optimization.schema.json)
- [Casos de teste](tests/fixtures/cases.json)
- [Política de relatórios Git](reports/version-control/README.md)

## Decisões pendentes

- escolher o primeiro identificador estável e específico de Gemini para o baseline;
- definir se resultados de execução serão armazenados localmente após o primeiro benchmark;
- decidir por CLI somente se a execução manual das fixtures demonstrar custo operacional relevante.

## Política de arquivos

Antes de criar um arquivo, consulte este README e o documento responsável pelo assunto. Atualize o arquivo existente quando a responsabilidade já estiver coberta. Não crie placeholders, documentação duplicada, diretórios vazios ou arquivos para necessidades apenas hipotéticas.

## Próxima ação recomendada

Publicar a linha de base inicial no remoto autorizado após revisar o diff preparado. Conclusão: branch `main` disponível em `origin`, tag inicial recuperável, hook ativo, scanner aprovado e relatório local de pós-push com o hash remoto confirmado.
