# Formato do `.ycd.xml`

`crawl.py` (`write_clips`) já aplica tudo isto. Use esta página para depurar ou para escrever outro gerador.

## Regras
- **Nome do arquivo = nome do dicionário.** O cliente guarda em cache pelo nome: use `_v2`, `_v3` a cada mudança.
- **Não publique rotação animada exportada pelo Sollumz 2.9.1.** Ele grava 4 `QuantizeFloat` com quantum minúsculo (~1e-10). Blender e CodeWalker leem certo, o jogo não.
- **Rotação animada:** 3 `QuantizeFloat` (quantum `5e-5`) + `CachedQuaternion1`. `QuatIndex` é o componente omitido: escolha o dominante e inverta o sinal do quaternion para ele ficar positivo, porque o jogo o reconstrói como `sqrt(1 - soma dos quadrados)`.
- **Osso parado:** `StaticQuaternion`.
- **Continuidade:** inverta o quaternion quando o produto escalar com o frame anterior for negativo.
- **Ordem:** `BoneIds` e `SequenceData` ordenados por (track, tag) crescente, na mesma ordem entre si.
- **Raiz:** osso `0` track `0` = translação; osso `0` track `1` = rotação. Chão em `z = -1.0`.
- **Loop:** grave `N + 1` amostras, com a última igual à primeira. Duração = `(amostras - 1) / 30`.

## Campos da animação
- `Unknown1C`: use uma assinatura única, `hash_{joaat(dict + "_" + anim) + 1:08X}`. **Nunca copie de outra animação.** Em 7 animações originais examinadas, o valor se repete entre animações diferentes, mas cada valor corresponde a uma única lista de ossos. Isso combina com a hipótese de o jogo guardar o layout de ossos por essa assinatura: copiá-la com outra lista trocaria os ossos.
- `Unknown10 = 0`, `SequenceFrameLimit = frames + 30`, `Hash` da sequência = `hash_00000000`.
- `Unk0` em `BoneIds` é o tipo do valor, não o track: `0` vetor, `1` quaternion, `2` float. Nos tracks `0` e `1` os números coincidem; nos outros não (nas originais, track `5` usa `0` e track `6` usa `1`).

## Pose do Blender para o valor do arquivo
```python
rest_local = bone.parent.matrix_local.inverted() @ bone.matrix_local   # sem pai: matrix_local
rotacao    = (rest_local.to_quaternion() @ pose_bone.rotation_quaternion).normalized()
translacao = (rest_local_root @ Matrix.Translation(root.location)).translation
```
Caminho inverso (animação original para pose): `rest_local.to_quaternion().inverted() @ rotacao`.

## Esqueleto do XML
Trecho ilustrativo: cada osso tem um item em `BoneIds` e outro em `SequenceData`.
```xml
<ClipDictionary>
 <Clips><Item>
  <Hash>fwd</Hash><Name>pack:/fwd</Name><Type value="Animation"/><Unknown30 value="0"/>
  <AnimationHash>crawl_fwd</AnimationHash>
  <StartTime value="0"/><EndTime value="1.8"/><Rate value="1.0"/>
 </Item></Clips>
 <Animations><Item>
  <Hash>crawl_fwd</Hash><Unknown10 value="0"/><FrameCount value="55"/>
  <SequenceFrameLimit value="85"/><Duration value="1.8"/><Unknown1C>hash_XXXXXXXX</Unknown1C>
  <BoneIds><Item><BoneId value="0"/><Track value="0"/><Unk0 value="0"/></Item></BoneIds>
  <Sequences><Item>
   <Hash>hash_00000000</Hash><FrameCount value="55"/>
   <SequenceData><Item><Channels>
    <Item><Type value="QuantizeFloat"/><Quantum value="5e-05"/><Offset value="0"/><Values>0 0.01</Values></Item>
   </Channels></Item></SequenceData>
  </Item></Sequences>
 </Item></Animations>
</ClipDictionary>
```
Clips originais costumam ser do tipo `AnimationList`, que toca mais de uma animação ao mesmo tempo. `extract_ycd.ps1` lista todas e mostra qual delas anima o tronco.
