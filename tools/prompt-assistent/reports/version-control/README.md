# Relatórios de versionamento

Esta pasta concentra evidências sanitizadas das operações de checkpoint, commit e publicação.

- `runs/`: relatórios Markdown gerados localmente pelo scanner; ignorados pelo Git.
- Um relatório registra timestamp, modo, ação, branch, hash, contagem de arquivos, resultado e identificadores de bloqueio.
- Um relatório nunca registra conteúdo correspondente, credenciais, tokens, chaves ou valores de variáveis.
- Falhas também devem gerar relatório.

Os relatórios de execução não são versionados porque cada commit/push geraria um novo arquivo, criando recursão, e porque caminhos e metadados locais não devem ser publicados por padrão. O `git_release_guardian` deve informar o caminho de cada relatório no retorno da operação.
