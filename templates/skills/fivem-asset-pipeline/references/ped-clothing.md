# Componente de ped addon (roupa, mochila)

Fluxo validado em jogo (build 3407, legacy) com uma mochila no componente 5, `mp_m_freemode_01`, ainda com 14 mil tris e textura 2048. O orçamento por referência ([optimization.md](optimization.md)) não foi validado em jogo para roupa: confira as alças em jogo. Outros componentes e o ped feminino seguem a mesma receita, mas não foram testados.

`S` = pasta `scripts/` desta skill. `B` = executável do Blender. Trabalhe em uma pasta fora do resource (ex.: `tools/<peça>/`, ignorada pelo git).

## Antes de começar, pergunte só isto
Gênero(s), quantas variações de cor, e o que o item faz no jogo (só visual, capacidade, dropar no chão).

## Componentes
0 head, 1 berd (máscara), 2 hair, 3 uppr (braços), 4 lowr (calça), **5 hand (mochila)**, 6 feet, 7 teef (pescoço), 8 accs (camiseta), 9 task (colete), 10 decl, 11 jbib (jaqueta).

Regra: N cores = 1 modelo + N texturas (a, b, c). Não exporte N modelos.

## Passos

```bash
# 1. Base do GTA: esqueleto, corpo e uma peça vanilla do MESMO componente (molde)
powershell -File $S/cw_extract.ps1 -GtaPath <gta> -CodeWalker <cw> -Out gta -Keys \
  '*mp_m_freemode_01.yft','*mp_m_freemode_01\head_000_r.ydd','*mp_m_freemode_01\uppr_000_r.ydd',\
  '*mp_m_freemode_01\lowr_000_r.ydd','*mp_m_freemode_01\feet_000_u.ydd','*mp_m_freemode_01\jbib_000_u.ydd',\
  '*mp_m_freemode_01\hand_001_u.ydd'
"$B" -b --python $S/import_ped.py -- gta fit.blend
```

2. **Modelar e encaixar** em cima de `fit.blend` ([blender.md](blender.md)). Deixe as partes numa coleção própria (ex.: `Mochila`). Confira com `vista.py` (`side,front,q,q2`) antes de seguir.

```bash
# 3. Malha de jogo (orçamento = molde vanilla medido no CodeWalker; 5000 abaixo é só exemplo) e bake
"$B" -b fit_parts.blend --python $S/lowpoly.py -- lp.blend --collection Mochila --tris 5000
"$B" -b lp.blend --python $S/bake.py -- out n1 ao d1 d2 d3 --variant 2=v2.blend --variant 3=v3.blend
python $S/textures.py out hand --count 3            # --size 1024 se precisar

# 4. Pele, material, LODs e export GEN8
"$B" -b lp.blend --python $S/graft_export.py -- out/export out --template hand_001_u \
  --weights-from jbib_000_u --component hand --rigid-behind <y_das_costas>

# 5. Metadados e binários
python $S/gen_clothing_meta.py out/meta --dlc <pacote> --component 5 --textures 3 --tex-dir out
powershell -File $S/cw_build.ps1 -CodeWalker <cw> -Meta out/meta -Textures out -Ydd out/export/hand_export.ydd -Out stream
```

6. **Conferir offline:** copie o ydd exportado para a pasta `gta/` com outro nome, importe sobre `fit.blend` e renderize. Textura e pele precisam aparecer no lugar. Confira também a saída: tris por LOD (`graft_export.py`), peso por variante (`cw_build.ps1`) e carregue o resultado no CodeWalker. Não decime peças finas (alças) às cegas: veja os LODs em [optimization.md](optimization.md).

Neste PC os `.ps1` do CodeWalker só rodam com `powershell -ExecutionPolicy Bypass -File ...`; use essa forma nos comandos acima.

## Resource

```
meu_pacote/
  fxmanifest.lua
  mp_m_freemode_01_<pacote>.meta
  stream/   (saída do cw_build.ps1: .ymt, ^hand_000_u.ydd, ^hand_diff_000_a_uni.ytd ...)
```
```lua
files { "mp_m_freemode_01_<pacote>.meta" }
data_file "SHOP_PED_APPAREL_META_FILE" "mp_m_freemode_01_<pacote>.meta"
```
Resource novo: `refresh` antes de `ensure`. Roupa addon só aparece depois que o jogador reconecta.

## Ligar no servidor
- **Índice do drawable:** addon entra depois das peças vanilla. Meça em jogo: `GetNumberOfPedDrawableVariations(ped, comp) - 1`, mandado por `TriggerServerEvent` para o console do servidor (não peça print do F8). Remova o comando depois. O índice muda se outro pacote do mesmo componente e gênero for adicionado antes.
- **Procure a proteção de roupa antes de testar** (`grep -rn SetPedComponentVariation`). Frameworks com roupa como item ou anticheat desfazem, e podem punir, o que for vestido por comando. Vista pelo fluxo oficial (item/skinshop); não desligue a proteção.
- Procure também checagem de **quantidade de drawables** por componente: um pacote novo muda o total e pode kickar todo mundo se a tabela não for atualizada.
- Cadastre no catálogo do servidor (slot, drawable, textura, gênero) e gere o ícone: `"$B" -b variante.blend --python $S/thumb.py -- <drawable>_<textura>.webp`.

## Prop de chão (NÃO validado)
Caminho previsto para dropar a peça no chão: cópia da malha sem as alças (mesmas UVs e texturas), origem na base, um ydr estático por cor com textura embutida e colisão, ytyp + `data_file "DLC_ITYP_REQUEST"`, nomes de prop únicos. Ainda não foi executado nem testado: confirme em jogo e atualize esta seção.
