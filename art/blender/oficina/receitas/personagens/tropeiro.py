# Receita: sapo tropeiro (art/modelos/personagens/tropeiro.glb).
# Desenho: art/desenhos/personagens/tropeiro.webp — chapéu de couro surrado, lenço-poncho ferrugem com
# franja, guaiaca (cinto largo) de fivela oval com coldre, pernas compridas e pés de sapo.
#
# Feito em PEÇAS separadas, uma por junta do esqueleto do jogo (npc/tropeiro.gd), que anima por código:
#   corpo (quadril, 0,80 m) · cabeca (pescoço, 1,44 m) · coxa_e/coxa_d (quadril, x ±0,11)
#   canela_e/canela_d (joelho, 0,40 m) · braco_e/braco_d (ombro, 1,32 m, x ±0,25)
# A direita do personagem fica no -X do Blender (ele olha para -Y).
# Materiais com nome "pele", "poncho", "chapeu" mudam de cor no jogo (cada tropeiro de um jeito).
import glob
import math
import os

import bpy
from mathutils import Vector

pele = F.material("pele", (0.42, 0.60, 0.25), rugosidade=0.6)
pele_clara = F.material("pele_clara", (0.72, 0.80, 0.45), rugosidade=0.6)
pinta = F.material("pele_pinta", (0.30, 0.45, 0.17), rugosidade=0.6)
boca = F.material("boca", (0.35, 0.08, 0.07))
lingua = F.material("lingua", (0.80, 0.38, 0.33))
olho = F.material("olho", (0.97, 0.95, 0.88), rugosidade=0.3)
pupila = F.material("pupila", (0.03, 0.03, 0.03), rugosidade=0.2)
chapeu = F.material("chapeu", (0.45, 0.28, 0.15), rugosidade=0.9)
fita = F.material("chapeu_fita", (0.24, 0.14, 0.07))
poncho = F.material("poncho", (0.55, 0.27, 0.13), rugosidade=0.95)
franja = F.material("poncho_franja", (0.42, 0.19, 0.09), rugosidade=0.95)
couro = F.material("couro", (0.40, 0.23, 0.12), rugosidade=0.7)
metal = F.material("metal", (0.70, 0.64, 0.52), rugosidade=0.35, metal=0.8)
cabo = F.material("cabo", (0.20, 0.14, 0.10))

QUADRIL, PESCOCO, JOELHO, OMBRO = 0.80, 1.44, 0.40, 1.32
partes = {k: [] for k in ("corpo", "cabeca", "coxa_e", "coxa_d", "canela_e", "canela_d", "braco_e", "braco_d")}
LADOS = (("d", -1.0), ("e", 1.0))   # direita do personagem = -X


def liso(ob):
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def desenho():
    imgs = sorted(glob.glob(os.path.join(DESENHOS, "tropeiro*.*")))
    if imgs:
        F.referencia(imgs[0], "frente", altura=2.1, x=1.4)


# ------------------------------------------------------------------ corpo

def barriga():
    c = partes["corpo"]
    c.append(F.esfera("tronco", (0, 0.0, 1.08), 0.22, pele, escala=(1.0, 0.85, 1.45), detalhe=3))
    c.append(F.esfera("barriga", (0, -0.06, 1.02), 0.19, pele_clara, escala=(0.95, 0.75, 1.25), detalhe=3))


def guaiaca():
    c = partes["corpo"]
    c.append(F.cilindro("guaiaca", (0, 0, 0.82), 0.215, 0.07, couro, lados=14, raio_topo=0.22))
    fivela = F.cilindro("fivela", (0, -0.2, 0.855), 0.055, 0.02, metal, lados=10, giro=(90, 0, 0))
    fivela.scale = (1.35, 1.0, 1.0)
    c.append(fivela)
    c.append(F.caixa("fivela_miolo", (0, -0.222, 0.855), (0.07, 0.01, 0.035), couro))


def coldres():
    c = partes["corpo"]
    for _, s in LADOS:
        x = s * 0.235
        c.append(F.caixa("coldre", (x, 0.0, 0.70), (0.06, 0.1, 0.2), couro, giro=(0, s * 8, 0), chanfro=0.01))
        c.append(F.tora("cabo_garrucha", (x, -0.02, 0.79), (x + s * 0.01, -0.06, 0.88), 0.022, cabo, lados=6))


def lenco_poncho():
    # Lenço-poncho dobrado em triângulo sobre os ombros: ponta na frente e atrás, franja na borda.
    n = 16
    topo, baixo = [], []
    for k in range(n):
        a = math.tau * k / n - math.pi / 2          # k=0 aponta para a frente (-Y)
        ca, sa = math.cos(a), math.sin(a)
        frente = max(0.0, -sa) ** 3                 # 1 na frente, 0 nos lados/atrás
        tras = max(0.0, sa) ** 3
        topo.append((ca * 0.15, sa * 0.13, 1.44))
        z = 1.16 - 0.24 * frente - 0.1 * tras
        r = 0.33 + 0.03 * frente
        baixo.append((ca * r, sa * r * 0.85, z))
    verts = topo + baixo
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    ob = F.malha("lenco_poncho", verts, faces, poncho)
    bm_fora(ob)
    partes["corpo"].append(ob)
    # Franja: fiapos pendurados na borda.
    fv, ff = [], []
    for k in range(n):
        a, b = Vector(baixo[k]), Vector(baixo[(k + 1) % n])
        for j in range(4):
            p = a.lerp(b, (j + 0.5) / 4)
            o = Vector((p.x, p.y, 0)).normalized() * 0.012
            i = len(fv)
            fv += [tuple(p - o * 0.2), tuple(p + Vector((0, 0, -0.07)) + o), tuple(p + Vector((0.012, 0.012, 0)))]
            ff.append((i, i + 1, i + 2))
    partes["corpo"].append(F.malha("franja", fv, ff, franja))


def bm_fora(ob):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


# ------------------------------------------------------------------ cabeça

def cabeca():
    c = partes["cabeca"]
    c.append(F.esfera("cranio", (0, 0.0, 1.6), 0.25, pele, escala=(1.32, 1.08, 0.84), detalhe=3))
    c.append(F.esfera("queixo", (0, -0.08, 1.49), 0.22, pele_clara, escala=(1.3, 1.0, 0.55), detalhe=3))


def _cara_y(x, z):
    """Onde fica a pele da frente da cara (y) no ponto (x, z): crânio e queixo são elipsoides."""
    melhor = 0.0
    for (cy, cz), (rx, ry, rz) in (((0.0, 1.6), (0.33, 0.27, 0.21)), ((-0.08, 1.49), (0.286, 0.22, 0.121))):
        q = 1.0 - (x / rx) ** 2 - ((z - cz) / rz) ** 2
        if q > 0:
            melhor = min(melhor, cy - ry * math.sqrt(q))
    return melhor - 0.004


def _faixa(nome, xs, z_cima, z_baixo, mat, afasta=0.0, linhas=5):
    """Pedaço da cara (boca, língua) entre duas curvas, dividido em linhas para seguir a curva da pele."""
    vs, fs = [], []
    for x in xs:
        for j in range(linhas + 1):
            z = z_cima(x) + (z_baixo(x) - z_cima(x)) * j / linhas
            vs.append((x, _cara_y(x, z) - afasta, z))
    n = linhas + 1
    for k in range(len(xs) - 1):
        for j in range(linhas):
            i = k * n + j
            fs.append((i, i + n, i + n + 1, i + 1))
    ob = F.malha(nome, vs, fs, mat)
    for poly in ob.data.polygons:      # todas viradas para a frente (-Y)
        if poly.normal.y > 0:
            poly.flip()
    ob.data.update()
    return ob


def boca_aberta():
    # Sorrisão aberto rente à cara: abertura escura em "D" com as pontas subindo, língua embaixo.
    c = partes["cabeca"]
    L = 0.23
    xs = [L * (k / 12 * 2 - 1) for k in range(13)]
    cima = lambda x: 1.552 + 0.03 * (x / L) ** 4
    baixo = lambda x: 1.552 + 0.03 * (x / L) ** 4 - 0.085 * math.sqrt(max(0.0, 1 - (x / L) ** 2))
    c.append(_faixa("boca", xs, cima, baixo, boca, afasta=0.009))
    Lg = 0.13
    xl = [Lg * (k / 8 * 2 - 1) for k in range(9)]
    base = lambda x: baixo(x) + 0.004
    topo = lambda x: base(x) + 0.045 * (1 - (x / Lg) ** 2)
    c.append(_faixa("lingua", xl, topo, base, lingua, afasta=0.014))
    c.append(F.esfera("narina_d", (-0.04, -0.262, 1.63), 0.012, boca, detalhe=1))
    c.append(F.esfera("narina_e", (0.04, -0.262, 1.63), 0.012, boca, detalhe=1))


def olhos():
    c = partes["cabeca"]
    for _, s in LADOS:
        x = s * 0.145
        c.append(F.esfera("olho_volta", (x, -0.1, 1.73), 0.09, pele, detalhe=2))
        c.append(F.esfera("olho", (x, -0.155, 1.745), 0.07, olho, detalhe=2))
        c.append(F.esfera("pupila", (x * 0.97, -0.215, 1.745), 0.033, pupila, detalhe=2))
        c.append(F.esfera("brilho", (x * 0.97 + 0.012, -0.243, 1.757), 0.009, olho, detalhe=1))


def pintas():
    c = partes["cabeca"]
    for k, (x, y, z) in enumerate(((0.16, 0.1, 1.73), (-0.18, 0.06, 1.7), (0.22, -0.02, 1.62), (-0.08, 0.17, 1.75), (0.05, 0.2, 1.68))):
        p = F.esfera("pinta%d" % k, (x, y, z), 0.028, pinta, escala=(1, 1, 0.4), detalhe=1)
        p.rotation_euler = Vector((x, y, z - 1.6)).to_track_quat("Z", "Y").to_euler()
        c.append(p)


def chapeu_aba():
    # Aba larga de couro, mais levantada dos lados (como no desenho), com espessura.
    n, aneis = 24, (0.15, 0.27, 0.40)
    vs, fs = [], []
    for esp in (0.0, -0.018):
        for r in aneis:
            for k in range(n):
                a = math.tau * k / n
                ca, sa = math.cos(a), math.sin(a)
                sobe = 0.09 * abs(ca) ** 3 * ((r - aneis[0]) / (aneis[-1] - aneis[0])) ** 1.5
                vs.append((ca * r * 1.05, sa * r * 0.95, sobe + esp))
    def idx(lado, anel, k):
        return lado * len(aneis) * n + anel * n + k % n
    for anel in range(len(aneis) - 1):
        for k in range(n):
            fs.append((idx(0, anel, k), idx(0, anel, k + 1), idx(0, anel + 1, k + 1), idx(0, anel + 1, k)))
            fs.append((idx(1, anel, k), idx(1, anel + 1, k), idx(1, anel + 1, k + 1), idx(1, anel, k + 1)))
    for k in range(n):
        fs.append((idx(0, 2, k), idx(0, 2, k + 1), idx(1, 2, k + 1), idx(1, 2, k)))
    aba = F.malha("chapeu_aba", vs, fs, chapeu)
    bm_fora(aba)
    aba.location = (0, 0.07, 1.79)
    aba.rotation_euler = (math.radians(-12), 0, 0)
    partes["cabeca"].append(aba)


def chapeu_copa():
    c = partes["cabeca"]
    copa = F.esfera("chapeu_copa", (0, 0.08, 1.88), 0.16, chapeu, escala=(1.0, 1.05, 0.85), detalhe=2, suave=False)
    for v in copa.data.vertices:          # copa achatada em cima, com o vinco do meio (amassado)
        if v.co.z < -0.05:
            v.co.z = -0.05
        if v.co.z > 0.06:
            v.co.z = 0.06 + (v.co.z - 0.06) * 0.4 - 0.05 * math.exp(-(v.co.x / 0.05) ** 2)
    copa.data.update()
    F.bagunca(copa, 0.006, semente=3)
    copa.rotation_euler = (math.radians(-12), 0, 0)
    c.append(copa)
    fx = F.cilindro("chapeu_fita", (0, 0.075, 1.815), 0.162, 0.035, fita, lados=14)
    fx.rotation_euler = (math.radians(-12), 0, 0)
    c.append(fx)


# ------------------------------------------------------------------ pernas e pés

def coxas():
    for lado, s in LADOS:
        x = s * 0.11
        partes["coxa_" + lado].append(liso(F.tubo("coxa", [Vector((x, 0, QUADRIL + 0.02)), Vector((x * 1.05, -0.01, 0.6)), Vector((x, 0, JOELHO))], [0.085, 0.07, 0.058], pele, lados=8)))


def canelas():
    for lado, s in LADOS:
        x = s * 0.11
        c = partes["canela_" + lado]
        c.append(liso(F.tubo("canela", [Vector((x, 0, JOELHO)), Vector((x, 0.01, 0.22)), Vector((x, 0, 0.07))], [0.056, 0.048, 0.04], pele, lados=8)))
        c.append(F.esfera("joelho", (x, -0.005, JOELHO), 0.058, pele, detalhe=2))


def pes():
    for lado, s in LADOS:
        x = s * 0.11
        c = partes["canela_" + lado]
        tornozelo = Vector((x, -0.02, 0.05))
        c.append(F.esfera("calcanhar", tornozelo, 0.055, pele, escala=(1.1, 1.3, 0.6), detalhe=2))
        pontas = []
        for k, ang in enumerate((-38, -13, 13, 38)):
            a = math.radians(ang + s * 6)
            d = Vector((math.sin(a) * s * -1 if False else math.sin(a), -math.cos(a), 0))
            L = 0.2 + 0.04 * (1 - abs(ang) / 38)
            ponta = tornozelo + d * L + Vector((0, 0, -0.03))
            meio = tornozelo + d * L * 0.5 + Vector((0, 0, -0.012))
            c.append(liso(F.tubo("dedo", [tornozelo, meio, ponta], [0.026, 0.02, 0.017], pele, lados=6)))
            c.append(F.esfera("ponta_dedo", ponta, 0.026, pele_clara, escala=(1, 1, 0.7), detalhe=2))
            pontas.append(meio + Vector((0, 0, 0.002)))
        # membrana entre os dedos
        vs = [tuple(tornozelo + Vector((0, -0.02, -0.01)))] + [tuple(p) for p in pontas]
        c.append(F.malha("membrana", vs, [(0, k + 2, k + 1) for k in range(3)], pele_clara))


# ------------------------------------------------------------------ braços e mãos

def bracos():
    for lado, s in LADOS:
        om = Vector((s * 0.25, 0, OMBRO))
        d = Vector((s * 0.15, -0.05, -1.0)).normalized()
        cot = om + d * 0.24 + Vector((0, -0.03, 0))
        pulso = om + d * 0.44 + Vector((0, -0.02, 0))
        c = partes["braco_" + lado]
        c.append(liso(F.tubo("braco", [om, cot, pulso], [0.052, 0.044, 0.036], pele, lados=8)))
        c.append(F.esfera("ombro", om, 0.06, pele, detalhe=2))


def maos():
    for lado, s in LADOS:
        om = Vector((s * 0.25, 0, OMBRO))
        d = Vector((s * 0.15, -0.05, -1.0)).normalized()
        pulso = om + d * 0.44 + Vector((0, -0.02, 0))
        c = partes["braco_" + lado]
        palma = pulso + d * 0.04
        c.append(F.esfera("palma", palma, 0.045, pele, escala=(0.8, 1.0, 1.1), detalhe=2))
        for k, ang in enumerate((-35, -12, 12, 35)):
            a = math.radians(ang)
            dd = (d + Vector((0, math.sin(a) * 0.9, 0)) + Vector((s * math.cos(a) * 0.1, 0, 0))).normalized()
            ponta = palma + dd * 0.11
            c.append(liso(F.tubo("dedo_mao", [palma, palma + dd * 0.06, ponta], [0.016, 0.013, 0.011], pele, lados=5)))
            c.append(F.esfera("ponta_dedo_mao", ponta, 0.018, pele_clara, detalhe=1))


def juntar_pecas():
    for nome, lista in partes.items():
        if lista:
            F.juntar(nome, lista)


PASSOS = [
    ("procurando o seu desenho (tropeiro)", desenho),
    ("o corpo de sapo", barriga),
    ("a guaiaca com a fivela", guaiaca),
    ("os coldres dos dois lados", coldres),
    ("o lenço-poncho dobrado nos ombros, com franja", lenco_poncho),
    ("a cabeçona", cabeca),
    ("a boca aberta, rindo", boca_aberta),
    ("os olhos saltados", olhos),
    ("as pintas", pintas),
    ("a aba do chapéu de couro", chapeu_aba),
    ("a copa amassada e a fita", chapeu_copa),
    ("as coxas compridas", coxas),
    ("as canelas", canelas),
    ("os pés de sapo, com membrana", pes),
    ("os braços", bracos),
    ("as mãos de quatro dedos", maos),
    ("separando as peças por junta (para o jogo animar)", juntar_pecas),
]
