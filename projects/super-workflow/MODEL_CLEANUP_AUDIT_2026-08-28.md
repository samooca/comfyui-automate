# Auditoria de modelos ComfyUI sem referência recente

Data: 2026-08-28  
Janela auditada: 2026-07-29 a 2026-08-28  
Operação realizada: somente leitura; nenhum modelo foi movido ou apagado.

## Resultado

- 3 diretórios físicos de modelos auditados.
- 212 arquivos de peso reconhecidos (`.safetensors`, `.ckpt`, `.pt`, `.pth`, `.bin`, `.onnx`, `.gguf`).
- 119 fontes recentes de workflow/execução cruzadas.
- 68 arquivos referenciados, totalizando 413,90 GiB.
- 144 arquivos sem referência encontrada, totalizando 606,58 GiB.

Por diretório:

| Diretório | Candidatos | Espaço potencial |
|---|---:|---:|
| `C:\Users\samoo\ComfyUI-Shared\models` | 57 | 309,98 GiB |
| `C:\Users\samoo\Documentos\ComfyUI_main\models` | 86 | 296,25 GiB |
| `C:\Users\samoo\ComfyUI-Installs\ComfyUI\ComfyUI\models` | 1 | 0,35 GiB |

## Escopo cruzado

- `C:\Users\samoo\Documentos\ComfyUI_main\user\default\workflows`
- `C:\IA-LAB\comfyui-lab`
- `C:\IA-LAB\projects\insta-agentes-codex-final`
- `C:\IA-LAB\projects\ivenstone-content-automation-v2`
- Histórico da API em `http://127.0.0.1:8000/history` (respondeu, mas estava vazio).

Foram considerados arquivos recentes de workflow, jobs, runs, resultados, manifests de execução e runners ComfyUI. A referência foi resolvida pelo nome exato do peso; modelos com shards genéricos (`model-*`, `pytorch_model*`) também foram protegidos quando o diretório-pacote apareceu no workflow.

## Interpretação segura

“Sem referência” significa apenas que o arquivo não apareceu nas fontes auditadas da janela. Não prova que o modelo nunca será usado, que não pertence a um workflow antigo, nem que não é carregado dinamicamente por um custom node. Antes de excluir, feche o ComfyUI e revise especialmente modelos baixados recentemente, pacotes com vários shards e dependências de vídeo/3D/áudio.

A lista completa está em [model_cleanup_candidates_2026-08-28.csv](./model_cleanup_candidates_2026-08-28.csv). Os arquivos estão ordenados do maior para o menor.

## Principais candidatos por espaço

| GiB | Arquivo |
|---:|---|
| 38,055 | `FireRed-Image-Edit-1.1-transformer.safetensors` |
| 27,144 | `ltx-2.3-22b-dev-fp8.safetensors` |
| 20,027 | `ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors` |
| 19,530 | `minimax_h3_ref2va_pruned_int8_convrot.safetensors` |
| 19,530 | `minimax_h3_fl2va_pruned_int8_convrot.safetensors` |
| 19,028 | `qwen_image_edit_fp8_e4m3fn.safetensors` |
| 19,028 | `qwen_image_fp8_e4m3fn.safetensors` |
| 15,510 | `hunyuanvideo1.5_720p_i2v_fp16.safetensors` |
| 14,964 | `ernie-image-turbo.safetensors` |
| 14,610 | `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` |

## Modelos importantes que aparecem nos workflows recentes

Não excluir com base nesta auditoria: Qwen Image Edit 2511 INT8/BF16/FP8 Mixed, Qwen Image 2512, Qwen Image Edit 2509, Qwen VAE, Qwen 2.5 VL 7B, FLUX.2 Klein 4B/9B usados, FLUX Kontext, FLUX Fill GGUF, FLUX Dev, Krea2, Z-Image, Juggernaut XL Inpaint, UltraSharp/UltraSharpV2 e respectivas dependências referenciadas.
