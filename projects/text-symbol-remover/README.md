# Text and Symbol Remover

Projeto isolado para remover textos, logos, marcas, símbolos e watermarks de imagens em lote com o ComfyUI Desktop e Qwen Image Edit 2511.

## Uso rápido

1. Deixe o ComfyUI Desktop aberto e confirme que a API responde em `http://127.0.0.1:8000`.
2. Coloque as imagens em `input` (`.png`, `.jpg`, `.jpeg` ou `.webp`).
3. Dê duplo clique em `run_text_symbol_remover.bat`.
4. Revise os resultados em `output/final`.

As 6 imagens fornecidas para teste já estão copiadas em `input`. O processo nunca altera os arquivos originais e usa nomes versionados nas saídas.

## Estrutura

- `input`: imagens que serão editadas.
- `output/final`: resultados baixados do ComfyUI.
- `output/review`: local reservado para resultados aprovados manualmente.
- `workflows/api`: cópia adaptada do workflow API do Qwen Image Edit.
- `automation`: runner Python chamado pelo `.bat`.
- `config/settings.json`: prompt, endpoint, timeout, seed e nomes dos modelos.
- `manifests/jobs`: evidência por imagem e resumo de cada execução.
- `logs`: reservado para logs adicionais.
- `working`: arquivos intermediários locais; a imagem enviada ao ComfyUI recebe um subdiretório versionado.

## Comandos úteis

Somente validar instalação, nós e modelos:

```bat
run_text_symbol_remover.bat --dry-run
```

Processar somente a primeira imagem:

```bat
run_text_symbol_remover.bat --limit 1
```

Processar toda a pasta `input`:

```bat
run_text_symbol_remover.bat
```

## Critério de qualidade

O runner confirma que o workflow executou e que uma imagem foi produzida. Isso é validação técnica, não aprovação visual. Cada resultado deve ser revisado para verificar:

- ausência total de letras, números, logos, símbolos, placas, telas, embalagens e watermarks;
- reconstrução natural do fundo;
- pessoas, objetos, geometria, iluminação, materiais e enquadramento preservados;
- ausência de pseudo-texto ou novas marcas inventadas pelo modelo.

Resultados aprovados podem ser copiados manualmente para `output/review`. O projeto não sobrescreve saídas anteriores.
