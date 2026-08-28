# ComfyUI Automate & Lab Workspace

Um ecossistema integrado para automação avançada, orquestração por IA e execução de fluxos de trabalho no **ComfyUI**. Este repositório centraliza agentes autônomos, servidores MCP (Model Context Protocol), ferramentas de otimização de prompts e projetos modulares para edição e geração visual de alta fidelidade.

---

## 📂 Estrutura do Repositório

```text
comfyui-lab/
├── 00.personal_sandbox/     # Sandbox para testes e referências experimentais
├── agents/                  # Definições de agentes e papéis (roles) para orquestração
│   └── roles/               # Workflow Architect, Image Edit Operator, Visual QA Reviewer
├── gravity/                 # Scripts de automação de fluxo, relações de produtos e runners
├── mcps/                    # Servidores e especificações MCP (ex: comfy-mcp)
├── projects/                # Projetos ativos e especializados
│   ├── image-edit-studio/   # Inpainting, outpainting, relighting, upscale e troca de materiais
│   ├── super-workflow/      # Pipelines avançados de texturas, bookmatch e composição de produtos
│   └── text-symbol-remover/ # Automação para remoção de textos, marcas d''água e símbolos
├── shared/                  # Schemas, templates de jobs, manifestos e workflows importados
├── skills/                  # Habilidades (skills) de IA para edição e manipulação de imagem
├── tools/                   # Utilitários e ferramentas auxiliares
│   ├── animoxtend/          # Módulos e assets para poses e animações 3D (Blender)
│   ├── comfyui-prompt-composer/ # Motor de composição e montagem de prompts
│   └── prompt-assistent/    # Framework de otimização e avaliação de prompts com guardrails
├── AGENTS.md                # Diretrizes operacionais e regras de execução do laboratório
├── PROJECTS.md              # Índice de projetos e estado de desenvolvimento
└── README.md                # Documentação principal do repositório
```

---

## 🚀 Principais Módulos

### 1. Projetos de Geração e Edição (`projects/`)
- **`image-edit-studio`**: Estúdio completo para edição precisa de imagens, focado em substituição de materiais, controle de iluminação (relighting), inpainting/outpainting e upscale generativo.
- **`super-workflow`**: Automações complexas para produtos em ambientes naturais, alinhamento *bookmatch* de superfícies e pedras nobres, e integração direta via MCP.
- **`text-symbol-remover`**: Pipeline otimizado para detecção e remoção limpa de tipografias, logotipos e elementos indesejados.

### 2. Orquestração Multi-Agente & MCP (`agents/` e `mcps/`)
- **Papéis Especializados**:
  - `workflow-architect`: Responsável pelo design estrutural e validação técnica de grafos do ComfyUI.
  - `image-edit-operator`: Executa pipelines de inferência, garantindo consistência visual.
  - `visual-qa-reviewer`: Realiza controle de qualidade estrito, identificando artefatos ou inconsistências.
- **Model Context Protocol (MCP)**: Integração via `mcps/servers/comfy-mcp` para que agentes e LLMs possam interagir dinamicamente com instâncias ativas do ComfyUI.

### 3. Ferramentas & Assistentes (`tools/`)
- **`prompt-assistent`**: Otimizador inteligente de prompts guiado por especificações rigorosas, validação de esquemas JSON e relatórios de controle de versão.
- **`comfyui-prompt-composer`**: Construtor de prompts estruturados para workflows de texturização e iluminação.
- **`animoxtend`**: Utilitários para rigging, bibliotecas de poses e integração com Blender.

---

## 🔒 Diretrizes Operacionais e de Segurança

Conforme definido em [`AGENTS.md`](./AGENTS.md):
- **Modelos e Pesos**: Nunca duplique ou comite pesos de modelos do ComfyUI. Os workflows devem referenciar os nomes dos modelos localizados nas pastas padrão de modelos do ComfyUI.
- **Isolamento de Credenciais**: Chaves de API, senhas e tokens nunca devem ser comitados. Utilize variáveis de ambiente ou arquivos de configuração de exemplo (`.env.example`, `mcp.example.json`).
- **Reprodutibilidade**: Todos os jobs executados devem registrar modelo, seed, prompt, referências e parâmetros no manifesto correspondente.
- **Imutabilidade de Snapshots**: Workflows em `shared/workflows/imported` devem ser tratados como snapshots de referência imutáveis.

---

## 🛠️ Configuração e Pré-requisitos

1. **Git LFS**: Este repositório utiliza [Git Large File Storage (LFS)](https://git-lfs.github.com/) para rastrear arquivos de design (`.psd`, `.blend`) e mídias pesadas.
   ```bash
   git lfs install
   ```
2. **ComfyUI**: Certifique-se de ter uma instalação do ComfyUI operacional com a API habilitada.
3. **Python 3.10+**: Recomendado para execução dos runners em `gravity/` e servidores MCP.

---

## 📄 Licença e Uso

Este projeto é desenvolvido para uso interno de pesquisa, experimentação e produção com ComfyUI.
