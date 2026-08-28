# WebChicken GroupManager V1

Custom node local do projeto para ativar e desativar grupos visuais no ComfyUI.

## Descoberta de grupos

O botão `ATUALIZAR GRUPOS` examina todos os grupos visuais do workflow. Grupos
novos recebem automaticamente um controle liga/desliga e começam ativos. Os
estados ficam salvos nas propriedades do controlador. A versão v2 utiliza um
painel DOM compatível com a renderização Nodes 2.0 do ComfyUI.

Os seguintes grupos possuem controles fixos por compatibilidade:

- `MULTI REFERENCE`
- `CAMERA CONTROL`
- `LORA LAB`
- `MULTI ANGLE`
- `INPAINT OUTPAINT`
- `UPSCALE`

Os nomes são comparados sem diferença entre maiúsculas/minúsculas, acentos e
separadores. Qualquer outro nome é carregado como `GRUPO • <nome>` ao pressionar
`ATUALIZAR GRUPOS`. Grupos removidos ou renomeados são reconciliados na próxima
atualização.

## Comportamento

- Todos os controles começam em `ATIVO`, evitando alterações acidentais ao
  inserir o node.
- Ao desativar um grupo, seus nodes recebem o modo LiteGraph `NEVER` (mute).
- Ao reativar, cada node recupera o modo que possuía antes da desativação.
- O próprio controlador nunca é desativado, mesmo se estiver dentro de um grupo
  gerenciado.
- O campo `status` informa quantos grupos foram carregados e quantos nodes foram
  alterados.
- O workflow em formato API não contém grupos visuais; por isso a lógica reside
  em `web/webchicken_groupmanager_v1.js` e atua no workflow visual aberto.

## Instalação

O diretório `webchicken-groupmanager-v1` deve ser exposto à instalação ativa do ComfyUI como um
custom-node e o ComfyUI precisa ser reiniciado para registrar o backend e o
frontend. Não copie pesos de modelos e não altere os caminhos atuais dos modelos.

## Verificação local

```powershell
py -m unittest discover -s "tests" -v
node --check "web\webchicken_groupmanager_v1.js"
```
