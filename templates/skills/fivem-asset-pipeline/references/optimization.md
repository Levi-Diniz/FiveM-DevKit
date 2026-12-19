# Otimização e direção de arte

Alvo: servidor cheio (1.000+ players), onde cada peça se repete dezenas de vezes na tela. Valem para roupas, acessórios, props e veículos. Peça com parecer nativo do GTA V.

## Orçamento de geometria: por referência, sem teto fixo

Não existe número fixo de tris ou vértices. Teto fixo obriga a decimar o modelo depois de pronto, e o decimate cego destrói peças finas (as mochilas ficaram feias assim). Um carro também não cabe no mesmo número de um prop.

**Regra:** o teto é o equivalente vanilla da mesma classe (carro, moto, bike, prop, peça de roupa). Fique no mesmo patamar dele, sem exagero.

**Meça em vértices de GPU, no CodeWalker, nunca em vértices do Blender.**
- Vértice de GPU = combinação única de vértice + normal + UV. Costura de UV e aresta dura duplicam o vértice.
- Exemplo: a primeira versão da bike dobrável tinha 11,4k vértices no Blender e 22,3k na GPU, mais pesada que a BMX vanilla.
- Carros podem ter dezenas de milhares de vértices, como os vanilla.
- Como medir: carregue a referência vanilla e o seu modelo no CodeWalker e compare os vértices de cada LOD. Conte os triângulos só como apoio.

**Referência aprovada em jogo: bicicleta dobrável.**
- Aberta: 15.507 vértices de GPU / 17.902 tris (BMX vanilla: 16.225 / 23.317).
- Veículo no jogo: High 17,9k, Med 8,9k, Low 3,6k tris (LODs em 50% e 20%).
- Prop dobrado: 7.998 / 2.398 / 1.299 / 698 tris.
- Textura: um atlas 2048 bakeado, exportado como cor 1024 DXT1 e normal/spec 512, cerca de 1 MB.
- Notas: `brain-survival/concepts/bike-dobravel.md`. Scripts: `tools/bicicleta/` e `tools/bicicleta/gta/`.

**Para roupa e mochila:** meça o molde vanilla do mesmo componente no CodeWalker (a `hand_001_u` tem 3.455 tris no High e 1.450 no Med, em tris) e use como teto. Os valores dos scripts (`lowpoly.py --tris`) são só padrão: passe o orçamento medido.

## Checklist de eficiência (é isto que mantém a qualidade)

- Um atlas de textura, com ilhas de UV compartilhadas entre peças iguais (rodas, raios, pedais, manoplas).
- Desgaste, ferrugem e AO bakeados na textura, não na malha.
- Arestas macias e normais customizadas em vez de geometria extra.
- Normal map para detalhe pequeno (costura, dente de zíper, prega).
- Vértices gastos em silhueta e curvas; superfície plana sem vértice extra.
- Poucos materiais (draw calls) no lugar de limite de vértices. O `ped.sps` exige um segundo UV map (`UVMap 1`): é o mesmo item, não um segundo atlas.
- Apague o que nunca aparece: faces encostadas no corpo ou dentro de outro volume, fundos fechados, peças internas. No `lowpoly.py`, `--skip` tira peças inteiras.

## LODs

- Obrigatórios, também em props. Med ≈ 50% e Low ≈ 20% da malha High, com as distâncias preenchidas.
- **Proibido decimate cego em peças finas** (raios, tubos, cabos, alças): ele rasga a malha. Use decimate só em peças volumosas. Peça fina: LOD feito à mão, ou deixe-a mais alta no LOD.
- Veículo vindo de modelo doador (ex.: BMX): **zere os LODs doados** (`sz_lods.get_lod(level).mesh = None`) e gere os próprios. Senão o veículo troca para a malha vanilla à distância.

### LOD distances (props)

Objeto drawable > LOD Distances no Sollumz (`drawable_properties.lod_dist_high`, `_med`, `_low`, `_vlow`). O padrão é 9998, ou seja, o LOD nunca troca. Preencha as quatro. Ponto de partida **(sugestão não testada em jogo)**: High 15, Med 35, Low 80, Very Low 150 m.

Em componente de ped, deixe como no molde: as peças vanilla usam 9998 nas quatro, e não foi verificado se o jogo lê esses valores em roupa.

## Veículos e bikes (gotchas)

- Rodas usam o shader `vehicle_tire`, como todas as bikes vanilla. Com `vehicle_mesh` ficaram invisíveis em jogo.
- No `vehicles.meta`, `wheelScale` ≈ 0,82–0,86 × o raio da roda (conferido na BMX, Cruiser e Scorcher).
- O ponto da mão no guidão é o osso `hbgrip_l/r`. Na BMX fica na ponta da barra (x ≈ 0,282).

## Colisão (props)

Malha própria, nunca a visual: box (`BoundBox`) ou convex hull com menos de 50 tris. Depois aplique o Flag Preset "General (default)".

## Texturas

| Mapa | Tamanho | Formato |
|---|---|---|
| Diffuse | 1024 no máximo (512 em peça pequena) | DXT1; DXT5 só se houver alpha |
| Normal | 512 | DXT1 |
| Specular | 512 ou menor | DXT1 |

- Potência de 2 e mipmaps sempre. Nada de 2K ou 4K no arquivo final (o bake pode ser em 2048: `textures.py` reduz).
- Peso de textura por acessório: referência de 1–1,5 MB (a bike aprovada tem ~1 MB), contado por variante como dados DDS (diffuse + normal + specular, com mipmaps). O tamanho comprimido do .ytd em disco não serve de medida. Normal e Specular embutidos ficam dentro do .ydd. Um diffuse 1024 com DXT5 já passa do limite.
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

## Verificação obrigatória

Antes de dar como pronto: reimporte o resultado **exportado** (não o .blend de trabalho), renderize para conferir e carregue no CodeWalker. Meça vértices de GPU por LOD ali.

## Conferir
1. Vértices de GPU e tris por LOD, comparados à referência vanilla; tris pela saída do `graft_export.py` (saída do `graft_export.py`) e peso de textura por variante (saída do `cw_build.ps1`).
2. Em jogo: afastar e ver a troca de LOD, olhar as alças de perto e a distância.
3. Lado a lado com uma peça vanilla do mesmo componente, de dia e de noite.
