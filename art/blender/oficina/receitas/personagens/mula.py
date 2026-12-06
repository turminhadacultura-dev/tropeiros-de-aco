# Receita: mula (art/modelos/personagens/mula.glb).
# Desenho: art/desenhos/personagens/mula.webp — castanha, orelhas compridas, estrela branca em losango na
# testa, focinho claro, crina curta escura em pé, cabresto de couro e peitoral trançado.
#
# Em PEÇAS, uma por junta do esqueleto do jogo (npc/mule.gd), que anima o passo por código:
#   corpo · pescoco · cabeca · cauda · perna_de/dd/te/td (quadril, 0,95 m) · canela_de/dd/te/td (joelho, 0,48 m)
#   (d = dianteira, t = traseira; e/d no fim = esquerda/direita). A esquerda da mula fica no +X (ela olha para -Y).
# A pose é a de descanso do jogo: pescoço inclinado 0,75 rad para a frente e cabeça mais 1,35 rad.
# Materiais "pelo", "pelo_escuro", "focinho" mudam de cor no jogo (cada mula de um jeito).
import glob
import math
import os

from mathutils import Vector

pelo = F.material("pelo", (0.45, 0.31, 0.21), rugosidade=0.8)
escuro = F.material("pelo_escuro", (0.17, 0.11, 0.08), rugosidade=0.9)
focinho = F.material("focinho", (0.74, 0.62, 0.52), rugosidade=0.7)
estrela = F.material("estrela", (0.93, 0.90, 0.84), rugosidade=0.8)
orelha_dentro = F.material("orelha_dentro", (0.30, 0.20, 0.15), rugosidade=0.9)
casco = F.material("casco", (0.12, 0.09, 0.07), rugosidade=0.6)
olho = F.material("olho_mula", (0.16, 0.08, 0.04), rugosidade=0.15)
brilho = F.material("brilho_olho", (0.95, 0.92, 0.85), rugosidade=0.2)
couro = F.material("couro_cabresto", (0.30, 0.17, 0.09), rugosidade=0.7)
trancado = F.material("peitoral", (0.62, 0.50, 0.33), rugosidade=0.9)
metal = F.material("argola", (0.62, 0.58, 0.50), rugosidade=0.35, metal=0.8)

QUADRIL, JOELHO = 0.95, 0.48
PERNAS = {"de": (0.19, -0.52), "dd": (-0.19, -0.52), "te": (0.19, 0.55), "td": (-0.19, 0.55)}
PESC = Vector((0, -0.72, 1.22))
ND = Vector((0, -math.sin(0.75), math.cos(0.75)))          # direção do pescoço
NB = Vector((0, math.cos(0.75), math.sin(0.75)))           # "costas" do pescoço (lado da crina)
CAB = PESC + ND * 0.7                                      # base da cabeça (nuca)
HD = Vector((0, -math.sin(2.1), math.cos(2.1)))            # para onde aponta o focinho
HUP = Vector((0, math.cos(2.1), math.sin(2.1)))          # topo da cabeça (testa)
RABO = Vector((0, 0.86, 1.22))
partes = {k: [] for k in ["corpo", "pescoco", "cabeca", "cauda"] + ["perna_" + p for p in PERNAS] + ["canela_" + p for p in PERNAS]}


def liso(ob):
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def lofte(nome, secoes, mat, lados=12):
    """Corpo feito de anéis elípticos ao longo do Y: secoes = [(y, z_centro, raio_x, raio_z)]."""
    vs, fs = [], []
    for y, zc, rx, rz in secoes:
        for k in range(lados):
            a = math.tau * k / lados
            vs.append((math.cos(a) * rx, y, zc + math.sin(a) * rz))
    for i in range(len(secoes) - 1):
        for k in range(lados):
            a, b = i * lados + k, i * lados + (k + 1) % lados
            fs.append((a, b, b + lados, a + lados))
    for ponta, sinal in ((0, 1), (len(secoes) - 1, -1)):   # tampas
        y, zc, _, _ = secoes[ponta]
        c = len(vs)
        vs.append((0, y + sinal * -0.04, zc))
        for k in range(lados):
            a, b = ponta * lados + k, ponta * lados + (k + 1) % lados
            fs.append((c, b, a) if sinal > 0 else (c, a, b))
    ob = F.malha(nome, vs, fs, mat)
    _fora(ob)
    return liso(ob)


def _fora(ob):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


def achatar_x(ob, f):
    for v in ob.data.vertices:
        v.co.x *= f
    ob.data.update()
    return ob


def desenho():
    imgs = sorted(glob.glob(os.path.join(DESENHOS, "mula*.*")))
    if imgs:
        ref = F.referencia(imgs[0], "frente", altura=2.6, x=2.0)
        ref.location.y = 1.5


# ------------------------------------------------------------------ corpo

def tronco():
    partes["corpo"].append(lofte("tronco", [
        (-0.95, 1.13, 0.14, 0.2), (-0.84, 1.10, 0.26, 0.33), (-0.62, 1.10, 0.32, 0.38), (-0.3, 1.07, 0.34, 0.41),
        (0.05, 1.07, 0.35, 0.41), (0.35, 1.10, 0.34, 0.39), (0.62, 1.14, 0.33, 0.36), (0.83, 1.13, 0.26, 0.3),
        (0.95, 1.10, 0.13, 0.18)], pelo, lados=14))


def peitoral():
    # Peitoral trançado passando na frente do peito, preso dos lados.
    # pontos encostados no peito (calculados pelas seções do tronco, 2 cm para fora)
    pts = [Vector(p) for p in ((0.315, -0.6, 1.25), (0.30, -0.76, 1.12), (0.217, -0.9, 1.04), (0, -0.962, 1.02),
                               (-0.217, -0.9, 1.04), (-0.30, -0.76, 1.12), (-0.315, -0.6, 1.25))]
    ob = F.tubo("peitoral", pts, [0.028] * len(pts), trancado, lados=6)
    partes["corpo"].append(ob)
    for s in (1, -1):
        partes["corpo"].append(F.esfera("argola", (s * 0.315, -0.6, 1.25), 0.03, metal, detalhe=1))


# ------------------------------------------------------------------ pernas

def pernas():
    for nome, (x, y) in PERNAS.items():
        tras = nome.startswith("t")
        r0, r1 = (0.16, 0.08) if tras else (0.12, 0.07)
        topo = Vector((x, y, QUADRIL + 0.08))
        meio = Vector((x, y + (0.05 if tras else 0.0), 0.72))
        joelho = Vector((x, y, JOELHO))
        partes["perna_" + nome].append(liso(F.tubo("perna", [topo, meio, joelho], [r0, (r0 + r1) / 2, r1], pelo, lados=8)))


def canelas():
    for nome, (x, y) in PERNAS.items():
        c = partes["canela_" + nome]
        joelho = Vector((x, y, JOELHO))
        c.append(F.esfera("joelho", joelho, 0.075, pelo, detalhe=2))
        c.append(liso(F.tubo("canela", [joelho, Vector((x, y, 0.3)), Vector((x, y - 0.01, 0.14))], [0.06, 0.05, 0.05], pelo, lados=8)))
        c.append(F.esfera("boleto", (x, y - 0.015, 0.13), 0.062, pelo, detalhe=2))
        c.append(F.cilindro("casco", (x, y - 0.025, 0.0), 0.075, 0.1, casco, lados=10, raio_topo=0.062))


# ------------------------------------------------------------------ pescoço e crina

def pescoco():
    p0 = PESC - ND * 0.18
    pts = [p0, PESC + ND * 0.25, PESC + ND * 0.55, CAB + ND * 0.02]
    ob = liso(F.tubo("pescoco", pts, [0.27, 0.22, 0.17, 0.15], pelo, lados=12))
    partes["pescoco"].append(achatar_x(ob, 0.68))


def crina():
    # Crina curta e escura, em pé, do cocuruto até a cernelha.
    vs, fs = [], []
    n = 14
    for k in range(n + 1):
        t = k / n
        base = PESC + ND * (0.72 - 0.85 * t) + NB * (0.155 + 0.1 * t)
        alto = 0.09 + 0.02 * math.sin(k * 2.3)
        vs += [tuple(base - NB * 0.03), tuple(base + NB * alto + ND * 0.03 * (1 if k % 2 else -1))]
    for k in range(n):
        i = 2 * k
        fs.append((i, i + 2, i + 3, i + 1))
    for lado in (0.025, -0.025):    # duas faces (dos dois lados), levemente separadas
        ob = F.malha("crina", [(x + lado, y, z) for x, y, z in vs], fs if lado > 0 else [tuple(reversed(f)) for f in fs], escuro)
        partes["pescoco"].append(ob)


# ------------------------------------------------------------------ cabeça

def cabeca():
    c = partes["cabeca"]
    pts = [CAB - HD * 0.06, CAB + HD * 0.15, CAB + HD * 0.36, CAB + HD * 0.5]
    c.append(achatar_x(liso(F.tubo("cabeca", pts, [0.15, 0.155, 0.13, 0.115], pelo, lados=12)), 0.78))
    c.append(achatar_x(F.esfera("focinho", CAB + HD * 0.5 - HUP * 0.02, 0.125, focinho, detalhe=3), 0.85))
    for s in (1, -1):
        c.append(F.esfera("narina", CAB + HD * 0.6 + HUP * 0.03 + Vector((s * 0.045, 0, 0)), 0.02, escuro, detalhe=1))
    c.append(F.caixa("boca", tuple(CAB + HD * 0.55 - HUP * 0.095), (0.15, 0.012, 0.012), escuro, giro=(math.degrees(-0.52), 0, 0)))


def olhos():
    c = partes["cabeca"]
    for s in (1, -1):
        p = CAB + HD * 0.1 + HUP * 0.06 + Vector((s * 0.112, 0, 0))
        c.append(F.esfera("olho", p, 0.034, olho, detalhe=2))
        c.append(F.esfera("brilho", p + Vector((s * 0.022, -0.012, 0.012)), 0.008, brilho, detalhe=1))


def estrela_testa():
    # Estrela branca em losango na testa.
    c0 = CAB + HD * 0.14 + HUP * 0.158
    lx = Vector((0.045, 0, 0))
    vs = [tuple(c0 - HD * 0.065), tuple(c0 + lx), tuple(c0 + HD * 0.08), tuple(c0 - lx)]
    ob = F.malha("estrela", vs, [(0, 1, 2, 3)], estrela)
    for p in ob.data.polygons:
        if p.normal.dot(HUP) < 0:
            p.flip()
    partes["cabeca"].append(ob)


def orelhas():
    c = partes["cabeca"]
    for s in (1, -1):
        base = CAB - HD * 0.02 + HUP * 0.12 + Vector((s * 0.075, 0, 0))
        eixo = (HUP * 0.95 - HD * 0.25 + Vector((s * 0.28, 0, 0))).normalized()
        frente = (HD - eixo * HD.dot(eixo)).normalized()
        larg = eixo.cross(frente).normalized()
        L = 0.38
        fr, tr = [], []
        n = 6
        for k in range(n + 1):
            t = k / n
            hw = 0.075 * math.sin(math.pi * (0.25 + 0.75 * t)) ** 0.8 * (1 - t ** 3) + 0.004
            meio = base + eixo * L * t
            cava = frente * 0.03 * math.sin(math.pi * t)
            for w in (-hw, hw):
                fr.append(tuple(meio + larg * w + frente * 0.012 - cava * 0.6))
                tr.append(tuple(meio + larg * w - frente * 0.018 + cava * 0.3))
        fs = []
        for k in range(n):
            i = 2 * k
            fs.append((i, i + 1, i + 3, i + 2))
        dentro = F.malha("orelha_dentro", fr, fs, orelha_dentro)
        fora = F.malha("orelha", tr, [tuple(reversed(f)) for f in fs], pelo)
        for ob, quer in ((dentro, frente), (fora, -frente)):
            for p in ob.data.polygons:
                if p.normal.dot(quer) < 0:
                    p.flip()
        # borda (junta as duas folhas para não ver por dentro de lado)
        bv = fr + tr
        m = len(fr)
        bf = []
        for k in range(n):
            for lado in (0, 1):
                a, b = 2 * k + lado, 2 * (k + 1) + lado
                bf.append((a, b, m + b, m + a))
        borda = F.malha("orelha_borda", bv, bf, pelo)
        c += [dentro, fora, borda]
    # topete (franja escura entre as orelhas)
    c.append(F.tufo("topete", CAB - HD * 0.02 + HUP * 0.15, 0.07, 0.08, escuro, pontas=5, semente=4, camadas=1))


def cabresto():
    c = partes["cabeca"]
    for frac, r in ((0.34, 0.142), (0.0, 0.165)):
        centro = CAB + HD * frac
        anel = F.tubo("cabresto", [centro - HD * 0.016, centro + HD * 0.016], [r, r], couro, lados=14, tampa=False)
        c.append(achatar_x(anel, 0.82))
    for s in (1, -1):
        a = CAB + HD * 0.34 + Vector((s * 0.115, 0, 0)) + HUP * 0.02
        b = CAB + HD * 0.0 + Vector((s * 0.13, 0, 0)) - HUP * 0.03
        c.append(F.tubo("cabresto_face", [a, b], [0.013, 0.013], couro, lados=4))
        c.append(F.esfera("argola", a, 0.022, metal, detalhe=1))
    c.append(F.esfera("argola_queixo", CAB + HD * 0.34 - HUP * 0.12, 0.026, metal, detalhe=1))


# ------------------------------------------------------------------ rabo

def cauda():
    c = partes["cauda"]
    c.append(liso(F.tubo("sabugo", [RABO - Vector((0, 0.06, -0.02)), RABO + Vector((0, 0.1, -0.12)), RABO + Vector((0, 0.15, -0.36))], [0.06, 0.045, 0.03], pelo, lados=6)))
    c.append(liso(F.tubo("vassoura", [RABO + Vector((0, 0.12, -0.25)), RABO + Vector((0, 0.17, -0.5)), RABO + Vector((0, 0.2, -0.78))], [0.03, 0.075, 0.015], escuro, lados=7)))


def juntar_pecas():
    for nome, lista in partes.items():
        if lista:
            F.juntar(nome, lista)


PASSOS = [
    ("procurando o seu desenho (mula)", desenho),
    ("o corpo (barril, peito e anca)", tronco),
    ("as pernas", pernas),
    ("as canelas e os cascos", canelas),
    ("o pescoço", pescoco),
    ("a crina curta, em pé", crina),
    ("a cabeça e o focinho claro", cabeca),
    ("os olhos", olhos),
    ("a estrela branca na testa", estrela_testa),
    ("as orelhonas de mula", orelhas),
    ("o cabresto de couro", cabresto),
    ("o peitoral trançado", peitoral),
    ("o rabo", cauda),
    ("separando as peças por junta (para o jogo animar)", juntar_pecas),
]
