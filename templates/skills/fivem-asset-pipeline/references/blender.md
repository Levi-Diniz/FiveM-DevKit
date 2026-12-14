# Blender dirigido por agente

## Dois modos
- **Ao vivo** (usuário assiste): add-on BlenderMCP + `python scripts/blender_send.py etapa.py`. Guarde funções entre chamadas em `bpy.app.driver_namespace`.
- **Headless** (padrão, mais barato e determinístico): `blender -b arquivo.blend --python script.py -- args`. Filtre a saída (`2>&1 | grep "CHAVE\|rror"`) e imprima marcadores próprios; o log cru consome muito token.

Nunca use `--factory-startup` (desliga o Sollumz). Render longo via MCP estoura timeout: espere o arquivo aparecer.

## Conferência barata
`vista.py` usa Workbench: segundos por vista. Renderize poucas vistas e só quando a geometria mudou. Meça com código (bbox, raycast, contagem de tris) antes de gastar uma imagem.

## Orientação do ped (freemode)
Frente = **-Y**, costas = **+Y**, cima = +Z, origem na pelve. Referência: costas em y≈+0.15, peito em y≈-0.12, ombros em z≈0.55, clavículas em z≈0.50.

## Modelagem realista
- Primeiro protótipo com blocos lisos sai com cara de brinquedo. Para tecido: simulação de cloth com pressão e costuras presas, mais texturas fotográficas PBR CC0 (ambientCG). Desgaste em excesso parece camuflagem.
- Fivelas, ilhós e costuras: posicione por **raycast na superfície já gerada**, nunca por coordenada chutada (senão flutuam ou somem dentro do volume inflado).
- Modele a peça com as alças separadas do corpo e nomeadas por prefixo: no encaixe no ped elas são descartadas e refeitas.
- Varie cor trocando materiais de mesmo nome entre arquivos `.blend` (o `bake.py` usa isso).

## Encaixe no boneco
1. Encoste o volume principal nas costas medindo o y máximo da superfície do tronco por raycast.
2. Refaça as alças com pontos tirados por raycast **de dentro do tronco para fora** (frente, topo, lado, costas) + folga de ~1 cm. Assim não pegam nos braços.
3. O tronco vem do `jbib_000`; `uppr`/`lowr` são ocos no tronco.
4. Use `BVHTree.FromObject(obj, depsgraph)` para raycast nas peças do ped.

## Orçamento
Componente: ~14k tris (LOD alto), 50% e 20% nos demais. Texturas 2048 DXT1 com mips. Partes minúsculas (dentes de zíper, pregas) ficam só no normal map.
