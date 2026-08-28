# FLUX (ComfyUI) — notas práticas de prompting

## O que funciona melhor

- Prompts em linguagem natural (não precisa “keyword soup”)
- Direções claras sobre:
  - sujeito
  - ambiente
  - câmera/composição
  - iluminação
  - materiais/textura

## Negative prompt

Em muitos workflows de FLUX, **não se usa negative prompt** (ou ele tem pouco efeito em poucos steps / CFG baixo). Prefira colocar as restrições dentro do **positivo**:

- “clean background, no text, no watermark, no logo, no extra objects”

## Parâmetros (heurísticas comuns)

- Em modelos destilados, é comum:
  - **CFG ~ 1**
  - steps moderados no *dev* (ex.: 20–30)
  - poucos steps no *schnell* (ex.: 4)

> Ajuste conforme o seu workflow de ComfyUI (sampler/scheduler e nós variam por template).

## Armadilhas conhecidas

- Instruções contraditórias (ex.: “photorealistic oil painting”) pioram aderência.
- Se o fundo precisa ser limpo, prefira: “studio backdrop, seamless paper background” em vez de “white background” (dependendo do comportamento do seu modelo/workflow).

## Fonte de apoio

- Guia geral com dicas de prompting/CFG para FLUX: https://andreaskuhr.com/en/flux-ai-guide.html
