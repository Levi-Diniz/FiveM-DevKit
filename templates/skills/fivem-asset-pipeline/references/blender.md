# Blender dirigido por agente

- [Modos](#modos) · [A partir de imagem](#a-partir-de-imagem-de-referência) · [Conferência](#conferência-barata) · [Modelagem realista](#modelagem-realista) · [Encaixe no ped](#encaixe-no-boneco)

## Modos
- **Headless** (padrão, mais barato e determinístico): `blender -b arquivo.blend --python script.py -- args`. Filtre a saída (`2>&1 | grep "CHAVE\|rror"`) e imprima marcadores próprios: o log cru consome muito contexto.
- **Ao vivo** (o usuário quer assistir):
  - com o add-on BlenderMCP: `python scripts/blender_send.py etapa.py`. Guarde funções entre chamadas em `bpy.app.driver_namespace`;
  - sem add-on: `scripts/ao_vivo.py`. O usuário cola uma linha no console e as próximas versões aparecem sozinhas.

Nunca use `--factory-startup` (desliga o Sollumz). Render longo via MCP estoura timeout: espere o arquivo aparecer.

Escreva o modelo como script com uma função por etapa, não como cliques: corrigir uma medida e refazer tudo leva segundos. Avise o usuário de que refazer apaga edição manual nas peças geradas, e salve cada rodada aprovada com outro nome (`v2`, `v3`).

## A partir de imagem de referência
1. **Meça, não estime.** `python scripts/medir_referencia.py ref.png saida/ --vista frente x0 y0 x1 y1 ...` devolve a silhueta por altura e recortes ampliados. Monte os perfis (largura, frente, costas por altura) com esses números.
2. **Vistas divergem entre si**, principalmente em imagem gerada por IA. Escolha uma como verdade para cada medida e diga ao usuário o que divergia.
3. **Volumes primeiro**, detalhe depois. Compare em câmera ortográfica com o mesmo enquadramento da referência, lado a lado, e liste as diferenças antes de corrigir.
4. **Amplie cada detalhe** (fivela, costura, borda) antes de modelá-lo. Na imagem inteira ele engana.
5. Entregue com a lista do que ainda está diferente da referência.

## Conferência barata
`vista.py` usa Workbench: segundos por vista. Renderize poucas vistas e só quando a geometria mudou. Meça com código (bbox, raycast, contagem de tris, `fitas.penetracao`) antes de gastar uma imagem.

## Orientação do ped (freemode)
Frente = **-Y**, costas = **+Y**, cima = +Z, origem na pelve. Referência: costas em y≈+0.15, peito em y≈-0.12, ombros em z≈0.55, clavículas em z≈0.50.

## Modelagem realista
- Bloco liso sai com cara de brinquedo. Para tecido há dois caminhos: simulação de cloth com costuras presas e pouca pressão (muita deixa a peça "fofa"), ou dobras colocadas uma a uma por código (crista, vale ao lado, pontas que somem), concentradas onde o tecido é puxado: fivelas, costuras, base. Ruído contínuo na malha inteira vira listra de tigre.
- Texturas PBR CC0 (ambientCG) servem de base tratada, nunca foto crua: veja a direção de arte em [optimization.md](optimization.md). Desgaste em excesso parece camuflagem.
- Fitas, alças, fivelas, argolas: [fitas-e-ferragens.md](fitas-e-ferragens.md).
- Ilhós, botões e costuras: posicione por **raycast na superfície já gerada**, nunca por coordenada chutada (senão flutuam ou somem dentro do volume inflado).
- Modele a peça com as alças separadas do corpo e nomeadas por prefixo: no encaixe no ped elas são descartadas e refeitas.
- Varie cor trocando materiais de mesmo nome entre arquivos `.blend` (o `bake.py` usa isso).

## Encaixe no boneco
1. Encoste o volume principal nas costas medindo o y máximo da superfície do tronco por raycast.
2. Refaça as alças com pontos tirados por raycast **de dentro do tronco para fora** (frente, topo, lado, costas) + folga de ~1 cm. Assim não pegam nos braços.
3. O tronco vem do `jbib_000`; `uppr`/`lowr` são ocos no tronco.
4. Use `BVHTree.FromObject(obj, depsgraph)` para raycast nas peças do ped.
