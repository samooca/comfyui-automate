#!/usr/bin/env python3
"""Gerador simples de prompt para ComfyUI.

Uso:
  python scripts/prompt_builder.py --model qwen --in prompt.json

Formato do JSON (campos opcionais):
{
  "subject": "...",
  "action": "...",
  "environment": "...",
  "style": "...",
  "composition": "...",
  "lighting": "...",
  "details": "...",
  "image_text": {"text": "...", "language": "pt", "position": "top", "font": "sans-serif"},
  "constraints": ["no watermark", "no logo"],
  "negative": ["blurry", "low quality"]
}

Observações:
- Para FLUX e Z-Image Turbo, o script NÃO gera negative prompt por padrão.
- Para Qwen-Image, o script pode gerar negative prompt se fornecido.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def _join(parts: list[str]) -> str:
    parts = [p.strip() for p in parts if p and p.strip()]
    return ", ".join(parts)


def build_positive(data: dict) -> str:
    subject = _join([data.get("subject", ""), data.get("action", "")]).strip(", ")

    blocks: list[str] = []
    if subject:
        blocks.append(subject)

    for k in ["environment", "style", "composition", "lighting", "details"]:
        if data.get(k):
            blocks.append(str(data[k]).strip())

    image_text = data.get("image_text")
    if isinstance(image_text, dict) and image_text.get("text"):
        t = image_text.get("text")
        lang = image_text.get("language")
        pos = image_text.get("position")
        font = image_text.get("font")
        txt_bits = [f'text: "{t}"']
        if lang:
            txt_bits.append(f"language: {lang}")
        if pos:
            txt_bits.append(f"position: {pos}")
        if font:
            txt_bits.append(f"font: {font}")
        txt_bits.append("readable, sharp text edges, correct spelling")
        blocks.append(_join(txt_bits))

    constraints = data.get("constraints")
    if isinstance(constraints, list) and constraints:
        blocks.append(_join([str(x) for x in constraints]))

    return _join(blocks)


def build_negative(data: dict) -> str:
    neg = data.get("negative")
    if isinstance(neg, list):
        return _join([str(x) for x in neg])
    if isinstance(neg, str):
        return neg.strip()
    return ""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=["qwen", "flux", "zimage"], help="Modelo-alvo")
    ap.add_argument("--in", dest="in_path", required=True, help="Caminho para JSON de entrada")
    args = ap.parse_args()

    data = json.loads(Path(args.in_path).read_text(encoding="utf-8"))

    positive = build_positive(data)
    negative = build_negative(data)

    print(f"Modelo: {args.model}")
    print("\nPrompt (positivo):")
    print(positive)

    if args.model == "qwen" and negative:
        print("\nPrompt (negativo):")
        print(negative)
    else:
        print("\nPrompt (negativo):")
        print("(não usar neste modelo)" if args.model in {"flux", "zimage"} else "")


if __name__ == "__main__":
    main()
