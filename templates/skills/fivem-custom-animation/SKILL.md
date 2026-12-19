---
name: fivem-custom-animation
description: "Criar animações próprias (.ycd) para GTA V / FiveM com Blender, Python e CodeWalker: pose, ciclo de andar, idle, transição, queda, carregar objeto. Usar quando pedirem animação customizada, recriar animação de um vídeo, ou quando uma animação fica flutuando, torcida, travada, com braço quebrado ou só aparece errada dentro do jogo."
---

# Animação própria para FiveM (.ycd)

A pose é feita por código no Blender e o `.ycd.xml` é escrito direto em Python, no formato das animações originais do GTA. O exportador do Sollumz **não** é usado: a rotação animada que ele grava aparece errada no jogo.

## Comece aqui
Leia **só** o arquivo do caso. O cabeçalho de cada script documenta o uso.

| Tarefa | Leia |
|---|---|
| Posar, deixar fluido, usar vídeo de referência | [references/posing.md](references/posing.md) |
| Só parte de cima (carregar objeto, flag 49) | [references/upper-body.md](references/upper-body.md) |
| Escrever ou depurar o `.ycd.xml` | [references/ycd-format.md](references/ycd-format.md) |
| Tocar no jogo, mover o ped, queda com ragdoll | [references/lua.md](references/lua.md) |
| Modelo 3D, roupa, prop, mapa | skill `fivem-asset-pipeline` |

## Scripts

| Script | Função |
|---|---|
| `pose.py` | IK de braço, orientação da mão, dedos, girar osso, render (`shoot`) |
| `crawl.py` | Gerador base: captura da pose e escrita do XML (`sample_cycle`, `write_clips`); o engatinhar de 4 apoios é o exemplo |
| `crawl_ref2.py` | Ciclo fluido: quadril, ombros, respiração |
| `crawl_ref3.py` | Versão final: reaproveita a ref2 e acrescenta o clip `getup` |
| `graft.py` | Copia o tronco de uma animação original (parte de cima) |
| `ycd.ps1` / `roundtrip.ps1` | XML → `.ycd` binário / `.ycd` → XML, para conferência |
| `verify_crawl.py` | Compara o XML original com o de volta |
| `search_vanilla.ps1` / `extract_ycd.ps1` | Busca e extrai animações originais do GTA |

## Ambiente
- Blender com Sollumz ativo (testado: Blender 5.3, Sollumz 2.9.1), por MCP (`execute_blender_code`, `look`) ou `blender -b arquivo.blend --python script.py`.
- CodeWalker (testado: 30_dev46) e GTA V instalados. Os `.ps1` recebem a pasta do CodeWalker em `-CodeWalker` e, para ler o jogo, a do GTA em `-GtaPath`.
- Esses caminhos são da máquina: procure em `brain-*/project/stack.md` do projeto antes de perguntar; ao descobrir um novo, grave lá.
- Rig `mp_f_freemode_01` (outro nome: `pose.ARM_NAME`) **com a malha do corpo**. Sem a malha não dá para ver a mão entrando no corpo.

## Fluxo
1. **Definir:** corpo inteiro ou só parte de cima, quais clips, se há vídeo de referência.
2. **Procurar no GTA** antes de criar:
   ```powershell
   $S = "<pasta desta skill>\scripts"   # caminho absoluto; rode os comandos na pasta de trabalho da animação
   powershell -ExecutionPolicy Bypass -File "$S\search_vanilla.ps1" -CodeWalker "<CodeWalker>" -GtaPath "<GTAV>" -Pattern "crawl|injur|writhe"
   ```
3. **Posar por código:** uma função `frame_fn(arm, fase, modo)` por animação.
4. **Renderizar** de frente, lado, trás e baixo, em várias fases do ciclo. Meça também a posição dos ossos: a imagem sozinha engana.
5. **Gerar o XML** no Blender. `write_clips` dá ao arquivo o nome do dicionário:
   ```python
   import sys, importlib
   sys.path.insert(0, r"<pasta desta skill>/scripts")
   import pose, crawl, crawl_ref2, crawl_ref3
   for module in (pose, crawl, crawl_ref2, crawl_ref3):   # nesta ordem, depois de cada edição
       importlib.reload(module)

   crawl_ref3.write_xml(r"<projeto>/export", "meu_crawl_v1")            # exemplo pronto: fwd, bwd, idle, getup
   samples = crawl.sample_cycle(60, "idle", minha_frame_fn)             # animação nova
   crawl.write_clips(r"<projeto>/export", "minha_anim_v1", [("idle", "minha_anim_idle", samples)])
   ```
6. **Converter e conferir:**
   ```powershell
   $S = "<pasta desta skill>\scripts"
   powershell -ExecutionPolicy Bypass -File "$S\ycd.ps1" -CodeWalker "<CodeWalker>" -Xml export\X.ycd.xml -Out export\X.ycd
   powershell -ExecutionPolicy Bypass -File "$S\roundtrip.ps1" -CodeWalker "<CodeWalker>" -File export\X.ycd -Out export\roundtrip\X.ycd.xml
   python "$S\verify_crawl.py" export\X.ycd.xml export\roundtrip\X.ycd.xml   # esperado: max diff 0.0
   ```
7. **Publicar** em `stream/` do resource, com nome novo (`_v2`, `_v3`...), e trocar o nome no Lua.
8. **Testar em jogo** com um comando de admin que toca só a animação. Roundtrip perfeito não prova que funciona no jogo.

## Diagnóstico

| Sintoma no jogo | Causa provável |
|---|---|
| Corpo reto, flutuando | `BoneIds` fora de ordem: só a raiz é aplicada |
| Pose torcida, ossos trocados | `Unknown1C` copiado de outra animação |
| Braços abertos, mas certos no Blender | 4 `QuantizeFloat` do Sollumz |
| "Não mudou nada" | Cache: faltou trocar o nome do dicionário |
| Coluna trava ou cintura balança | Parte de cima sem tronco animado |
| Mão ou joelho escorrega | Velocidade do script diferente da passada, ou centro do passo móvel |
| Mão some no corpo | Alvo perto demais do osso da coluna |
| Braço parece quebrado | Direção do cotovelo (pole) errada |

## Nível de certeza
- **Aprovado em jogo:** o engatinhar (andar e idle) e o carregar mochila.
- **Dedução:** a causa da pose torcida. `Unknown1C` foi corrigido junto com `Unknown10`, `SequenceFrameLimit` e o hash da sequência; o efeito isolado não foi testado.
- **Sem confirmação em jogo:** o cotovelo em V da última versão (`crawl_ref3.py`) e a parte de cima gerada sem o Sollumz ([upper-body.md](references/upper-body.md)), conferida só no Blender e no roundtrip.
- **Sem confirmação específica:** a queda com ragdoll. Os limites são estimativas.

## Regras para o agente
- Guarde a versão aprovada antes de mexer e só apague backups quando o usuário pedir.
- Diga claramente o que foi testado só fora do jogo.
- Crie uma animação própria: não extraia nem reproduza a de outro jogo.
