"""Write ymt XML, shop meta and ytd XMLs for a one-drawable addon ped component.

python gen_clothing_meta.py <out_dir> --dlc my_pack --component 5 --textures 3 --tex-dir <dds_dir>
                             [--ped mp_m_freemode_01] [--prop-mask 65]
Size, mips and format of each ytd come from the DDS header written by textures.py.
"""
import argparse
import os
import struct

NAMES = ["head", "berd", "hair", "uppr", "lowr", "hand", "feet", "teef", "accs", "task", "decl", "jbib"]

parser = argparse.ArgumentParser()
parser.add_argument("out")
parser.add_argument("--dlc", required=True, help="lowercase pack name")
parser.add_argument("--component", type=int, required=True)
parser.add_argument("--textures", type=int, default=1)
parser.add_argument("--ped", default="mp_m_freemode_01")
parser.add_argument("--prop-mask", type=int, default=65, help="copy from a vanilla _u/_uni drawable of the same component")
parser.add_argument("--tex-dir", required=True, help="folder with the .dds from textures.py")
args = parser.parse_args()

dlc = args.dlc.lower()
full = f"{args.ped}_{dlc}"
component = NAMES[args.component]
os.makedirs(args.out, exist_ok=True)
header = '<?xml version="1.0" encoding="UTF-8"?>\n'
textures = "".join('      <Item>\n       <texId value="0" />\n       <distribution value="255" />\n      </Item>\n'
                   for _ in range(args.textures))
available = " ".join("0" if i == args.component else "255" for i in range(12))


def write(name, body):
    with open(os.path.join(args.out, name), "w", encoding="utf-8") as handle:
        handle.write(header + body)


write(f"{full}.ymt.xml", f'''<CPedVariationInfo name="{dlc}">
 <bHasTexVariations value="true" />
 <bHasDrawblVariations value="true" />
 <bHasLowLODs value="false" />
 <bIsSuperLOD value="false" />
 <availComp>{available}</availComp>
 <aComponentData3 itemType="CPVComponentData">
  <Item>
   <numAvailTex value="{args.textures}" />
   <aDrawblData3 itemType="CPVDrawblData">
    <Item>
     <propMask value="{args.prop_mask}" />
     <numAlternatives value="0" />
     <aTexData itemType="CPVTextureData">
{textures}     </aTexData>
     <clothData>
      <ownsCloth value="false" />
     </clothData>
    </Item>
   </aDrawblData3>
  </Item>
 </aComponentData3>
 <aSelectionSets itemType="CPedSelectionSet" />
 <compInfos itemType="CComponentInfo">
  <Item>
   <pedXml_audioID>none</pedXml_audioID>
   <pedXml_audioID2>none</pedXml_audioID2>
   <pedXml_expressionMods>0 0 0 0 0</pedXml_expressionMods>
   <flags value="0" />
   <inclusions>0</inclusions>
   <exclusions>0</exclusions>
   <pedXml_vfxComps>PV_COMP_HEAD</pedXml_vfxComps>
   <pedXml_flags value="0" />
   <pedXml_compIdx value="{args.component}" />
   <pedXml_drawblIdx value="0" />
  </Item>
 </compInfos>
 <propInfo>
  <numAvailProps value="0" />
  <aPropMetaData itemType="CPedPropMetaData" />
  <aAnchors itemType="CAnchorProps" />
 </propInfo>
 <dlcName>{dlc}</dlcName>
</CPedVariationInfo>
''')
write(f"{full}.meta", f'''<ShopPedApparel>
  <pedName>{args.ped}</pedName>
  <dlcName>{dlc}</dlcName>
  <fullDlcName>{full}</fullDlcName>
  <eCharacter>SCR_CHAR_MULTIPLAYER</eCharacter>
  <creatureMetaData>MP_CreatureMetadata_{dlc}</creatureMetaData>
  <pedOutfits />
  <pedComponents />
  <pedProps />
</ShopPedApparel>
''')
for index in range(args.textures):
    name = f"{component}_diff_000_{chr(ord('a') + index)}_uni"
    with open(os.path.join(args.tex_dir, f"{name}.dds"), "rb") as handle:
        head = handle.read(128)
    height, width = struct.unpack_from("<2I", head, 12)
    mips = struct.unpack_from("<I", head, 28)[0]
    fmt = head[84:88].decode("ascii")
    write(f"{name}.ytd.xml", f'''<TextureDictionary>
 <Item>
  <Name>{name}</Name>
  <Unk32 value="0" />
  <Usage>UNKNOWN</Usage>
  <ExtraFlags value="0" />
  <Width value="{width}" />
  <Height value="{height}" />
  <MipLevels value="{mips}" />
  <Format>D3DFMT_{fmt}</Format>
  <FileName>{name}.dds</FileName>
 </Item>
</TextureDictionary>
''')
print(full)
