# Só a parte de cima (flag 49)

- Só com braços, a coluna trava ao andar e a cintura balança ao correr.
- Solução: copiar o tronco de uma animação original (`anim@heists@box_carry@`, `idle`) e deixar braços e dedos estáticos. Não copie pernas, raiz nem ossos `IK_`/`PH_`.
- O XML extraído fica no projeto do usuário, nunca dentro desta skill.

## Passos
1. Extraia o dicionário e anote a animação com `torso True` e o número de frames:
   ```powershell
   $S = "<pasta desta skill>\scripts"   # caminho absoluto; rode na pasta de trabalho da animação
   powershell -ExecutionPolicy Bypass -File "$S\extract_ycd.ps1" -CodeWalker "<CodeWalker>" -GtaPath "<GTAV>" -Name "anim@heists@box_carry@" -Out vanilla
   ```
   Para o `idle`: `hash_47FE89B5`, 202 frames.
2. No Blender, pose os braços **sobre o tronco dessa animação** e grave a mesma quantidade de frames:
   ```python
   import bpy, crawl, graft, pose
   from mathutils import Quaternion, Vector

   VANILLA, ANIM, FRAMES = r"<projeto>/vanilla/anim@heists@box_carry@.ycd.xml", "hash_47FE89B5", 202
   arm = bpy.data.objects[pose.ARM_NAME]
   names = {crawl.tag_of(arm, bone.name): bone.name for bone in arm.data.bones}
   pose.TORSO = {
       names[tag]: crawl.rest_local(arm, names[tag]).to_quaternion().inverted() @ Quaternion((w, x, y, z))
       for tag, (x, y, z, w) in graft.torso_frame(VANILLA, ANIM).items()
   }
   pose.reset_pose(arm)

   chest = pose.head(arm, "SKEL_Spine3")
   for side, sign in (("R", -1), ("L", 1)):       # ajuste alvo, direção dos dedos, normal da palma e cotovelo ao objeto
       pose.place_hand(arm, side, chest + Vector((sign * 0.15, -0.35, -0.05)), (0, -1, 0.2), (-sign, 0, 0), (sign * 0.6, 0.35, -0.9))
       pose.curl_fingers(arm, side, pose.hand_frame(arm, side)[1], 0.4)

   bones = ["SKEL_Spine_Root", "SKEL_Spine0", "SKEL_Spine1", "SKEL_Spine2", "SKEL_Spine3", "SKEL_Neck_1", "SKEL_Head"]
   bones += [f"SKEL_{s}_{part}" for s in "RL" for part in ("Clavicle", "UpperArm", "Forearm", "Hand")]
   bones += crawl.finger_bones(arm, "R") + crawl.finger_bones(arm, "L")
   samples = [crawl.capture(arm, bones)] * FRAMES
   crawl.write_clips(r"<projeto>/export/raw", "meu_carry_v1", [("hold", "carry_hold", samples)])
   pose.TORSO = {}                                # senão a próxima pose herda este tronco
   ```
3. Copie o tronco animado para o arquivo. O script para se os frames não baterem:
   ```powershell
   $S = "<pasta desta skill>\scripts"
   python "$S\graft.py" export\raw\meu_carry_v1.ycd.xml export\meu_carry_v1.ycd.xml --vanilla "vanilla\anim@heists@box_carry@.ycd.xml" --anim hash_47FE89B5
   ```
4. Converta, confira e publique pelo fluxo do `SKILL.md`. Prenda o objeto ao osso `24818` (`SKEL_Spine3`) para ele acompanhar o tronco.

`graft.py` também aceita o XML exportado pelo Sollumz: foi assim que a versão aprovada em jogo nasceu. O caminho acima, sem o Sollumz, foi conferido só no Blender e no roundtrip.
