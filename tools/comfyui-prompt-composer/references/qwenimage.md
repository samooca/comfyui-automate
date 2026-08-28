# Qwen-Image (ComfyUI) — notas práticas de prompting

Baseado em documentação do ComfyUI (workflow nativo) e materiais públicos do Qwen-Image.

## O que o modelo faz muito bem

- **Tipografia / texto dentro da imagem** (multilíngue)
- Boas composições com instruções relativamente diretas

## Como escrever prompts melhores

- **Coloque o assunto primeiro** (o que mais importa)
- Diga **estilo + composição + iluminação** explicitamente
- Quando houver texto, sempre inclua:
  - texto exato entre aspas
  - idioma
  - posição e tamanho aproximado
  - tipo de fonte e legibilidade

## Negative prompt (quando usar)

Qwen-Image pode usar negative prompt. Use para:
- qualidade geral: blurry, low quality, low resolution
- anatomia: deformed, extra fingers
- tipografia: distorted text, misspelled text
- limpeza: watermark, logo

Se o workflow que você usa recomenda CFG baixo (ex.: versões destiladas/rápidas), mantenha o negative curto.

## Dicas de parâmetros (referência geral)

Dependendo do workflow/model variant:
- versões destiladas/rápidas podem preferir **CFG ~ 1** e steps menores
- para **texto mais difícil**, aumente steps e um CFG/guidance moderado (conforme seu workflow)

> Em ComfyUI, o prompt vai no nó de texto (ex.: *CLIP Text Encoder*). O negative prompt vai no encoder negativo (se o workflow tiver).

## Fonte principal (leitura)

- Tutorial do ComfyUI (Qwen-Image workflow nativo): https://docs.comfy.org/tutorials/image/qwen/qwen-image
- Repositório Qwen-Image (exemplos e notas): https://github.com/QwenLM/Qwen-Image
