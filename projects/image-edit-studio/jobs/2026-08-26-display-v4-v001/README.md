# Display V4 — primeira execução

Este job insere `artwork-v4.png` no painel superior de `display-base.png` por composição determinística. Nenhum modelo generativo é usado nesta etapa, preservando texto, logotipo e QR code da arte.

## Arquivos

- `input/display-base.png`: imagem base.
- `references/artwork-v4.png`: arte que será projetada.
- `masks/display-panel-mask.png`: máscara operacional.
- `references/placement-guide.png`: guia visual; não entra na composição.
- `working/display-artwork-warped.png`: arte RGBA preparada pelo FFmpeg.
- `workflows/display-composite-ui.json`: workflow para abrir e corrigir manualmente.
- `workflows/display-composite-api.json`: workflow para a API.

## Execução

Na raiz de `image-edit-studio`:

```powershell
python .\automation\run\run_display_composite.py --job 2026-08-26-display-v4-v001 --prepare-only
python .\automation\run\run_display_composite.py --job 2026-08-26-display-v4-v001 --execute
```

O segundo comando exige que o ComfyUI esteja acessível em `http://127.0.0.1:8000`. Use `--base-url` para outro endereço.

O fallback descritivo Qwen-VL pode ser reexecutado com:

```powershell
python .\automation\run\run_qwen_header_analysis.py --job 2026-08-26-display-v4-v001 --base-url http://127.0.0.1:8000
```

Após uma execução, abra `workflows/display-composite-ui.json` no ComfyUI ou arraste o PNG salvo pelo workflow para a interface. O runner envia o workflow UI dentro dos metadados PNG.
