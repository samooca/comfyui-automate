# COMFYUI CODEX MASTER BRIEF

## Contexto e objetivo

Este arquivo é o prompt inicial e a especificação de trabalho para um
projeto de desenvolvimento em torno do ComfyUI Desktop. Leia este
documento antes de alterar qualquer workflow, custom node, extensão de
frontend, script de automação ou integração com agentes.

O objetivo não é criar um workflow descartável. O objetivo é construir
uma base modular, escalável, testável e controlável por agentes para
geração e edição de imagens e, posteriormente, vídeo.

O primeiro workflow real será fornecido separadamente pelo usuário: uma
cópia do workflow FLUX.2 Klein exportado em formato API. Trate esse
workflow como baseline inicial. Não o reconstrua do zero sem
necessidade.

## Ambiente obrigatório

O ComfyUI Desktop do usuário roda em:

`http://localhost:8000`

NUNCA assuma a porta padrão 8188. Toda integração local, MCP,
Browser/CDP, REST, WebSocket, health check ou configuração deve usar a
porta 8000, salvo instrução explícita em contrário.

O ambiente principal é Windows. O Codex terá acesso à pasta do projeto.
Antes de modificar o workflow, inspecione os arquivos reais e descubra
os nodes/modelos efetivamente disponíveis. Não invente nomes de nodes,
IDs, sockets, parâmetros, caminhos ou modelos.

## Objetivo do master workflow

Construir um MASTER WORKFLOW que cresça progressivamente sem se tornar
um graph monolítico e frágil.

O primeiro modelo-base será FLUX.2 Klein. O sistema deverá depois
permitir módulos ou benchmarks com Qwen Image Edit 2511, Z-Image, Krea 2
e outros modelos validados.

Áreas previstas: image edit, inpaint, outpaint, multi-reference,
consistência de material/textura, composição, câmera, LoRA Lab,
Multi-Angle, upscale/finalização, execução por agentes e, depois,
MiniMax H3 e LTX 2.5.

## Caso de uso de material

O caso inicial é visualização premium de materiais da Iven Stone. O
requisito central é preservar a identidade de uma lâmina real durante
transformações grandes de geometria, escala, ambiente e câmera.

Referências conceituais:

`MATERIAL_A` --- fotografia real da lâmina A.

`MATERIAL_B` --- fotografia real da lâmina B/bookmatch.

`BOOKMATCH_AB` --- relação correta A/B.

`ATLAS_ABAB` --- atlas determinístico criado a partir das texturas
reais, por exemplo A-B-A-B.

`COMPOSITION_REF` --- somente composição.

`CAMERA_REF` --- câmera/perspectiva.

`LIGHTING_REF` --- iluminação.

`ART_DIRECTION_REF` --- direção visual.

Normal/height/displacement podem controlar micro-relevo, mas NÃO
substituem a identidade macro dos veios. A identidade deve vir das
imagens reais/atlas de cor. Evite esticar uma única textura sobre uma
cena inteira ou inventar veios quando fidelidade ao produto for
requisito.

## Narrativa visual inicial

Pedreira composta pelo mesmo material do produto. Um grande bloco bruto
se desprende. A câmera orbita. Durante o movimento, a pedreira transita
para um estúdio infinito/cyclorama. O bloco sofre exploded view em
bullet time. Fragmentos se afastam e revelam uma única lâmina acabada. A
câmera percorre perspectivas diferentes e termina frontalmente na
lâmina.

Keyframes: `FRAME_01` pedreira/bloco bruto; `FRAME_02` pico do exploded
view com lâmina central; `FRAME_03` lâmina final frontal em estúdio.

Resolver primeiro os keyframes estáticos. Só depois animar.

## FLUX.2 Klein --- estratégia

Parta do workflow oficial/template ou do workflow API fornecido.
Implemente melhorias incrementalmente.

Arquitetura conceitual:

`BASELINE FLUX.2 KLEIN -> MATERIAL INPUTS -> MULTI REFERENCE -> IDENTITY/REFERENCE STRENGTH -> COMPOSITION -> CAMERA CONTROL -> LORA LAB -> INPAINT/OUTPAINT -> MULTI ANGLE -> SAMPLING -> UPSCALE/FINALIZE -> OUTPUT`

Cada módulo deve ser independente. O workflow deve continuar funcional
quando módulos opcionais estiverem desligados.

## Multi-reference

Prioridade alta. Investigar inicialmente ComfyUI Multi Reference Latent,
ReferenceChain, FLUX.2 Klein Enhancer e PainterKleinImageEdit.

Multi Reference Latent é candidato inicial por oferecer múltiplas
imagens, força independente e caminho programático/API. Para preservação
de identidade, testar Klein Enhancer, Identity Feature Transfer e
máscaras por referência quando aplicável.

Antes de adicionar dependências, verificar versão do ComfyUI, FLUX
4B/9B, API mode, Nodes 2.0, VRAM, licença, manutenção e conflitos.

## IVEN WORKFLOW CONTROLLER

Criar um controlador visual para o master workflow.

Nome provisório: `IVEN WORKFLOW CONTROLLER`.

Controles iniciais: `MULTI REFERENCE`, `CAMERA CONTROL`, `LORA LAB`,
`MULTI ANGLE`, `INPAINT/OUTPAINT` e `UPSCALE`, cada um com ON/OFF.

Evoluir para FLOAT sliders, INT, COMBO, presets, strengths, steps, CFG
quando aplicável, sampler/scheduler, referências ativas e perfis
Speed/Quality.

No frontend do ComfyUI, `mode = 0` é execução normal, `mode = 2` mute e
`mode = 4` bypass. Verifique sempre o prompt/graph realmente enviado ao
backend; esconder visualmente um grupo não é suficiente.

Estude ComfyUI Group Bypasser, comfyui-mute-bypass-by-ID, rgthree Fast
Groups Bypasser/Muter, WorkflowX Configurator e Lenient Switch. Não
copie cegamente. Prefira nomes estáveis de módulos/grupos e prepare a
arquitetura para subgraphs.

## Interface

Preferir ComfyUI V3 no backend e React + TypeScript no frontend
complexo. Usar `@comfyorg/comfyui-frontend-types`, Vite e o template
React oficial. A UI deve ser compacta, legível, coerente com o ComfyUI
atual, compatível com Nodes 2.0 e deixar evidente o estado de cada
módulo.

## API local

Base: `http://localhost:8000`.

Rotas relevantes: `POST /prompt`, `GET /prompt`, `GET /object_info`,
`GET /object_info/{node_class}`, `GET /system_stats`, `GET /models`,
`GET /models/{folder}`, `GET /workflow_templates`, `GET /history`,
`GET /history/{prompt_id}` e `WS /ws`.

Consulte `/object_info` antes de assumir schemas de custom nodes.

## Codex, Browser e MCP

Não criar inicialmente um node próprio chamando OpenAI API. A
arquitetura preferida é:

`CODEX -> COMFYUI SKILLS -> MCP/LIVE GRAPH -> COMFYUI -> MASTER WORKFLOW`

O Codex pode abrir `http://localhost:8000` no navegador integrado. Use
Browser/CDP para interface, console, rede e debugging visual. Use
MCP/live graph para estrutura semântica e manipulação do workflow. Use
ambos quando útil.

Avaliar primeiro `comfyui-mcp-panel`, que já oferece backend
ChatGPT/Codex, `codex login`, live graph, execução, erros, instalação de
custom nodes, undo, screenshot e skills. Validar versões atuais porque
houve bugs recentes de exposição de `panel_*` ao Codex.

Avaliar também `Comfy-Org/comfy-mcp`. Configure explicitamente
`http://127.0.0.1:8000` ou `http://localhost:8000`, nunca 8188.

## Skills para Codex

Prioridade: `jtydhr88/comfyui-custom-node-skills`, incluindo
`comfyui-node-basics`, `inputs`, `outputs`, `datatypes`, `advanced`,
`lifecycle`, `frontend`, `migration` e `packaging`.

Complementares: `create-comfyui-node-skills`, `comfyui-node-authoring`,
skills do `comfyui-mcp` e `ComfyUI-Agent-Toolkit`.

Em conflito, prefira comportamento da instalação real, código oficial
atual e documentação oficial antes de skills/comunidade.

## Subgraphs e módulos futuros

Considerar subgraphs para `MULTI_REFERENCE`, `CAMERA_CONTROL`,
`LORA_LAB`, `MULTI_ANGLE`, `INPAINT_OUTPAINT` e `UPSCALE_FINAL`.

Multi-Angle deverá futuramente gerar aproximadamente seis perspectivas
consistentes a partir de uma imagem, permitindo selecionar vistas e
realimentar Multi-Reference.

LoRA Lab será módulo de benchmark estético, não fonte da identidade do
material. Comparar mesmo seed/prompt/referências com e sem LoRA e medir
veios, bookmatch, geometria, realismo, tempo e VRAM.

## Benchmark de modelos

Depois do baseline, comparar FLUX.2 Klein 9B, Qwen Image Edit 2511,
Z-Image, Krea 2 e candidatos futuros usando referências e objetivos
equivalentes. Medir fidelidade de veios, A/B, bookmatch, geometria,
realismo, composição, tempo, VRAM, estabilidade e automação.

Para Qwen 2511, quando o workflow real chegar, investigar BF16/FP8,
Lightning, steps, resolução, attention, offload, text encoder, caching e
VAE antes de concluir que o modelo é inerentemente lento.

## Vídeo --- fase posterior

Suportar MiniMax H3 e LTX 2.5 depois de estabilizar keyframes.

MiniMax H3 Reference-to-Video pode trabalhar com múltiplas referências.
Estrutura conceitual: first frame, last frame, material A, material
B/bookmatch, art direction, lighting e camera/composition. Avaliar
`ref_image_size=max` quando fidelidade justificar custo. Há custom node
híbrido I2V + reference images.

Para LTX 2.5, avaliar LTX Director para timeline, first/last, múltiplos
keyframes e multi-shot. Não assumir que `@ref`, Ghost Mask/Licon MSR e
MSR prefix frames estão ativos; estavam ocultos/desabilitados na build
pesquisada. Inspecionar o workflow real quando fornecido.

## VRAM e performance

Não confundir nodes desenhados no canvas com modelos/tensors realmente
carregados. Medir execução, cache, modelos, VAEs, text encoders, LoRAs,
ControlNets e upscalers. Bypass/mute pode evitar trabalho, mas deve ser
validado.

Criar benchmarks por módulo: BASELINE; +MULTI_REF; +CAMERA; +LORA;
+MULTI_ANGLE; +UPSCALE.

## Testes e versionamento

Usar Git desde o primeiro passo. Nunca destruir o baseline.

Frontend: TypeScript typecheck, unit tests, Playwright/E2E quando
viável, browser integrado, console limpo e Nodes 2.0.

Backend: import, schema, validação, execução, lazy evaluation quando
usada e API workflow validation.

Integração: workflow abre; Controller encontra grupos; toggles
persistem; bypass funciona; API export permanece válido; execução
headless não depende de estado invisível; undo e subgraphs funcionam.

Estrutura sugerida: `workflows/baseline`, `workflows/dev`,
`workflows/api`, `workflows/templates`, `references/materials`,
`references/bookmatch`, `references/composition`, `references/camera`,
`references/lighting`, `references/art_direction`, `masks`,
`outputs/keyframes`, `outputs/tests`, `outputs/video`, `custom_nodes`,
`docs`, `tests`.

## Ordem de implementação

Após receber o workflow FLUX.2 Klein API: preserve baseline; inspecione
JSON; consulte instalação real; valide execução em localhost:8000;
configure skills/MCP/browser; crie esqueleto do Controller; implemente
um toggle sobre grupo de teste; valide persistência/bypass/API; expanda
para grupos; implemente Multi-Reference; strengths; teste material;
depois Camera; LoRA Lab; Multi-Angle; Inpaint/Outpaint; Upscale; por
último vídeo.

Primeira milestone: baseline intacto; cópia dev funcional; Codex
consulta instalação; porta 8000 respeitada; Controller funcional; ao
menos dois grupos ON/OFF; estado visível; reload reproduzível; API
válida; testes/documentação; rollback Git; módulos opcionais não
executam por engano.

# FONTES E REFERÊNCIAS

## ComfyUI oficial

https://docs.comfy.org/custom-nodes/overview Arquitetura de custom
nodes, client/server e API mode.

https://docs.comfy.org/custom-nodes/walkthrough Tutorial oficial de
custom nodes/extensões.

https://docs.comfy.org/custom-nodes/v3_migration API V3 e migração.

https://docs.comfy.org/custom-nodes/js/javascript_overview Extensões
JavaScript e WEB_DIRECTORY.

https://docs.comfy.org/custom-nodes/js/javascript_objects_and_hijacking
Objetos, widgets e modos normal/mute/bypass.

https://docs.comfy.org/custom-nodes/js/subgraphs Subgraphs em extensões.

https://docs.comfy.org/custom-nodes/subgraph_blueprints Blueprints
reutilizáveis.

https://docs.comfy.org/development/overview Visão geral para
desenvolvedores.

https://docs.comfy.org/development/comfyui-server/comms_routes Rotas do
servidor/API.

https://docs.comfy.org/development/comfyui-server/comms_overview
Comunicação client/server.

https://docs.comfy.org/development/comfyui-server/execution_model_inversion_guide
Modelo de execução/lazy evaluation.

https://docs.comfy.org/interface/nodes-2 Nodes 2.0.

https://docs.comfy.org/troubleshooting/custom-node-issues
Troubleshooting de custom nodes.

https://docs.comfy.org/installation/install_custom_node Instalação de
custom nodes.

https://docs.comfy.org/interface/features/node-docs Documentação
integrada dos nodes.

https://docs.comfy.org/custom-nodes/help_page Documentação rica para
custom nodes.

## FLUX.2 Klein

https://docs.comfy.org/tutorials/flux/flux-2-klein Guia oficial FLUX.2
Klein 4B/9B, Base/Distilled e image edit.

https://github.com/lynclee/comfyui_multi_referencelatent Multi Reference
Latent com strengths e API path.

https://github.com/remingtonspaz/ComfyUI-ReferenceChain ReferenceChain
para múltiplas referências.

https://github.com/capitan01R/ComfyUI-Flux2Klein-Enhancer Conditioning,
identity transfer, reference latent e máscaras.

https://github.com/donpinkus/comfyui-flux2klein-enhancer Outra
referência do Klein Enhancer pesquisada.

https://github.com/ethanfel/Comfyui-PainterKleinImageEdit Klein edit com
referências dinâmicas e inpainting.

## Qwen

https://docs.comfy.org/tutorials/image/qwen/qwen-image-edit Qwen Image
Edit oficial.

https://docs.comfy.org/tutorials/image/qwen/qwen-image-edit-2511 Qwen
Image Edit 2511 oficial.

https://github.com/axiomgraph/ComfyUIWorkflow Coleção comunitária com
workflows Qwen.

https://github.com/iPentec/ComfyUI-Workflows/blob/master/Qwen-Image/simple-edit-2511.json
Exemplo Qwen 2511 pesquisado.

## Krea

https://blog.comfy.org/p/krea-2-open-source-models-are-now Krea 2
RAW/Turbo local.

https://blog.comfy.org/p/krea-2-image-is-now-available-via Krea 2
Partner Node/style/moodboard.

## MiniMax H3

https://github.com/Comfy-Org/ComfyUI/blob/master/comfy_api_nodes/nodes_minimax.py
Implementação oficial pesquisada.

https://github.com/Deno2026/comfyui-deno-custom-nodes/blob/main/docs/workflows/minimax-h3-multi-reference.json
Workflow H3 multi-reference.

https://github.com/Deno2026/comfyui-deno-custom-nodes/blob/main/deno_minimax_h3_reference.py
Loader/wrapper H3.

https://github.com/BigStationW/ComfyUi-MiniMax-H3-Image-And-Reference-To-Video
I2V + reference images.

https://huggingface.co/Comfy-Org/MiniMax-H3 Pesos MiniMax H3.

## LTX 2.5

https://github.com/CGlide/LTX-2.5-Director LTX Director.

https://github.com/CGlide/LTX-2.5-Director/blob/main/Readme.md Estado de
features na build 2.5.

## Skills

https://github.com/jtydhr88/comfyui-custom-node-skills Nove skills para
ComfyUI, Codex e Claude Code.

https://github.com/jtydhr88/comfyui-custom-node-skills/blob/master/plugins/comfyui-custom-nodes/skills/comfyui-node-basics/SKILL.md
Fundamentos V3.

https://github.com/jtydhr88/comfyui-custom-node-skills/blob/master/plugins/comfyui-custom-nodes/skills/comfyui-node-inputs/SKILL.md
Inputs/widgets.

https://github.com/jtydhr88/comfyui-custom-node-skills/blob/master/plugins/comfyui-custom-nodes/skills/comfyui-node-frontend/SKILL.md
Frontend/extensions.

https://github.com/jtydhr88/comfyui-custom-node-skills/blob/master/plugins/comfyui-custom-nodes/skills/comfyui-node-datatypes/SKILL.md
Data types.

https://github.com/melonask/create-comfyui-node-skills Skill alternativa
para custom nodes modernos.

https://github.com/laurigates/claude-plugins/blob/main/comfyui-plugin/skills/comfyui-node-authoring/SKILL.md
Authoring frontend/backend.

https://github.com/Zambav/ComfyUI-Agent-Toolkit/blob/main/SKILL.md Skill
portátil de workflow/API.

https://github.com/artokun/comfyui-mcp/blob/main/plugin/skills/comfyui-node-registry/SKILL.md
Skill de registry/publicação.

## Frontend/testes

https://github.com/Comfy-Org/ComfyUI-React-Extension-Template Template
oficial React/TypeScript.

https://github.com/PBandDev/comfyui-custom-node-template Template
TypeScript/Vite/Python com E2E.

## Controller/bypass

https://github.com/jeremytenjo/ComfyUI-Group-Bypasser Bypass por nome de
grupo.

https://github.com/pixelpainter/comfyui-mute-bypass-by-ID Mute/bypass
por ID/nome e Stacker.

https://github.com/id-fa/ComfyUI-Lenient-Switch Switch e bypass de
grupos.

https://github.com/rgthree/rgthree-comfy Fast Groups Bypasser/Muter.

https://github.com/haroonaslam/WorkflowX-Configurator Presets e
configuração coordenada.

https://github.com/Comfy-Org/ComfyUI_frontend/issues/1509 Discussão de
bypass controlado por node.

## MCP/agentes

https://github.com/Comfy-Org/comfy-mcp MCP oficial/local-first.

https://github.com/Comfy-Org/comfy-mcp/blob/main/AGENTS.md Regras do MCP
oficial para agentes.

https://github.com/artokun/comfyui-mcp Control plane comunitário
avançado.

https://github.com/artokun/comfyui-mcp-panel Agent Panel com
ChatGPT/Codex.

https://github.com/artokun/comfyui-mcp/blob/main/docs/design/agent-backend-injection.md
Backend Codex/ChatGPT e autenticação.

https://github.com/artokun/comfyui-mcp-panel/issues/291 Issue histórica
de panel tools no Codex.

https://github.com/artokun/comfyui-mcp-panel/issues/296 Issue histórica
de path/live graph em Windows.

https://github.com/artokun/comfyui-mcp/issues/1353 Issue de descoberta
deferred de panel tools.

https://github.com/yutianxiao6/comfyui-mcp MCP universal + Agent Skill.

https://github.com/ConstantineB6/Comfy-Pilot Projeto comunitário de
edição live por agente.

## OpenAI/Codex

https://help.openai.com/pt-br/articles/11369540-usando-o-codex-com-seu-plano-do-chatgpt
Codex no plano ChatGPT e limites.

https://help.openai.com/en/articles/20001277-using-the-built-in-browser-in-the-chatgpt-desktop-app
Browser integrado para páginas e rotas locais.

## Reddit/comunidade

https://www.reddit.com/r/comfyui/comments/1qw3749/development_environment_for_custom_nodes/
Ambiente de desenvolvimento de custom nodes.

https://www.reddit.com/r/comfyui/comments/1sz3s0l/i_made_a_comfyui_custom_node_for_toggling_groups/
Group Bypasser.

https://www.reddit.com/r/comfyui/comments/1tenopx/i_released_workflowxconfigurator_one_shot/
WorkflowX Configurator.

https://www.reddit.com/r/comfyui/comments/1texin1/update_workflowxconfigurator_a_comfyui_custom/
Atualização WorkflowX.

https://www.reddit.com/r/comfyui/comments/1cnjlow/ Bypass de grupo por
botão.

https://www.reddit.com/r/comfyui/comments/18eltcy/ rgthree Fast Groups.

https://www.reddit.com/r/comfyui/comments/1fdcuo0/ Pós-processamento
condicional.

https://www.reddit.com/r/comfyui/comments/1vlq16u/comfy_mcp_now_works_with_your_local_comfyui_try/
MCP com ComfyUI local.

https://www.reddit.com/r/comfyui/comments/1vrx54r/comfyui_official_local_mcp/
MCP local e agentes.

https://www.reddit.com/r/comfyui/comments/1uj2tz7/drive_your_worflows_with_ai_directly_inside_of/
Painel de agente dentro do ComfyUI.

https://www.reddit.com/r/comfyui/comments/1r6cc8b/claude_code_can_now_see_and_edit_your_comfyui/
Edição live via MCP.

https://www.reddit.com/r/comfyui/comments/1uiwukh/comfyui_now_has_mcp_support_game_changer/
MCP versus JSON/API.

https://www.reddit.com/r/comfyui/comments/1vk6h7t/claude_can_create_workflows/
Templates oficiais + modificação por agentes.

https://www.reddit.com/r/comfyui/comments/1uyakr4/gpt_56_good_with_workflows_finally/
Relato recente sobre GPT e workflows ComfyUI.

https://www.reddit.com/r/comfyui/comments/1rywpx1/oc_i_built_comfyswap_a_tool_cli_to_easily_let_ai/
Comfy-swap e parâmetros simplificados para agentes.

## Regra final

Evolua experimentalmente. Não implemente tudo no primeiro ciclo.

Após receber o workflow FLUX.2 Klein API, primeiro entenda e execute o
baseline em `localhost:8000`. Depois estabeleça integração confiável com
skills/MCP/browser. Depois crie a menor versão funcional do Controller.
Depois Multi-Reference. Cada feature posterior só entra após teste e
versionamento.

Em caso de conflito, priorize: instalação real/schema retornado pelo
ComfyUI; código-fonte oficial atual; documentação oficial; implementação
do custom node específico; skill; comunidade.
