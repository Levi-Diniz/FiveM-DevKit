"""Mede uma imagem de referência com várias vistas e recorta cada vista ampliada e clareada.

python medir_referencia.py ref.png saida/ --vista frente 10 160 352 600 --vista costas 360 160 702 600 [--altura-mm 700] [--linhas 20]
Cada --vista é: nome x0 y0 x1 y1 (px). Gera <saida>/<nome>.png e <saida>/silhueta.json com a largura por linha.
Com --altura-mm (altura real da vista mais alta) as medidas saem também em mm. Precisa de Pillow e numpy.
"""
import argparse
import json
import os

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("imagem")
ap.add_argument("saida")
ap.add_argument("--vista", nargs=5, action="append", required=True, metavar=("NOME", "X0", "Y0", "X1", "Y1"))
ap.add_argument("--altura-mm", type=float)
ap.add_argument("--linhas", type=int, default=20)
ap.add_argument("--fundo", type=int, default=200, help="cinza a partir do qual o pixel é fundo claro")
a = ap.parse_args()

im = Image.open(a.imagem).convert("RGBA")
branco = Image.new("RGBA", im.size, (255, 255, 255, 255))
branco.alpha_composite(im)
im = branco.convert("RGB")
peca = np.array(im.convert("L")) < a.fundo
os.makedirs(a.saida, exist_ok=True)
vistas = {}
for nome, *caixa in a.vista:
    x0, y0, x1, y1 = map(int, caixa)
    m = peca[y0:y1, x0:x1]
    if not m.any():
        raise SystemExit(f"vista {nome}: nenhum pixel da peça dentro de {x0, y0, x1, y1}; confira a caixa ou --fundo")
    ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
    vistas[nome] = dict(m=m, topo=int(ys[0]), base=int(ys[-1]), x0=int(xs[0]), x1=int(xs[-1]))
    corte = im.crop((x0, y0, x1, y1))
    corte = corte.resize((corte.width * 3, corte.height * 3), Image.LANCZOS)
    corte.point(lambda v: min(255, int((v / 255) ** 0.6 * 255))).save(os.path.join(a.saida, nome + ".png"))
escala = a.altura_mm / max(v["base"] - v["topo"] for v in vistas.values()) if a.altura_mm else None
saida = {"mm_por_px": escala}
for nome, v in vistas.items():
    meio = (v["x0"] + v["x1"]) / 2
    perfil = []
    for y in np.linspace(v["base"], v["topo"], a.linhas).astype(int):
        xs = np.where(v["m"][y])[0]
        if len(xs):
            linha = {"z": int(v["base"] - y), "esq": round(float(xs[0] - meio), 1), "dir": round(float(xs[-1] - meio), 1)}
            perfil.append({k: round(n * escala, 1) for k, n in linha.items()} if escala else linha)
    saida[nome] = {"unidade": "mm" if escala else "px", "altura": perfil[-1]["z"], "perfil": perfil}
    print(nome, saida[nome]["altura"], saida[nome]["unidade"], "de altura;", len(perfil), "linhas")
json.dump(saida, open(os.path.join(a.saida, "silhueta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
