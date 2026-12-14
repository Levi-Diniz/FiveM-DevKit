# Otimização e direção de arte

Alvo: servidor cheio (1.000+ players), onde cada peça se repete dezenas de vezes na tela. Valem para roupas, acessórios e props. Peça com parecer nativo do GTA V.

## Geometria (sempre em triângulos)

| LOD | Alvo | Teto |
|---|---|---|
| High | 2.000–5.000 | 8.000 |
| Med | ~50% do High (1.000–2.500) | 2.500 |
| Low | 15–20% do High (300–800) | 800 |

- LODs são obrigatórios, também em props. Referência medida: a mochila vanilla `hand_001_u` tem 3.455 tris no High e 1.450 no Med.
- 1 material e 1 atlas por item (props também). O `ped.sps` exige um segundo UV map (`UVMap 1`): é o mesmo item, não um segundo atlas.
- Apague o que nunca aparece: faces encostadas no corpo ou dentro de outro volume, fundos fechados, peças internas. No `lowpoly.py`, `--skip` tira peças inteiras.
- Microdetalhe (costura, dente de zíper, prega) vai no bake do Normal, não na malha.

## LOD distances (props)

Objeto drawable > LOD Distances no Sollumz (`drawable_properties.lod_dist_high`, `_med`, `_low`, `_vlow`). O padrão é 9998, ou seja, o LOD nunca troca. Preencha as quatro. Ponto de partida **(sugestão não testada em jogo)**: High 15, Med 35, Low 80, Very Low 150 m.

Em componente de ped, deixe como no molde: as peças vanilla usam 9998 nas quatro, e não foi verificado se o jogo lê esses valores em roupa.

## Colisão (props)

Malha própria, nunca a visual: box (`BoundBox`) ou convex hull com menos de 50 tris. Depois aplique o Flag Preset "General (default)".

## Texturas

| Mapa | Tamanho | Formato |
|---|---|---|
| Diffuse | 512 (padrão), 1024 no máximo | DXT1; DXT5 só se houver alpha |
| Normal | 512 | DXT1 |
| Specular | 512 ou menor | DXT1 |

- Potência de 2 e mipmaps sempre. Nada de 2K ou 4K no arquivo final (o bake pode ser em 2048: `textures.py` reduz).
- Peso de textura por acessório: menos de 1–1,5 MB, contado por variante como dados DDS (diffuse + normal + specular, com mipmaps). O tamanho comprimido do .ytd em disco não serve de medida. Normal e Specular embutidos ficam dentro do .ydd. Um diffuse 1024 com DXT5 já passa do limite.
- Acima de 16 MiB em memória o FiveM alerta sobre o asset **(convenção FiveM)**.
- `cw_build.ps1` imprime o peso de textura por variante e o tamanho de cada arquivo (disco e memória), e avisa quando estouram.

## Direção de arte

**Formas**
- Alças, fivelas, zíperes e bordas 10–15% mais grossos que o real: leem melhor na câmera do jogo e sobrevivem à decimação.
- Formas limpas: nem cara de scan 3D, nem de cartoon. Cloth com pressão alta deixa a peça "fofa".
- Confira a escala no ped freemode masculino e no feminino.

**Cor (Diffuse)**
- Valores entre `#1A1A1A` e `#DCDCDC` (`textures.py` aplica o limite), pouco saturados.
- Sujeira sutil e desgaste nas bordas. Desgaste demais parece camuflagem.
- AO assado no Diffuse a 20–30% (`bake.py` job `ao` + `textures.py --ao 0.25`).
- Nunca foto crua na UV. Textura fotográfica só tratada: sem luz e sombra da foto, dessaturada, dentro dos limites acima.

**Superfície**
- Specular baixo em tecido, couro fosco e lona. No `ped.sps`, `specularIntensityMult` 0.125 (o da mochila vanilla; o padrão do shader é 1.0).
- Normal moderado (`textures.py --normal-strength 0.8`).
- Shaders nativos: `ped.sps` para componente de ped (é o que os scripts usam), `normal_spec` ou `default` para props.

## Conferir
1. Tris por LOD (saída do `graft_export.py`) e peso de textura por variante (saída do `cw_build.ps1`).
2. Em jogo: afastar e ver a troca de LOD, olhar as alças de perto e a distância.
3. Lado a lado com uma peça vanilla do mesmo componente, de dia e de noite.
