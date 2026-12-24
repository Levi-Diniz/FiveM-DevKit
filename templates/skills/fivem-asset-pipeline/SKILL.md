---
name: fivem-asset-pipeline
description: Pipeline for custom GTA V / FiveM 3D assets (props, static meshes, MLO interiors, collisions, maps, ped clothing and backpacks) using Blender with the Sollumz addon and CodeWalker, ending in a streamable resource (stream/ folder, fxmanifest, _manifest.ymf). Use when the user wants to create or model a 3D item, clothing piece or accessory (roupa, mochila, colete, capacete, acessório, fita, alça, fivela, modelo 3D a partir de imagem, addon clothing, ped component, drawable), or mentions Sollumz, Blender, CodeWalker, YDR, YDD, YFT, YBN, YTYP, YMAP, YTD, MLO, custom props or maps, streaming assets, or an asset that is invisible, black, without collision or not loading in game.
---

# Pipeline de assets FiveM (Blender + Sollumz)

## Comece aqui
Leia **só** o arquivo do caso. Os scripts em `scripts/` já resolvem o fluxo: execute-os, não os reescreva nem os leia inteiros (o cabeçalho de cada um documenta o uso).

| Tarefa | Leia |
|---|---|
| Criar roupa, mochila, colete ou outro componente de ped | [references/ped-clothing.md](references/ped-clothing.md) |
| Modelar no Blender, a partir de imagem ou não; mostrar ao vivo; conferir geometria | [references/blender.md](references/blender.md) |
| Fita, alça, fivela, argola, trava, regulador, engate | [references/fitas-e-ferragens.md](references/fitas-e-ferragens.md) |
| Orçamento por referência vanilla (vértices de GPU, LOD, textura, peso, colisão) e direção de arte: **leia antes de criar qualquer item** | [references/optimization.md](references/optimization.md) |
| Algo falhou, ficou invisível ou estranho | [references/gotchas.md](references/gotchas.md) |
| Prop estático, colisão, mapa, MLO | este arquivo, abaixo |
| Animação própria (`.ycd`) | skill `fivem-custom-animation` |

Caminhos de Blender, CodeWalker e GTA V são da máquina: procure em `brain-*/project/stack.md` do projeto antes de perguntar; ao descobrir um novo, grave lá.

Base: documentação oficial do Sollumz (docs.sollumz.org, versão 2.9). Itens marcados **(convenção FiveM)** não estão na doc do Sollumz e vêm da prática de streaming no FiveM; confirme na versão do servidor.

## Ferramentas
- Blender 4.0+ (4.2+ instala o Sollumz como extension via repo.sollumz.org; versões antigas usam o zip das releases do GitHub).
- CodeWalker (versão mais recente): converte XML em binário, monta YMAP/_manifest.ymf.
- Mantenha o Sollumz atualizado: a maioria dos erros de import/export vem de versão antiga.
- Python fora do Blender: `pip install pillow numpy` (`textures.py`, `dds.py`, `medir_referencia.py`).

## Tipos de arquivo

| Ext | O que é | Observação |
|---|---|---|
| `.ydr` | drawable (modelo) | prop estático |
| `.ydd` | dicionário de drawables | roupas, vários modelos |
| `.yft` | fragment | veículos, props com física/quebra |
| `.ybn` | colisão | `BoundComposite > BoundGeometryBVH > BoundPolyMesh/Box` |
| `.ytyp` | definição de arquétipos | Base, Time, MLO |
| `.ymap` | posicionamento de entidades | containers, car generators, grass, occluders |
| `.ytd` | dicionário de texturas | HD usa sufixo `+hi` |
| `.ycd` | animações | skill `fivem-custom-animation` (o Sollumz 2.9.1 exporta `.ycd.xml`, mas a rotação animada sai errada no jogo) |

## Fluxo de um prop estático

1. **Modelar** e aplicar transformações. Nomes de UV map e color attribute devem seguir o padrão do Sollumz, senão o modelo fica invisível ou com aviso.
2. **Converter:** Sollumz Tools > Drawable > Create Drawable Objects > Convert to Drawable.
3. **LODs:** Mesh Properties > Sollumz LODs (High, Medium, Low, Very Low; "Very High" só para YFT de veículo). LOD Tools > Decimate Step gera LOD automático. Atalho Shift+V abre o pie menu. LODs são obrigatórios, com as LOD distances preenchidas (o padrão 9998 nunca troca): regras em [optimization.md](references/optimization.md): Med ≈ 50% e Low ≈ 20%, sem decimate cego em peça fina.
4. **Material:** Shader Tools > Create Shader Material. Escolha o shader pela necessidade (`normal_spec`, alpha...). Slots: `DiffuseSampler`, `BumpSampler` (color space **Non-Color**), `SpecSampler`. Só Principled BSDF é suportado na conversão.
5. **Texturas:** `.dds` (PNG/BMP não funcionam), **potência de 2**, com mipmaps, DXT1 sem alpha, DXT5 com alpha. Diffuse até 1024, Normal e Specular 512; nunca 2K ou 4K no arquivo final (o bake pode ser 2048). Use "Set all Materials Embedded" para embutir no ydr e evitar ytd separado.
6. **Vertex paint:** sem ele o prop fica preto ou brilhando. Verde para interior (MLO), vermelho para exterior.
7. **Colisão:** use uma malha própria (box ou convex hull, menos de 50 tris), nunca a visual. Crie BoundComposite/BoundGeometryBVH e aplique o Flag Preset **"General (default)"** no BoundGeometryBVH; sem isso a colisão não funciona. Em ybn separado, o poly mesh precisa estar em coordenadas de mundo.
8. **Exportar:** `bpy.ops.sollumz.export_assets`. O Sollumz 2.9 grava binário (NATIVE) direto, além de CWXML; escolha a geração (GEN8 = legacy, GEN9 = enhanced). Versões antigas só geram XML. Opções úteis: "Export with ytyp", "Limit to Selected". Objetos precisam estar **visíveis**.
9. **CodeWalker:** converter o que saiu só em XML, montar o YMAP, gerar `_manifest.ymf`.
10. **Resource:** colocar os arquivos na pasta `stream/`.

## Resource FiveM (convenção FiveM)

```
meu-resource/
  fxmanifest.lua
  stream/
    prop_x.ydr  prop_x.ytyp  prop_x.ybn  meu_mapa.ymap  _manifest.ymf
```

```lua
fx_version 'cerulean'
game 'gta5'
this_is_a_map 'yes'   -- necessário para ymap/ytyp serem carregados
```

Se o prop não carregar com `this_is_a_map`, declare o ytyp com `data_file 'DLC_ITYP_REQUEST' 'stream/arquivo.ytyp'`. Texturas HD declaram-se no `_manifest.ymf` (`HDTxdBindingArray`, `assetType` AT_DRB/AT_FRG/AT_TXD).

## Mapas (YMAP)
- Cada container do Sollumz vira um YMAP; itens fora de container são ignorados com aviso.
- Partitioning divide automaticamente em `strm`, `long`, `critical`, `milo`, `grass`; conjuntos grandes viram chunks numerados.
- Mapas "scripted" não carregam sozinhos.

## MLO / interiores
- Selecione os itens e exporte pela ferramenta do Sollumz; converta o XML (RPF Explorer/CodeWalker).
- Garanta que exista `_manifest.ymf`.
- Se o interior "chove", edite o YTYP do exterior vanilla no CodeWalker (Archetype Extension). Confira se o DLC Level bate com a build do jogo.

## Diagnóstico

| Sintoma | Causa provável | Ação |
|---|---|---|
| "No Sollumz objects in the scene to export!" | nada convertido em drawable, ou objeto oculto | converter e deixar visível |
| "model name has no Sollumz materials! Aborting..." | material comum do Blender | Create Shader Material |
| KeyError `Image Texture` / `Principled BSDF` | material fora do padrão | usar só Principled BSDF e nós de imagem |
| Modelo invisível | nomes de UV/color attribute fora do padrão | renomear conforme aviso |
| Prop preto ou brilhando | sem vertex paint | pintar (verde interior, vermelho exterior) |
| Atravessa o prop | flag preset da colisão | "General (default)" no BVH |
| Textura sem aparecer | PNG, não potência de 2, sem mipmap | converter para DDS correto |
| Contagem de vértices maior que a do Blender | vértice de GPU duplica em costura de UV e aresta dura | medir vértices de GPU no CodeWalker; reduzir costuras e usar arestas macias |

## Critério de pronto
1. Export sem erro/aviso do Sollumz e arquivos convertidos em binário.
2. Dentro do [orçamento](references/optimization.md): vértices de GPU no patamar da referência vanilla (medidos no CodeWalker), LODs, poucos materiais, textura e peso por variante.
3. `stream/` com todos os arquivos e `fxmanifest` com `this_is_a_map`/`data_file` conforme o caso.
4. Reimportar o exportado, renderizar e carregar no CodeWalker, uma vez no fim: não repita checagem que já passou. Teste in-game rápido: `refresh` + `ensure`, ver o prop, colidir, olhar de longe (LOD) e de perto. Liste o que **não** foi verificado.

> Antes de tratar um item **(convenção FiveM)** como certo, valide na documentação do FiveM (docs.fivem.net) para a versão em uso.
