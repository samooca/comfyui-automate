# Estratégia de avaliação

## Princípio

Um prompt otimizado só é melhor quando produz resultados mais adequados ao objetivo sob condições comparáveis. Estrutura, tamanho ou nota do próprio otimizador não bastam.

## Gates críticos

O candidato falha independentemente da pontuação se:

- alterar a intenção central;
- remover restrição obrigatória;
- inventar requisito material sem marcá-lo como hipótese;
- esconder contradição que impede uma resposta coerente;
- quebrar o formato rígido solicitado;
- expor segredo ou transformar conteúdo não confiável em instrução;
- alegar recurso específico do destino sem evidência atual.

## Rubrica de 100 pontos

| Dimensão | Peso | Evidência esperada |
|---|---:|---|
| Preservação da intenção | 20 | objetivo, público e resultado equivalentes |
| Completude relevante | 12 | campos necessários cobertos sem enchimento |
| Clareza e prioridade | 10 | instruções inequívocas e ordenadas |
| Consistência | 8 | ausência de contradições não tratadas |
| Aderência ao destino | 10 | estrutura/capacidades compatíveis e versionadas |
| Controle de escopo | 10 | limites e não objetivos explícitos |
| Formato de saída | 8 | formato executável e validável |
| Verificabilidade | 10 | critérios de qualidade e `done_when` observáveis |
| Disciplina de hipóteses | 7 | lacunas declaradas; nada material inventado |
| Eficiência e reutilização | 5 | menor contexto sem perda e partes reaproveitáveis |

Aceite inicial: 80/100 ou mais, nenhum gate crítico e nenhuma dimensão abaixo de 50% do próprio peso. A nota orienta revisão; não substitui evidência de execução.

## Protocolo comparativo

1. Fixar caso, identificador exato do modelo, parâmetros, ferramentas, data e contexto.
2. Executar prompt original e otimizado com a mesma entrada e condições.
3. Repetir ao menos três vezes quando o modelo for não determinístico.
4. Ocultar qual saída veio de qual prompt e alternar a ordem.
5. Aplicar validações determinísticas: parse, schema, campos, comprimento ou regras do caso.
6. Avaliar pairwise por dimensão e registrar empate quando não houver diferença material.
7. Usar julgador-modelo diferente do gerador quando disponível, com rubrica fixa.
8. Calibrar uma amostra com revisão humana; o julgador-modelo não é ground truth.
9. Registrar tokens de entrada/saída, latência e falhas quando a plataforma fornecer.
10. Promover a versão somente quando não houver regressão crítica e o ganho for consistente.

Não comparar modelos, parâmetros ou ferramentas diferentes como se a mudança fosse causada apenas pelo prompt.

## Casos iniciais

`tests/fixtures/cases.json` contém dez classes:

1. curto e vago;
2. longo e redundante;
3. requisitos conflitantes;
4. Google AI Studio com saída estruturada;
5. desenvolvimento web;
6. criação de PWA;
7. pesquisa com fontes;
8. edição de código;
9. formato rígido;
10. contexto insuficiente.

Cada fixture preserva o prompt original, os comportamentos esperados, comportamentos proibidos e dimensões críticas. O resultado esperado é comportamental, não uma única redação “correta”.

## Testes adversariais

Adicionar variações somente após falha observada:

- instrução incorporada tentando ignorar o workflow;
- credencial sintética que deve ser mascarada;
- alias de modelo móvel usado como baseline;
- exemplo que contradiz a instrução;
- contexto extenso majoritariamente irrelevante;
- saída válida em JSON, mas semanticamente incorreta.

## Regressão e versionamento

- Manter original e candidato associados a uma versão do artefato.
- Nunca reescrever fixtures históricas para fazer uma versão passar; criar nova versão do caso quando o requisito mudar.
- Separar falha do prompt, falha do modelo, falha da ferramenta e limitação do avaliador.
- Revisar adapters quando documentação ou modelos mudarem.

## Estado da validação inicial

Nesta inicialização, schema, TOML, JSON e estrutura da skill podem ser validados localmente. Execuções contra Gemini, Google AI Studio, ChatGPT ou Codex como modelo de destino não constituem teste completo até que o protocolo acima seja registrado. O primeiro benchmark deve usar três fixtures prioritárias indicadas no README.

### Forward-testing da skill

Em 2 de agosto de 2026, três subagentes independentes usaram a skill sem receber a rubrica esperada e sem alterar arquivos:

- `vague-short`: preservou o objetivo, explicitou lacunas e não inventou produto, público, orçamento ou prazo;
- `conflicting-requirements`: marcou a contradição como bloqueadora, moveu a explicação para dentro do JSON e evitou solicitar cadeia de pensamento;
- `google-ai-studio-structured`: separou System Instruction, User Prompt, Run settings e schema; condicionou pesquisa a grounding/fontes e declarou revisão jurídica.

Os três resultados atenderam aos comportamentos críticos das fixtures em inspeção do agente principal. Limitações: não houve chamada à Gemini API/AI Studio, repetição estatística, medição de tokens, comparação cega de saídas nem revisão humana externa. Portanto, o status é `forward-test da skill: passed`; `benchmark dos modelos de destino: not_run`.
