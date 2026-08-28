# Templates de prompt (prontos para colar)

Use estes templates para montar o prompt. A ideia é **sempre manter hierarquia**: assunto → contexto → estilo → câmera/composição → iluminação → detalhes → texto na imagem (se houver) → restrições.

## Template universal (base)

Preencha e depois corte o que não for relevante.

**[ASSUNTO + AÇÃO]**
- Quem/o quê: …
- Ação/estado: …

**[CENÁRIO]**
- Local: …
- Época/estação: …
- Hora do dia/clima: …

**[COMPOSIÇÃO / CÂMERA]**
- Enquadramento: close-up / meio-corpo / corpo inteiro / wide / aerial
- Perspectiva: eye-level / low angle / high angle
- Lente: 24mm / 35mm / 50mm / 85mm (se foto)
- Profundidade: shallow DOF / deep focus

**[ESTILO]**
- Fotografia editorial / cinematic still / anime / 3D render / watercolor / oil painting / minimal vector / poster

**[ILUMINAÇÃO + COR]**
- Soft light / golden hour / studio lighting / rim light / neon
- Paleta: muted / vibrant / monochrome + cores

**[DETALHES E QUALIDADE]**
- Materiais/texturas: …
- Nível de detalhe: high detail / ultra realistic / clean lines

**[TEXTO NA IMAGEM]** (se necessário)
- Texto exato: "..."
- Idioma: …
- Posição: top / center / bottom / left aligned
- Tipografia: sans-serif / serif / art deco / handwritten
- Regras: sharp text edges, readable, correct spelling

**[RESTRIÇÕES]**
- Sem marca d’água, sem logos, sem textos extras, sem distorções

---

## Qwen-Image (prompt + negative)

**Prompt (positivo) – fórmula curta**

"[assunto], [estilo], [cenário], [composição], [iluminação], [detalhes], [texto na imagem se houver]"

**Negative (exemplos comuns)**

"low resolution, blurry, deformed hands, extra fingers, distorted text, watermark, logo, oversaturated, plastic skin"

Dica: quando houver **texto dentro da imagem**, sempre diga:
- *texto exato*
- *onde fica*
- *tamanho relativo*
- *tipo de fonte*
- *“sharp text edges / readable / correct spelling”*

---

## FLUX (somente positivo)

Em FLUX, trate o prompt como uma direção clara. **Evite confiar em negative prompt**.

**Prompt (positivo) – fórmula**

"A [tipo de imagem] of [assunto] ... [cenário]. [câmera/composição]. [iluminação]. [materiais/texturas]. Crisp details. No watermark."

Se precisar remover algo, escreva no positivo como restrição:
- “without text, without watermark, clean background, no logo”

---

## Z-Image Turbo (somente positivo, mais detalhado)

Z-Image Turbo costuma responder melhor a prompts **mais longos e estruturados**.

**Prompt (positivo) – estrutura recomendada**

1) Subject: …

2) Environment: …

3) Composition & camera: …

4) Lighting & color: …

5) Materials & texture: …

6) Constraints: … (sem watermark, sem logos, sem texto extra, sharp focus)

Observação: prefira 3–5 conceitos fortes. Evite contradições.
