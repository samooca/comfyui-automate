# Adaptadores por destino

Use apenas o adaptador do destino solicitado. Prefira documentação atual e registre a versão do adaptador como `2026-08-04.1`.

## Google AI Studio

Entregue blocos separados quando aplicáveis:

1. `System Instruction`: comportamento durável, limites, papel e regras críticas; nunca incluir segredos.
2. `User Prompt`: contexto, dados e tarefa da execução atual.
3. `Run settings`: modelo exato, ferramentas necessárias, saída estruturada, grounding e parâmetros que precisam ser testados.
4. `Schema`: JSON Schema somente quando a resposta será consumida como dados.

- Trate AI Studio como ambiente de prototipação e teste, não como sistema de versionamento do projeto.
- Coloque restrições críticas na System Instruction ou no início.
- Para contexto longo, forneça o contexto antes e a tarefa específica ao final, com transição explícita.
- Use exemplos few-shot específicos, variados e com formatação consistente quando corrigirem um comportamento medido.
- Recomende Grounding with Google Search apenas para fatos recentes, obscuros ou que exijam fontes atuais.
- Recomende Code Execution apenas quando cálculo ou execução verificável forem necessários.
- Distinga Structured Outputs, usados para a resposta final, de Function Calling, usado para solicitar ações intermediárias à aplicação.
- Não altere temperatura, `top_p` ou `top_k` de modelos Gemini 3.x sem hipótese testável; use os padrões oficiais como baseline.

## Gemini API

Além das regras do AI Studio:

- Registre o identificador exato do modelo e sua classe (`stable`, `preview`, `latest` ou `experimental`).
- Prefira versão estável e específica para baselines de produção e regressão.
- Use Structured Outputs com schema simples e descrições claras; valide semanticamente o resultado na aplicação.
- Considere que system instructions, ferramentas e descrições de funções consomem tokens de entrada.
- Não presuma limites de contexto, recursos ou parâmetros entre gerações. Consulte a página do modelo.
- Trate cache de contexto e serviços de avaliação como otimizações opcionais.

## Codex

Antes de otimizar, classifique a modalidade sem criar um novo campo no contrato canônico:

- `nova-tarefa-em-projeto-existente`: há um repositório ou pasta de trabalho que deve ser inspecionado e preservado;
- `inicio-de-novo-projeto`: a tarefa cria uma estrutura nova dentro de uma raiz explicitamente autorizada;
- `indefinida`: use `[INFORMAR]` quando a escolha alterar materialmente caminhos, arquivos ou comportamento.

Entregue um bloco copiável chamado `Prompt inicial para Codex`, em versão curta e completa quando ambas trouxerem valor. Estruture-o com objetivo, raiz autorizada, estado a inspecionar, contexto disponível, escopo de arquivos, comportamento a preservar, ações permitidas e proibidas, critérios de aceite, comandos de validação e evidências esperadas.

- Use `AGENTS.md` para convenções permanentes e skills para workflows reutilizáveis; não duplique ambos no prompt.
- Oriente o Codex a ler as instruções aplicáveis e inspecionar `git status`, estrutura, documentação e arquivos relevantes antes de propor ou editar.
- Em `inicio-de-novo-projeto`, exija confirmação da raiz autorizada e reutilização da estrutura existente antes de criar pastas ou arquivos; não prescreva scaffold antecipadamente.
- Prefira instruções enxutas, uma vez cada, e ferramentas somente quando necessárias.
- Delegue apenas partes independentes e delimitadas quando o usuário ou as instruções aplicáveis pedirem agentes; defina responsabilidade e consolidação no agente principal.
- Separe exploração, escrita e revisão quando a independência reduzir risco, sem transformar pesquisa em autorização para publicar ou escrever em sistemas externos.
- Defina limites de autonomia e quando pedir aprovação para ações destrutivas, externas ou fora do escopo.
- Trate GitHub, histórico de chats, navegador autenticado, redes sociais, modelos locais e conectores como fontes condicionais: verificar acesso real e registrar a limitação quando não estiverem disponíveis.
- Para pesquisa temporal, exigir datas, links/fontes e distinção entre evidência, inferência e recomendação.
- Para geração local, primeiro inventariar workflows, checkpoints, parâmetros, hardware e comandos existentes; não afirmar que imagens foram geradas sem executar e verificar os artefatos.
- Não prescreva arquivos, stack ou agentes antes de inspecionar o repositório.
- Não considerar análise, planejamento, geração de prompts, renderização, revisão visual e publicação como etapas equivalentes.

## ChatGPT

- Produza um prompt autocontido para a conversa atual.
- Declare objetivo, contexto, formato e critérios sem presumir conectores, memória, arquivos ou ferramentas.
- Quando uma capacidade externa for necessária, indique-a como condição, não como capacidade garantida.
- Evite repetir instruções de estilo e não peça exposição de raciocínio interno.

## Destino genérico ou desconhecido

- Aplique apenas o schema canônico e as regras universais.
- Não invente sintaxe, papéis especiais, tags ou parâmetros específicos.
- Liste a adaptação por modelo como pendente se ela puder alterar materialmente o resultado.
