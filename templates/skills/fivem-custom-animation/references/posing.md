# Posar e deixar fluido

## Eixos e ossos
- No rig importado o corpo olha para `-Y`; a direita do personagem é `-X`. Chão em `z = -1.0`.
- A cauda dos ossos do GTA não aponta para o filho. Meça direção de **cabeça do osso até cabeça do filho**; não use o IK do Blender.

## Pose (`pose.py`)
- **Braço:** `place_hand` faz IK de 2 ossos por lei dos cossenos, com alvo da palma e um vetor (pole) que define para onde vai o cotovelo.
- **Cotovelo é ajuste separado da mão.** Pole apontado para o chão deu aparência de braço quebrado; para o lado do corpo (`-left`), com um pouco para longe do chão, formou um V natural.
- **Mão perto do corpo:** posicione em relação à coluna (`SKEL_Spine1`), não ao mundo. A barriga fica a ~0,17 m do eixo do osso; com 0,20 m a mão deixou de atravessar.
- **Pulso:** limite o desvio (`max_swing`: 28° em pé, até 88° com a mão no chão) e passe a torção para o antebraço.
- **Dedos:** `curl_fingers`, um eixo por dedo, calculado com a normal real da palma (`hand_frame`), não com a desejada.
- **Perna:** `crawl.place_leg` aponta coxa, canela e pé a partir da posição do joelho.

## Fluidez (`crawl_ref2.py`)
- Mão ou joelho apoiado fica parado em relação ao chão. Calcule o centro do passo numa pose neutra fixa (`neutral`), senão ele escorrega com o balanço do corpo.
- **Sincronia com o chão:** `velocidade = passada / (fração_de_apoio * duração_do_ciclo)`. Ex.: `0,50 / (0,556 * 0,9 s) = 1,0 m/s`. É o valor de `speed()` e o que o Lua deve usar.
- Fase no ar: curva de Hermite com a tangente alinhada à velocidade do apoio, e elevação em `sin²`.
- Quadril gira e rola com a perna que avança; coluna e ombros compensam com pequeno atraso; a cabeça compensa parte do balanço (65%).
- Respiração leve no peito, clavículas e mão. Idle de ~3 s.
- Subida e descida do quadril de ~2,5 cm ficou bom; 6,5 cm ficou exagerado.
- **Transição** (ex.: se levantar): misture o final com a fase 0 do idle por slerp, para não haver salto (função `blend` de `crawl_ref3.py`).

Meça a 2ª diferença das posições por frame para achar trancos antes de renderizar:
```python
positions = []
for frame in range(FRAMES):                       # um ciclo, sem repetir o primeiro frame
    frame_fn(arm, frame / FRAMES, "walk")
    positions.append(pose.head(arm, "SKEL_L_Hand").copy())
jerk = [(positions[(i + 1) % FRAMES] - 2 * positions[i] + positions[i - 1]).length * 1000 for i in range(FRAMES)]
print(max(jerk), jerk.index(max(jerk)))           # mm e frame do pior tranco
```
Comparação: em `crawl_ref3.py` o pior valor é ~42 mm no punho de apoio, ~32 mm nos joelhos, ~26 mm na cabeça e ~9 mm na pelve. Um pico isolado muito acima dos frames vizinhos é tranco.

## Conferir por imagem
```python
for name, direction in {"frente": (0, -1, 0.1), "lado": (1, 0, 0.1), "tras": (0, 1, 0.1), "baixo": (0, -0.1, -1)}.items():
    frame_fn(arm, 0.25, "walk")
    pose.shoot(rf"<pasta>/{name}.png", direction=direction)
```
`shoot` usa `target` (ponto central) e `dist`: para o corpo em pé, suba o alvo para `(0, 0, 0)`.

## Vídeo de referência sem ffmpeg
- Use o sequencer do Blender numa cena separada e troque `window.scene` para ela, senão todos os frames saem iguais.
- Use a resolução do próprio vídeo, senão sai só o recorte do centro.
- Observe o ritmo, quais membros apoiam, e quadril, ombros e cabeça. Use como referência de movimento, sem copiar a animação original do jogo.
