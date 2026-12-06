# Receita: mula de carga, com cangalha (art/modelos/personagens/mula_carga.glb).
# É a mesma mula da receita mula.py (lida daqui, sem copiar o código) mais a carga do desenho
# art/desenhos/personagens/mula.webp: manta, cangalha de madeira, bruacas de lona com correias e fivelas,
# fardo de lona em cima, pelego azul enrolado e a cilha. Tudo entra na peça "corpo" (vai junto com o lombo).
# No jogo: material "manta" recebe a cor da manta de cada mula.
import math
import os

from mathutils import Vector

_aqui = os.path.join(os.path.dirname(DESENHOS), "..", "blender", "oficina", "receitas", "personagens", "mula.py")
_aqui = os.path.normpath(_aqui)
exec(compile(open(_aqui, encoding="utf-8").read(), _aqui, "exec"), globals())

manta = F.material("manta", (0.55, 0.15, 0.10), rugosidade=0.95)
madeira = F.material("madeira_cangalha", (0.46, 0.31, 0.18), rugosidade=0.85)
lona = F.material("lona_bruaca", (0.64, 0.54, 0.37), rugosidade=1.0)
lona_escura = F.material("lona_bruaca_escura", (0.50, 0.41, 0.27), rugosidade=1.0)
correia = F.material("correia", (0.33, 0.20, 0.11), rugosidade=0.7)
fivela = F.material("fivela_carga", (0.60, 0.55, 0.45), rugosidade=0.35, metal=0.8)
pelego = F.material("pelego_azul", (0.22, 0.33, 0.47), rugosidade=1.0)
pelego_escuro = F.material("pelego_azul_escuro", (0.15, 0.22, 0.33), rugosidade=1.0)

# As mesmas seções do tronco da mula.py: (y, z do centro, raio x, raio z).
SECOES = [(-0.95, 1.13, 0.14, 0.2), (-0.84, 1.10, 0.26, 0.33), (-0.62, 1.10, 0.32, 0.38), (-0.3, 1.07, 0.34, 0.41),
          (0.05, 1.07, 0.35, 0.41), (0.35, 1.10, 0.34, 0.39), (0.62, 1.14, 0.33, 0.36), (0.83, 1.13, 0.26, 0.3),
          (0.95, 1.10, 0.13, 0.18)]
C = partes["corpo"]


def secao(y):
    for a, b in zip(SECOES, SECOES[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return tuple(a[k] + (b[k] - a[k]) * t for k in range(1, 4))
    return SECOES[-1][1:]


def no_corpo(y, ang, fora=0.0):
    """Ponto na pele da mula na fatia y, no ângulo `ang` (0 = em cima do lombo, 90° = lado esquerdo +X)."""
    zc, rx, rz = secao(y)
    a = math.radians(ang)
    return Vector((math.sin(a) * (rx + fora), y, zc + math.cos(a) * (rz + fora)))


def fazer_manta():
    ys = [-0.42 + 0.84 * k / 6 for k in range(7)]
    angs = [-78 + 156 * k / 10 for k in range(11)]
    vs = [tuple(no_corpo(y, a, 0.015)) for y in ys for a in angs]
    n = len(angs)
    fs = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(ys) - 1) for j in range(n - 1)]
    ob = F.malha("manta", vs, fs, manta)
    for p in ob.data.polygons:
        c = p.center
        zc, _, _ = secao(c.y)
        if p.normal.dot(Vector((c.x, 0, c.z - zc))) < 0:
            p.flip()
    C.append(ob)


def cangalha():
    # Dois arcos de madeira (frente e trás) sobre a manta, o X em cima do lombo e as tábuas dos lados.
    for y in (-0.3, 0.3):
        pts = [no_corpo(y, a, 0.05) for a in range(-70, 71, 14)]
        C.append(F.tubo("arco_cangalha", pts, [0.035] * len(pts), madeira, lados=6))
        topo = no_corpo(y, 0, 0.05)
        for s in (1, -1):
            C.append(F.tora("x_cangalha", topo + Vector((s * 0.16, 0, -0.05)), topo + Vector((-s * 0.09, 0, 0.2)), 0.028, madeira, lados=6))
    for s in (1, -1):
        for ang in (50, 72):
            a, b = no_corpo(-0.36, s * ang, 0.07), no_corpo(0.36, s * ang, 0.07)
            C.append(F.tora("tabua_cangalha", a, b, 0.03, madeira, lados=5))


def bruacas():
    for s in (1, -1):
        c = no_corpo(0.0, s * 80, 0.12) + Vector((0, 0, -0.02))
        b = F.caixa("bruaca", tuple(c), (0.2, 0.6, 0.46), lona, giro=(0, s * -10, 0), chanfro=0.04)
        F.bagunca(b, 0.012, semente=5 if s > 0 else 6)
        C.append(b)
        # tampa (aba) dobrada por cima, de lona mais escura
        C.append(F.caixa("tampa_bruaca", tuple(c + Vector((s * 0.115, 0, 0.12))), (0.03, 0.56, 0.24), lona_escura, giro=(0, s * -10, 0), chanfro=0.01))
        # bolso da frente
        C.append(F.caixa("bolso_bruaca", tuple(c + Vector((s * 0.115, 0, -0.1))), (0.04, 0.34, 0.17), lona, giro=(0, s * -10, 0), chanfro=0.015))


def correias():
    for s in (1, -1):
        c = no_corpo(0.0, s * 80, 0.12) + Vector((0, 0, -0.02))
        for y in (-0.17, 0.17):
            topo = c + Vector((s * 0.12, y, 0.25))
            baixo = c + Vector((s * 0.135, y, -0.12))
            C.append(F.caixa("correia", tuple((topo + baixo) / 2), (0.012, 0.045, (topo - baixo).length), correia, giro=(0, s * -10, 0)))
            C.append(F.caixa("fivela", tuple(c + Vector((s * 0.14, y, 0.0))), (0.014, 0.06, 0.05), fivela, giro=(0, s * -10, 0)))


def fardo():
    topo = no_corpo(0.05, 0, 0.19)
    f = F.esfera("fardo", tuple(topo), 1.0, lona, escala=(0.3, 0.4, 0.19), detalhe=2, suave=True)
    F.bagunca(f, 0.015, semente=8)
    C.append(f)
    for y in (-0.15, 0.22):   # cordas em volta do fardo
        pts = []
        for k in range(13):
            a = math.pi * k / 12
            pts.append(topo + Vector((math.cos(a) * 0.31, y, math.sin(a) * 0.2 - 0.01)))
        C.append(F.tubo("corda_fardo", pts, [0.016] * len(pts), correia, lados=4))


def pelego_enrolado():
    c = no_corpo(-0.36, 0, 0.2)
    C.append(F.tora("pelego", c + Vector((-0.36, 0, 0)), c + Vector((0.36, 0, 0)), 0.11, pelego, pelego_escuro, lados=12))
    for x in (-0.22, 0.22):
        C.append(F.tubo("amarra_pelego", [c + Vector((x, 0, 0)) + Vector((0, math.cos(a) * 0.118, math.sin(a) * 0.118)) for a in [math.tau * k / 10 for k in range(11)]], [0.012] * 11, correia, lados=4))


def cilha():
    # Cilha por baixo da barriga, de uma bruaca à outra.
    pts = [no_corpo(-0.2, a, 0.012) for a in range(70, 291, 20)]
    C.append(F.tubo("cilha", pts, [0.03] * len(pts), correia, lados=4))


PASSOS = PASSOS[:-1] + [
    ("a manta no lombo", fazer_manta),
    ("a cangalha de madeira", cangalha),
    ("as bruacas de lona", bruacas),
    ("as correias e as fivelas", correias),
    ("o fardo de lona amarrado em cima", fardo),
    ("o pelego azul enrolado", pelego_enrolado),
    ("a cilha por baixo da barriga", cilha),
] + PASSOS[-1:]
