"""Fitas de nylon (webbing) passadas de verdade por dentro de argolas, fivelas e travas.

Biblioteca de exemplo (cada ferragem com um pedaço de fita, marcada como asset) + teste de colisão:
  blender -b --python fitas.py -- --biblioteca "Biblioteca de ferragens.blend" [--render pasta]

Em outro script, no Blender:
  import sys; sys.path.insert(0, r"<skill>/scripts"); import fitas as f
  tr = f.trilho_na_superficie(["Corpo"], pontos, direcao, largura=f.mm(25))   # pontos fora da peça
  fita = f.Fita("Fita da alça", tr, largura=f.mm(25))
  fita.ir(0).argola_d(60).triglide(120).volta_fim(200).tecer()
  assert not f.conferir(fita)                                  # vazio = nada se atravessa

Unidade interna: 1 u = 1/600 m (1,67 mm). As folgas foram ajustadas nela: use mm() para converter.
Só precisa do numpy que já vem no Blender (testado no 5.3).
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

U = 1 / 600.0
TH = 1.4              # espessura da fita (2,3 mm: 10-15% acima da real, para ler na câmera do jogo)
CAMADA = TH + .12     # distância entre duas camadas encostadas
FOLGA = .45           # ar entre fita e barra; menos que .3 some na suavização da curva
R_BARRA = 1.15        # raio das barras de plástico
H_BARRA = .75 + TH / 2 + R_BARRA + .15   # altura do centro da barra sobre o trilho
COLECAO = "Fitas e ferragens"
MATERIAIS = {"Fita": (.09, .085, .075), "Plástico": (.03, .028, .026), "Metal": (.45, .42, .36), "Costura": (.2, .18, .15)}


def mm(x):
    return x / 1000 / U


# ------------------------------------------------------------ matemática
def rad(a): return math.radians(a)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def degrau(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)
def comprimento(P): return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
def tangentes(P, fechado=False):
    return unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if fechado else unit(np.gradient(P, axis=0))
def curva(pontos, n=80):
    """Catmull-Rom por pontos de controle, reamostrada por comprimento."""
    p = np.array(pontos, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); out = []
    for i in range(len(p) - 1):
        a, b, c, d = q[i:i+4]; t = np.linspace(0, 1, 24, endpoint=(i == len(p)-2))[:, None]
        out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    P = np.vstack(out); s = comprimento(P); t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, P[:, k]) for k in range(3)], -1)


# ------------------------------------------------------------ malhas
def colecao():
    c = bpy.data.collections.get(COLECAO)
    if not c:
        c = bpy.data.collections.new(COLECAO); bpy.context.scene.collection.children.link(c)
    return c
def material(nome):
    m = bpy.data.materials.get(nome)
    if not m:
        m = bpy.data.materials.new(nome); cor = MATERIAIS.get(nome, (.1, .1, .1)) + (1,); m.diffuse_color = cor
        if not m.node_tree: m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = cor; b.inputs["Roughness"].default_value = .35 if nome == "Metal" else .7; b.inputs["Metallic"].default_value = float(nome == "Metal")
        if nome == "Fita":   # nervuras do nylon: listras atravessadas a cada 3 mm, pela UV no comprimento
            t = m.node_tree; uv = t.nodes.new("ShaderNodeTexCoord"); xyz = t.nodes.new("ShaderNodeSeparateXYZ"); k = t.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 2*math.pi/.003
            sen = t.nodes.new("ShaderNodeMath"); sen.operation = "SINE"; rel = t.nodes.new("ShaderNodeBump"); rel.inputs["Strength"].default_value = .5; rel.inputs["Distance"].default_value = .0007
            for x, y in ((uv.outputs["UV"], xyz.inputs[0]), (xyz.outputs["Y"], k.inputs[0]), (k.outputs[0], sen.inputs[0]), (sen.outputs[0], rel.inputs["Height"]), (rel.outputs[0], b.inputs["Normal"])): t.links.new(x, y)
    return m
def objeto(nome, V, F, mat, uv=None, liso=60, chanfro=0):
    velho = bpy.data.objects.get(nome)
    if velho:
        me = velho.data; bpy.data.objects.remove(velho)
        if me and me.users == 0: bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(nome); me.from_pydata((np.asarray(V, float) * U).tolist(), [], [tuple(int(i) for i in f) for f in F])
    if uv is not None: me.uv_layers.new(name="UVMap").uv.foreach_set("vector", np.asarray(uv, np.float32).ravel())
    me.update(); me.validate(); me.shade_smooth(); me.set_sharp_from_angle(angle=rad(liso)); me.materials.append(material(mat))
    o = bpy.data.objects.new(nome, me); colecao().objects.link(o)
    if chanfro:
        m = o.modifiers.new("Chanfro", "BEVEL"); m.width = chanfro * U; m.segments = 2; m.limit_method = "ANGLE"; m.angle_limit = rad(40)
    return o
class Pecas:
    """Junta várias peças numa malha só."""
    def __init__(s): s.V = []; s.F = []; s.n = 0
    def mais(s, V, F): s.F += [tuple(int(i)+s.n for i in f) for f in F]; s.V.append(np.asarray(V, float)); s.n += len(V)
    def criar(s, nome, mat, **k): return objeto(nome, np.vstack(s.V), s.F, mat, **k)
def varrer(P, W, perfil, lu, lh, fechado=False):
    P = np.asarray(P, float); n = len(P); T = tangentes(P, fechado); N = unit(np.cross(np.broadcast_to(W, P.shape), T)); W = unit(np.cross(T, N)); m = len(perfil)
    V = (P[:, None] + W[:, None]*(perfil[None, :, :1]*lu) + N[:, None]*(perfil[None, :, 1:]*lh)).reshape(-1, 3)
    s = comprimento(np.vstack([P, P[:1]])); volta = np.vstack([perfil, perfil[:1]]) * [lu, lh]; per = comprimento(volta); F = []; uv = []
    for i in range(n if fechado else n-1):
        k = (i+1) % n
        for j in range(m):
            l = (j+1) % m; F.append((i*m+j, k*m+j, k*m+l, i*m+l)); uv += [(per[j], s[i]), (per[j], s[i+1]), (per[j+1], s[i+1]), (per[j+1], s[i])]
    if not fechado:
        F += [tuple(range(m)), tuple(range((n-1)*m, n*m))[::-1]]; uv += [tuple(q) for q in perfil*[lu, lh]] + [tuple(q) for q in (perfil*[lu, lh])[::-1]]
    return V, F, np.array(uv) * U
def retangulo(rx, ry, k=3):
    out = []
    for cx, cy, a0 in ((1-rx, 1-ry, 0), (-1+rx, 1-ry, 90), (-1+rx, -1+ry, 180), (1-rx, -1+ry, 270)):
        out += [(cx+rx*math.cos(rad(a)), cy+ry*math.sin(rad(a))) for a in np.linspace(a0, a0+90, k)]
    return np.array(out)
def tubo(P, r, cima, n=10):
    P = np.asarray(P, float); T = tangentes(P, True); W = unit(np.cross(np.broadcast_to(cima, T.shape), T))
    a = np.linspace(0, 2*math.pi, n, endpoint=False); return varrer(P, W, np.stack([np.cos(a), np.sin(a)], -1), r, r, True)
def caixa(c, eixos, dim, r=.8, n=4):
    """Bloco arredondado em quads; eixos = 3 vetores, dim = 3 medidas."""
    dim = np.array(dim, float)/2; rr = np.minimum(r/dim, .98); g = np.arange(n+1); I, J, K = np.meshgrid(g, g, g, indexing="ij")
    b = (I == 0)|(I == n)|(J == 0)|(J == n)|(K == 0)|(K == n); idx = -np.ones_like(I); idx[b] = np.arange(b.sum()); p = np.stack([I[b], J[b], K[b]], -1)/n*2-1
    q = np.clip(p, -(1-rr), 1-rr); d = (p-q)/rr; L = np.linalg.norm(d, axis=1, keepdims=True); p = np.where(L > 1e-6, q+rr*d/np.maximum(L, 1e-6), p); F = []
    for a, inv in ((idx[0], 1), (idx[n], 0), (idx[:, 0], 0), (idx[:, n], 1), (idx[:, :, 0], 1), (idx[:, :, n], 0)):
        f = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4); F += (f[:, ::-1] if inv else f).tolist()
    A = unit(np.array(eixos, float))
    if np.linalg.det(A) < 0: F = [f[::-1] for f in F]
    return np.asarray(c)+(p*dim)@A, F
def placa(contorno, c, eixos, esp):
    A = unit(np.array(eixos, float)); q = np.array(contorno, float); n = len(q); topo = np.asarray(c)+q@A[:2]+A[2]*esp/2
    F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]
    area = sum(q[i, 0]*q[(i+1) % n, 1]-q[(i+1) % n, 0]*q[i, 1] for i in range(n))
    if area*np.dot(np.cross(A[0], A[1]), A[2]) < 0: F = [f[::-1] for f in F]
    return np.vstack([topo, topo-A[2]*esp]), F


# ------------------------------------------------------------ trilho
class Trilho:
    """Linha de referência com normal. A fita é desenhada em (s, h): s = distância no trilho, h = altura sobre ele."""
    def __init__(s, C, N):
        C = np.asarray(C, float); N = np.broadcast_to(np.asarray(N, float), C.shape); a = comprimento(C); t = np.linspace(0, a[-1], max(8, int(a[-1])))
        f = lambda Q: np.stack([np.interp(t, a, Q[:, k]) for k in range(3)], -1)
        s.C = f(C); s.T = tangentes(s.C); N = f(N); s.N = unit(N-s.T*(N*s.T).sum(-1, keepdims=True)); s.W = unit(np.cross(s.T, s.N)); s.S = comprimento(s.C); s.L = s.S[-1]
    def _i(s, Q, x): return np.stack([np.interp(x, s.S, Q[:, k]) for k in range(3)], -1)
    def p(s, x, h=0., w=0.):
        x, h, w = (np.asarray(v, float) for v in (x, h, w)); fora = np.where(x < 0, x, np.where(x > s.L, x-s.L, 0))
        return s._i(s.C, x)+s._i(s.T, x)*fora[..., None]+s._i(s.N, x)*h[..., None]+s._i(s.W, x)*w[..., None]
    def quadro(s, x): return s.p(x), unit(s._i(s.T, x)), unit(s._i(s.W, x)), unit(s._i(s.N, x))
    def perto(s, ponto): return float(s.S[np.argmin(np.linalg.norm(s.C-np.asarray(ponto, float), axis=1))])
    def reto(s, a, b):
        """Aplaina o trecho [a, b]: ferragem é rígida, então a fita passa reta por ela. Levanta o necessário para não afundar."""
        i, j = np.searchsorted(s.S, [max(a, 0), min(b, s.L)]); j = min(j, len(s.S)-1)
        if j-i < 2: return s
        t = ((s.S[i:j+1]-s.S[i])/(s.S[j]-s.S[i]))[:, None]; n = unit(s.N[i:j+1].mean(0)); L = s.C[i]*(1-t)+s.C[j]*t; sobe = max(0, ((s.C[i:j+1]-L)@n).max())
        C = s.C.copy(); N = s.N.copy(); C[i:j+1] = L+n*sobe; N[i:j+1] = n
        for m in list(range(max(i-14, 0), i))+list(range(j+1, min(j+15, len(C)))):
            u = float(degrau(0, 14, 14-(i-m if m < i else m-j))); C[m] = C[m]+n*sobe*u; N[m] = unit(N[m]*(1-u)+n*u)
        return Trilho(C, N)
def trilho_na_superficie(nomes, pontos, direcao, largura=15., tensao=20, folga=.1, n=None):
    """Projeta uma linha (em u, fora da peça) sobre os objetos, apoiando o centro e as duas bordas da fita.
    tensao = quanto a fita faz ponte sobre os vales."""
    P = curva(pontos, n or max(30, int(comprimento(np.array(pontos, float))[-1]/2))); D = unit(np.broadcast_to(np.asarray(direcao, float), P.shape)); dg = bpy.context.evaluated_depsgraph_get(); arv = []
    for nome in nomes:
        o = bpy.data.objects[nome].evaluated_get(dg); me = o.to_mesh(); arv.append(BVHTree.FromPolygons([tuple((o.matrix_world@v.co)/U) for v in me.vertices], [tuple(f.vertices) for f in me.polygons])); o.to_mesh_clear()
    lado = unit(np.cross(tangentes(P), -D)); t = np.full((len(P), 3), np.nan); passo = largura/2
    for i in range(len(P)):
        for k in range(3):
            d = [r[3] for r in (a.ray_cast(Vector(P[i]+lado[i]*passo*(k-1)), Vector(D[i])) for a in arv) if r[0] is not None]
            if d: t[i, k] = min(d)
    if np.isnan(t[:, 1]).all(): raise ValueError(f"nenhum raio acertou {nomes}: confira os pontos (em u, use mm()) e a direção {direcao}")
    x = np.arange(len(P)); ok = ~np.isnan(t[:, 1]); t[:, 1] = np.interp(x, x[ok], t[ok, 1])
    for k in (0, 2):   # borda fora da peça (ou longe demais): acompanha o centro
        solta = np.isnan(t[:, k])|(t[:, k]-t[:, 1] > passo); t[solta, k] = t[solta, 1]
    t0 = t.copy()
    for _ in range(tensao): t[1:-1] = np.minimum((t[:-2]+2*t[1:-1]+t[2:])/4, t0[1:-1])
    centro = np.minimum(t[:, 1], (t[:, 0]+t[:, 2])/2); C = P+D*(centro-folga)[:, None]; W = lado*2*passo+D*(t[:, 2]-t[:, 0])[:, None]; N = unit(np.cross(W, tangentes(C)))
    for _ in range(8): N[1:-1] = unit(N[:-2]+2*N[1:-1]+N[2:])
    return Trilho(C, N)
def arco(s0, h0, R, a0, a1):
    """Volta em torno de uma barra em (s0, h0). 0° = +s, 90° = +h."""
    return [(s0+R*math.cos(rad(a)), h0+R*math.sin(rad(a))) for a in np.linspace(a0, a1, max(4, int(abs(a1-a0)/15)+1))]


# ------------------------------------------------------------ fita
class Fita:
    """UMA tira contínua. Encadeie os passos na ordem em que a fita passa; tecer() cria a malha, as ferragens e as costuras.
    As distâncias s são do trilho original."""
    def __init__(s, nome, trilho, largura=15.):
        s.nome = nome; s.tr = trilho; s.w = float(largura); s.q = []; s.fer = []; s.pts = []; s.ferragens = []; s.obj = None
    def _reserva(s, a, b):
        s.tr = s.tr.reto(a, b)
    def ir(s, x, h=.75, w=0.):
        s.q.append((x, h, w)); return s
    def _pts(s, *p): s.q += [(a[0], a[1], a[2] if len(a) > 2 else 0.) for a in p]
    def _f(s, sufixo, fn): s.fer.append((f"{s.nome} - {sufixo}", fn)); return s
    def argola_d(s, x):
        """Prega costurada com a barra reta da argola D presa dentro; a fita segue por baixo da argola."""
        s._reserva(x-20, x+16); R = 1.2+TH/2+FOLGA; h1 = .75; h2 = h1+CAMADA; h3 = h2+CAMADA; hc = h2+R
        s._pts((x-19, h1), (x-14.5, h3), (x-9.5, h3+.1), (x-3, hc+R-.35), *arco(x, hc, R, 90, -90), (x-3, h2), (x-11, h2), *arco(x-11, h1+CAMADA/2, CAMADA/2, 90, 270), (x-8, h1), (x+8, h1)); s.pts += [(x-10, h3+.1), (x-11.5, h3+.1)]
        def monta(nome, tr, w):
            c, T, W, N = tr.quadro(x); a = w/2+3.4; k = 2.6
            q = [(v, 0.) for v in np.linspace(-a+k, a-k, 9)]+[(a-k+k*math.sin(t), k-k*math.cos(t)) for t in np.linspace(.2, math.pi/2, 6)]+[(a*math.cos(t), 3+a*.95*math.sin(t)) for t in np.linspace(.06, math.pi-.06, 24)]+[(-a+k-k*math.sin(t), k-k*math.cos(t)) for t in np.linspace(math.pi/2, .2, 6)]
            V, F, uv = tubo([c+W*u+T*v+N*(hc-(hc-2.75)*float(degrau(1.5, 13, v))) for u, v in q], 1.15, N); return [objeto(nome, V, F, "Metal", uv)]
        return s._f("argola D", monta)
    def triglide(s, x, metal=False):
        """Trava ou regulador de 3 barras: por baixo da moldura, por cima da barra do meio, por baixo da moldura."""
        s._reserva(x-12, x+12)
        if metal: s._pts((x-8.6, .75), (x-5.8, .9), (x-1.8, 4.05), (x, 4.5), (x+1.8, 4.05), (x+5.8, .9), (x+8.6, .75))
        else: s._pts((x-8.7, .75), (x-5.7, 1.25), (x-2.9, 4.3), (x-1.2, 4.9), (x+1.2, 4.9), (x+2.9, 4.3), (x+5.7, 1.25), (x+8.7, .75))
        def monta(nome, tr, w):
            c, T, W, N = tr.quadro(x); P = Pecas()
            if metal:
                c = c+N*(.75+TH/2+.95+.15); trilhos(P, c, T, W, N, -8.2, 8.2, w, 1.8, 1.8)
                for u, l in ((-7.3, .9), (0, 1.), (7.3, .9)): barra(P, c, T, W, N, u, w+3, .85, l)
                return [P.criar(nome, "Metal", chanfro=.2)]
            c = c+N*H_BARRA; trilhos(P, c, T, W, N, -10.2, 10.2, w, 2.6, 3.6); barra(P, c, T, W, N, -8.7, w+3, 1.15, 1.65); barra(P, c, T, W, N, 8.7, w+3, 1.15, 1.65); barra(P, c, T, W, N, 0, w+2.5, .9, 2.2, .1)
            return [P.criar(nome, "Plástico")]
        return s._f("regulador" if metal else "trava", monta)
    def slide(s, x):
        """Fivela metálica com lingueta: por baixo da borda, sobe na janela, por baixo da barra central, por cima da última."""
        s._reserva(x-16, x+16); s._pts((x-11.4, .75), (x-8.6, .85), (x-5, 2.4), (x-1.5, .85), (x+1.5, .85), (x+8.8, 4.05), (x+11, 4.5), (x+13.2, 3.95), (x+19, .75))
        def monta(nome, tr, w):
            c, T, W, N = tr.quadro(x); c = c+N*(.75+TH/2+.8+.26); P = Pecas(); trilhos(P, c, T, W, N, -11, 12, w, 1.7, 1.7); e = w/2
            for u, l in ((-10, .9), (0, .95), (11, .85)): barra(P, c, T, W, N, u, w+2.8, .8, l)
            P.mais(*placa([(-.84*e, -9.6), (.84*e, -9.6), (.74*e, -11.8), (.46*e, -14), (.17*e, -15), (-.17*e, -15), (-.46*e, -14), (-.74*e, -11.8)], c+N*.1, (W, T, N), 1.3)); return [P.criar(nome, "Metal", chanfro=.3, liso=35)]
        return s._f("fivela metálica", monta)
    def argola(s, x):
        """Argola retangular: por baixo da primeira barra, por cima da segunda."""
        s._reserva(x-8, x+10); s._pts((x-5, .75), (x-2.4, .95), (x+2.2, 4.15), (x+4, 4.6), (x+6, 4.05), (x+12, .75))
        def monta(nome, tr, w):
            c, T, W, N = tr.quadro(x); c = c+N*(.75+TH/2+.95+.16); a = 4.; b = w/2+2.6; k = 3.; q = []
            for cx, cy, g in ((a-k, b-k, 0), (-a+k, b-k, 90), (-a+k, -b+k, 180), (a-k, -b+k, 270)): q += [(cx+k*math.cos(rad(t)), cy+k*math.sin(rad(t))) for t in np.linspace(g, g+90, 7)]
            V, F, uv = tubo([c+T*u+W*v for u, v in q], .95, N); return [objeto(nome, V, F, "Metal", uv)]
        return s._f("argola", monta)
    def volta_fim(s, x, sobra=20., alt=0.):
        """Ponta fixa: passa por baixo da barra em x, dá a volta e retorna por cima, costurada. A barra vem da ferragem (engate)."""
        s._reserva(x-14, x+4); R = R_BARRA+TH/2+FOLGA; hb = H_BARRA+alt
        s._pts((x-6, .75), (x-1, hb-R), *arco(x, hb, R, -90, 90), (x-5, hb+R-.5), (x-10, .75+CAMADA), (x-sobra, .75+CAMADA)); s.pts += [(x-10.5, .75+CAMADA), (x-sobra+1.5, .75+CAMADA)]; return s
    def volta_regulavel(s, x, ponta=45., alt=0.):
        """Ponta regulável: por baixo da moldura, volta na barra em x, retorna por cima e sai como ponta solta."""
        s._reserva(x-13, x+4); R = R_BARRA+TH/2+FOLGA; hb = H_BARRA+alt; o = x-6.5; b = hb-H_BARRA
        s._pts((o-6, 0.), (o, -.75+b), (x-3, hb-R), *arco(x, hb, R, -90, 90), (x-2.7, hb+R-1.5), (o+1.9, .95+b), (o, .76+b), (o-5, CAMADA), (x-ponta, CAMADA)); return s
    def tecer(s, costura=True):
        """Suaviza, reduz pontos nas retas e varre o perfil. Resultado: uma malha só, com UV contínua no comprimento."""
        if len(s.q) < 2: raise ValueError(f"{s.nome}: a fita precisa de pelo menos dois pontos")
        q = np.array(s.q, float); a = comprimento(q); ok = np.r_[True, np.diff(a) > 1e-4]; q, a = q[ok], a[ok]; t = np.linspace(0, a[-1], int(a[-1]/.45)+2); q = np.stack([np.interp(t, a, q[:, k]) for k in range(3)], -1)
        for _ in range(4): q[1:-1] = (q[:-2]+2*q[1:-1]+q[2:])/4
        P = s.tr.p(q[:, 0], q[:, 1], q[:, 2]); W = s.tr._i(s.tr.W, q[:, 0]); T = tangentes(P); fica = [0]; ang = d = 0
        for i in range(1, len(P)-1):
            ang += math.degrees(math.acos(float(np.clip(T[i]@T[i-1], -1, 1)))); d += .45
            if ang > 9 or d > 3.2: fica.append(i); ang = d = 0
        fica.append(len(P)-1); P, W = P[fica], W[fica]; T = tangentes(P); N = unit(np.cross(W, T)); W = unit(np.cross(T, N)); r = min(.9, 1.8/s.w)
        V, F, uv = varrer(P, W, retangulo(r, .9), s.w/2, TH/2); s.obj = objeto(s.nome, V, F, "Fita", uv); s.ferragens = [o for nome, fn in s.fer for o in fn(nome, s.tr, s.w)]
        if costura:
            C = Pecas()
            for e in (-.82, .82):
                for k in (1, -1): pontos_costura(C, P+W*e*s.w/2+N*k*TH/2, N*k)
            for x, h in s.pts:
                c, _, Wx, Nx = s.tr.quadro(x); l = np.linspace(-s.w/2+1, s.w/2-1, 9)[:, None]; pontos_costura(C, c+Nx*(h+TH/2)+Wx*l, np.tile(Nx, (9, 1)), 1.7, .9)
            C.criar("Costura "+s.nome, "Costura")
        return s
def pontos_costura(C, P, N, ln=2.1, vao=1.4, r=.26):
    a = comprimento(P); k = max(1, int(a[-1]/(ln+vao))); f = lambda x, Q: np.array([np.interp(x, a, Q[:, c]) for c in range(3)])
    for i in range(k):
        t = (i+.5)*a[-1]/k; p0, p1 = f(t-ln/2, P), f(t+ln/2, P); n = unit(f(t, N)); T = unit(p1-p0); W = np.cross(n, T); c = (p0+p1)/2+n*.08; h = np.linalg.norm(p1-p0)/2
        C.mais([c-T*h, c-T*h*.6+W*r, c-T*h*.6+n*r, c-T*h*.6-W*r, c+T*h*.6+W*r, c+T*h*.6+n*r, c+T*h*.6-W*r, c+T*h], [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3), (4, 7, 5), (5, 7, 6), (0, 3, 1), (1, 3, 6, 4), (4, 6, 7)])


# ------------------------------------------------------------ ferragens
def barra(P, c, T, W, N, u, w, r=R_BARRA, lar=None, h=0.): P.mais(*caixa(c+T*u+N*h, (W, T, N), (w, (lar or r)*2, r*2), min(r, .95)))
def trilhos(P, c, T, W, N, u0, u1, w, g, al):
    for k in (1, -1): P.mais(*caixa(c+T*(u0+u1)/2+W*k*(w/2+g/2+.8), (W, T, N), (g, abs(u1-u0), al), .9))
def engate(nome, c, T, W, N, w, a=14., b=14., tipo_a="escada", tipo_b="escada", esp=5.2):
    """Fivela de engate rápido com vãos abertos. c = centro no plano das barras; corpo vai de -a a +b em T.
    'barra' = ponta fixa (volta_fim em -a-5 / b+5); 'escada' = regulável (volta_regulavel nas mesmas barras)."""
    c, T, W, N = (np.asarray(v, float) for v in (c, T, W, N)); P = Pecas(); H = w/2+3.2; m = (b-a)/2+(a+b)*.12; r = (a+b)*.23; f = H*.36
    lado = lambda k: [(k*(H-f*math.sin(t)), m-r*math.cos(t)) for t in np.linspace(0, math.pi, 12)]
    P.mais(*placa([(-H+1.2, -a), (H-1.2, -a), (H, -a+1.2)]+lado(1)+[(H, b-1.2), (H-1.2, b), (-H+1.2, b), (-H, b-1.2)]+lado(-1)[::-1]+[(-H, -a+1.2)], c, (W, T, N), esp))
    for k in (1, -1): P.mais(*caixa(c+T*m+W*k*(H-f*.62), (W, T, N), (f*.95, r*1.5, esp*.6), 1.3))
    P.mais(*caixa(c+T*(-a+(a+b)*.3)+N*esp*.5, (W, T, N), (w*.62, (a+b)*.3, .9), .4))
    for u, k, t in ((-a, -1, tipo_a), (b, 1, tipo_b)):
        trilhos(P, c, T, W, N, u-k*1.5, u+k*((5 if t == "barra" else 11.5)+1.1), w, 2.4, 3.4); barra(P, c, T, W, N, u+k*5, w+2.5)
        if t != "barra": barra(P, c, T, W, N, u+k*11.5, w+3.5, 1.15, 1.35, .35)
    return P.criar(nome, "Plástico", chanfro=.45, liso=35)


# ------------------------------------------------------------ conferência
def _partes(o):
    V = [o.matrix_world@v.co for v in o.data.vertices]; viz = [[] for _ in V]
    for e in o.data.edges: a, b = e.vertices; viz[a].append(b); viz[b].append(a)
    dono = [-1]*len(V); grupos = []
    for i in range(len(V)):
        if dono[i] >= 0: continue
        dono[i] = len(grupos); pilha = [i]; g = []
        while pilha:
            v = pilha.pop(); g.append(v)
            for x in viz[v]:
                if dono[x] < 0: dono[x] = dono[i]; pilha.append(x)
        grupos.append(g)
    faces = [[] for _ in grupos]
    for f in o.data.polygons: faces[dono[f.vertices[0]]].append(tuple(f.vertices))
    for g, fs in zip(grupos, faces):
        m = {v: k for k, v in enumerate(g)}; c = [V[v] for v in g]; yield c, BVHTree.FromPolygons(c, [[m[v] for v in f] for f in fs])
def _dentro(arv, p):
    """Conta cruzamentos em 3 direções: um raio só dá falso positivo quando passa rente a uma aresta."""
    for d in ((.3713, .5571, .7427), (-.6124, .3536, .7071), (.2673, -.8018, .5345)):
        d = Vector(d).normalized(); q = Vector(p); n = 0
        for _ in range(60):
            r = arv.ray_cast(q, d)
            if r[0] is None: break
            n += 1; q = r[0]+d*1e-6
        if n % 2 == 0: return False
    return True
def penetracao(fita, peca):
    """Profundidade máxima, em mm, em que um objeto entra no outro. Mede vértices e meio de arestas dos dois lados."""
    a, b = (bpy.data.objects[o] if isinstance(o, str) else o for o in (fita, peca)); V = [a.matrix_world@v.co for v in a.data.vertices]; pts = V+[(V[e.vertices[0]]+V[e.vertices[1]])/2 for e in a.data.edges]
    A = BVHTree.FromPolygons(V, [tuple(f.vertices) for f in a.data.polygons]); pior = 0.
    for c, arv in _partes(b):
        lo = np.min(c, 0); hi = np.max(c, 0)
        for p in pts:
            if all(lo[k] <= p[k] <= hi[k] for k in range(3)) and _dentro(arv, p): pior = max(pior, arv.find_nearest(p)[3])
        for p in c:
            if _dentro(A, p): pior = max(pior, A.find_nearest(p)[3])
    return pior*1000
def conferir(*fitas, extras=(), limite=.2):
    """Lista [(fita, peça, mm)] do que se atravessa mais que `limite` mm. extras = engates e outras peças que as fitas tocam."""
    ruim = []
    for f in fitas:
        for o in list(f.ferragens)+list(extras):
            d = penetracao(f.obj, o)
            if d > limite: ruim.append((f.nome, o if isinstance(o, str) else o.name, round(d, 2)))
    return ruim


# ------------------------------------------------------------ biblioteca
def biblioteca():
    """Uma amostra de cada ferragem com a fita passada. Devolve [(nome, fitas, extras)]."""
    z = np.array([0, 0, 1.]); out = []
    def base(i, L=110): return Trilho(np.array([[t, -i*45., 0] for t in np.linspace(0, L, 60)]), z)
    for i, (nome, passo, w) in enumerate((("Argola D na prega", "argola_d", 16), ("Trava de 3 barras", "triglide", 16), ("Regulador metálico", "metal", 19), ("Fivela metálica com lingueta", "slide", 19), ("Argola retangular", "argola", 19))):
        f = Fita(nome, base(i), w).ir(0); (f.triglide(55, metal=True) if passo == "metal" else getattr(f, passo)(55)).ir(110).tecer(); out.append((nome, [f], []))
    for i, (nome, w, a, b, ta, tb) in enumerate((("Engate regulável dos dois lados", 20, 14, 14, "escada", "escada"), ("Engate fixo e regulável", 17, 14, 9, "barra", "escada")), 5):
        fs = []; c = np.array([110, -i*45., H_BARRA])
        for lado, d, t in (("A", a, ta), ("B", b, tb)):
            k = 1 if lado == "A" else -1; L = 105-d; tr = Trilho(np.array([[110-k*110+k*t_, -i*45., 0] for t_ in np.linspace(0, 110-d-3, 60)]), z); f = Fita(f"{nome} {lado}", tr, w).ir(0, .75 if t == "barra" else 0.)
            fs.append((f.volta_fim(L) if t == "barra" else f.volta_regulavel(L, 50)).tecer())
        out.append((nome, fs, [engate(nome+" - fivela", c, (1, 0, 0), (0, 1, 0), z, w, a, b, ta, tb)]))
    return out


def _main():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--biblioteca", required=True); ap.add_argument("--render"); a = ap.parse_args(sys.argv[sys.argv.index("--")+1:])
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    itens = biblioteca(); falhas = 0
    for nome, fs, ex in itens:
        r = conferir(*fs, extras=ex); falhas += len(r); print("FITA", "OK  " if not r else "ERRO", nome, r)
        c = bpy.data.collections.new(nome); bpy.context.scene.collection.children.link(c)
        for o in [o for f in fs for o in [f.obj, bpy.data.objects["Costura "+f.nome], *f.ferragens]]+ex: colecao().objects.unlink(o); c.objects.link(o)
        c.asset_mark(); c.asset_data.description = "Ferragem com a fita passada (fitas.py)"; c.asset_generate_preview() if hasattr(c, "asset_generate_preview") else None
    bpy.data.collections.remove(colecao()); bpy.ops.wm.save_as_mainfile(filepath=a.biblioteca); print("FITA salvo", a.biblioteca)
    if a.render:   # Cycles na CPU: funciona também em máquina sem tela
        s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 24; s.cycles.use_denoising = True; s.render.resolution_x = 1000; s.render.resolution_y = 1300
        w = bpy.data.worlds.new("Estúdio"); s.world = w; w.node_tree or setattr(w, "use_nodes", True); w.node_tree.nodes["Background"].inputs[0].default_value = (.8, .82, .85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
        sol = bpy.data.objects.new("Luz", bpy.data.lights.new("Luz", "SUN")); sol.data.energy = 3.5; sol.rotation_euler = (rad(40), rad(-25), 0); s.collection.objects.link(sol)
        cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = .52; cam.rotation_euler = (rad(33), 0, 0)
        cam.location = Vector((110*U, -135*U, 0))+Vector((0, -math.sin(rad(33)), math.cos(rad(33)))); s.render.filepath = a.render+"/biblioteca.png"; bpy.ops.render.render(write_still=True)
    sys.exit(1 if falhas else 0)


if __name__ == "__main__" and "--biblioteca" in sys.argv:
    _main()
