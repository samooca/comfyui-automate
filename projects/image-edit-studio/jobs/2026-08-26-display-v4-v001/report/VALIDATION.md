# Execution validation

Date: 2026-08-26

## Confirmed runtime

- API: `http://127.0.0.1:8000`
- Runtime-reported ComfyUI: `0.33.0`
- Desktop-displayed ComfyUI: `0.34.0`
- Python: `3.12.11`
- PyTorch: `2.8.0+cu129`
- GPU: NVIDIA GeForce RTX 4090

## Deterministic composition

- Status: success
- Prompt ID: `d2e0d92c-4ba2-417f-acfa-b1eae7fc0b0b`
- Workflow: `workflows/display-composite-api.json`
- Final image: `output/final/display-composite_00001_.png`
- Before/after comparison: `output/comparisons/before-after.png`
- PNG metadata confirmed: `workflow`, `prompt`, and job ID are embedded.
- The operational mask was accepted through `LoadImageMask` using the red channel.
- No diffusion model or custom node was needed for the final pixel composition.

## Qwen-VL fallback

- Status: success
- Prompt ID: `e0024486-3a77-4f5e-a8d5-2a0eeb72d4c2`
- Workflow: `workflows/qwen-vl-header-analysis-api.json`
- Model: `Qwen3-VL-2B-Instruct`, 4-bit mode
- Purpose: generate an explicit geometry-based edit prompt when a downstream editor cannot consume the mask.
- The validated corners are TL=(235,114), TR=(576,78), BL=(316,407), BR=(635,320).
- Saved prompt: `output/final/qwen-header-analysis_00002.txt`

## Human visual review

The geometry and mask are technically correct. The source artwork is landscape while the display header is closer to portrait/square perspective, so the exact full-artwork mapping compresses its horizontal layout. This is preserved as the deterministic exact result and should be visually approved before creating crop, letterbox, or redesign variants.
