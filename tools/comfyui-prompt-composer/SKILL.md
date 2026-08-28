---
name: comfyui-prompt-composer
description: |
  Criar prompts (positivo/negativo) e recomendações de parâmetros para gerar imagens no ComfyUI usando os modelos Qwen-Image, FLUX e Z-Image Turbo.
  Use quando o usuário pedir “crie/melhore um prompt”, “transforme minha ideia em prompt”, “prompt para ComfyUI”,
  ou quando precisar adaptar a escrita do prompt às particularidades de cada modelo (ex.: FLUX e Z-Image Turbo sem negative prompt;
  Qwen-Image com foco em tipografia/texto na imagem).
---

# ComfyUI Prompt Composer

## Visão geral

Esta skill ajuda a transformar uma ideia em **prompt pronto para colar no ComfyUI**, escolhendo o **formato ideal de prompt** e **boas práticas específicas** para **Qwen-Image**, **FLUX** e **Z-Image Turbo**.

## Fluxo rápido (use sempre)

1. **Escolha o modelo-alvo**: `Qwen-Image` | `FLUX` | `Z-Image Turbo`.
2. **Colete requisitos mínimos** (pergunte, se faltar):
   - assunto principal + ação
   - estilo (foto / ilustração / anime / 3D / gráfico / pôster)
   - enquadramento (close, meio-corpo, wide, etc.) + ambiente
   - iluminação + clima
   - proporção/resolução desejada
   - se haverá **texto dentro da imagem** (qual texto, idioma, posição, estilo)
   - o que **evitar** (artefatos, objetos indesejados, marca d’água, etc.)
3. **Aplique o template do modelo** (ver `references/templates.md`).
4. **Entregue a saída em 3 blocos**:
   - **Prompt (positivo)**
   - **Prompt (negativo)** (somente quando fizer sentido no modelo)
   - **Parâmetros sugeridos** (steps/CFG/guidance etc. em linguagem de ComfyUI)

## Decisão: qual modelo usar?

- **Qwen-Image**
  - Melhor quando o usuário quer **texto legível dentro da imagem**, cartazes, “mockups”, infográficos, interfaces, sinais/placas, ou tipografia complexa.
  - Aceita **negative prompt** e costuma responder bem a prompts bem estruturados.
  - Referência: `references/qwenimage.md`.

- **FLUX** (dev/schnell e derivados)
  - Melhor para **realismo forte**, detalhes e boa aderência sem precisar de “prompt hack”.
  - Em geral **não usa negative prompt** e costuma trabalhar com **CFG≈1** (dependendo do workflow). Restrições devem ir no **positivo**.
  - Referência: `references/flux.md`.

- **Z-Image Turbo**
  - Modelo few-step destilado: **não usa negative prompt** (restrições vão no positivo).
  - Vai muito bem com prompts **mais longos e detalhados**, organizados por seções.
  - Referência: `references/zimage_turbo.md`.

## Padrão de saída (formato recomendado)

Entregue no chat exatamente assim:

**Modelo:** <nome>

**Prompt (positivo):**
<texto>

**Prompt (negativo):**
<texto ou “(não usar neste modelo)”>

**Parâmetros sugeridos (ComfyUI):**
- Resolução: WxH
- Steps: N
- CFG / guidance / true_cfg: X
- Sampler/Scheduler: <se aplicável>
- Seed: <se o usuário pedir reprodutibilidade>

## Onde buscar detalhes

- Templates e “receitas” de prompt: `references/templates.md`
- Particularidades por modelo:
  - Qwen-Image: `references/qwenimage.md`
  - FLUX: `references/flux.md`
  - Z-Image Turbo: `references/zimage_turbo.md`

## Script opcional

Se quiser transformar campos estruturados em prompt automaticamente, use:

- `scripts/prompt_builder.py` (gera prompt/negativo a partir de um JSON simples)
