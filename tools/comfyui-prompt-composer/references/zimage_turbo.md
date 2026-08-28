# Z-Image Turbo (ComfyUI) — notas práticas de prompting

## Regra #1: sem negative prompt

Z-Image Turbo é um modelo few-step destilado e **não usa classifier-free guidance da forma tradicional**, então **negative prompt não é suportado**.

Coloque tudo no **prompt positivo**, incluindo restrições:
- “no watermark, no logo, no extra text, sharp focus, crisp details”

## Regra #2: prompts longos e estruturados

Ele tende a funcionar melhor com prompts **mais detalhados** e organizados por seções (Subject / Environment / Composition / Lighting / Texture / Constraints).

## Comprimento / truncamento

Prompts extremamente longos podem ser truncados dependendo do pipeline/workflow. Se notar “perda” de instruções, reduza e priorize.

## Dicas práticas

- Seja específico (idade, roupa, material, clima, hora do dia)
- Controle o enquadramento (“wide shot”, “close-up”, “eye-level”)
- Evite contradições e excesso de conceitos

## Fonte principal

- Tutorial ComfyUI (Z-Image Turbo): https://docs.comfy.org/tutorials/image/z-image/z-image-turbo
- Discussão oficial (negative prompt e prompting): https://huggingface.co/Tongyi-MAI/Z-Image-Turbo/discussions/8
