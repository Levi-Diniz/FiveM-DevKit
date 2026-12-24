# Sintoma → causa → correção

| Sintoma | Causa | Correção |
|---|---|---|
| Sollumz: "Unsupported file format" no arquivo extraído | `ExtractFile` devolve dados sem cabeçalho RSC7 | `Compress` + `AddResourceHeader` (`cw_extract.ps1`) |
| Operadores do Sollumz não existem no headless | `--factory-startup` | remover a flag |
| ydd vanilla importa sem vertex groups | esqueleto externo não carregado | `dwd_import_external_skeleton="FROM_DIR"` com o `.yft` na mesma pasta |
| Raycast no corpo não acerta nada | peças do ped são ocas no tronco | importar `jbib_000`; usar `BVHTree.FromObject` |
| Peça exportada traz shader de paleta e malhas antigas | LODs médio/baixo do molde vanilla | substituir os LODs (`graft_export.py`) |
| Aviso "missing UV maps: UVMap 1" | shader `ped.sps` | criar o segundo UV map |
| Textura embutida some sem erro | não é `.dds` (Sollumz só avisa) | carregar DDS |
| Textura borrada/piscando ao longe | DDS sem mipmaps (Pillow não gera) | `dds.py` |
| Relevo invertido | normal map do Blender é OpenGL | inverter o canal verde (`textures.py`) |
| Fita atravessa ou flutua sobre a fivela | fita e ferragem posicionadas em separado | gerar as duas do mesmo trilho: `fitas.py` |
| Bake fragmentado e sem resolução | `smart_project` com ângulo baixo | ângulo alto + `pack_islands` |
| Não dá para reler o ymt binário pelo `MetaXml.GetXml` direto | precisa de entry e descompressão | `CreateResourceFileEntry` + `Decompress` + `YmtFile.Load`; `dlcName` volta como hash, é normal |
| `Couldn't find resource` | resource novo | `refresh` antes de `ensure` |
| Peça aparece e some em ~2 s | proteção de roupa do servidor | vestir pelo fluxo de item/skinshop |
| Nada aparece em jogo, sem erro | ymt/meta/nome de arquivo errado, ou jogador não reconectou | nomes `<ped>_<pacote>^<comp>_000_u.ydd`, `.ymt` minúsculo igual ao `fullDlcName` |
| Roda de veículo/bike invisível em jogo | shader `vehicle_mesh` na roda | usar `vehicle_tire`, como as bikes vanilla |
| Veículo troca para a malha vanilla ao longe | LODs do modelo doador mantidos | `sz_lods.get_lod(level).mesh = None` e gerar os próprios LODs |
| Peça fina (raio, tubo, cabo) rasgada no LOD | decimate cego | LOD à mão ou deixar mais alto; decimate só em peça volumosa |
| Peça preta ou sombreada estranha | vertex colors ausentes | `Color 1` = (1, 0.22, 0, 1), `Color 2` = 0 (valores do vanilla) |
