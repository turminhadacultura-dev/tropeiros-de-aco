# Receita: sapo tropeiro (art/modelos/personagens/tropeiro.glb).
# Desenho: art/desenhos/personagens/tropeiro.png (vista de frente) e tropeiro_folha.png (as 8 vistas),
# "Tropeiro Frog" (08/12/2026): sapo baixinho e troncudo, cabeçona de olhos dourados, chapéu de couro
# com pena, camisa creme de manga dobrada, colete de couro com as alças cruzadas, poncho azul com faixa
# vermelha e creme e franja, guaiaca com bolsinhas, faca e laço, calça cáqui, botas, mochila com o
# pelego enrolado em cima e o cajado na mão direita.
#
# Feito em PEÇAS separadas, uma por junta do esqueleto do jogo (npc/tropeiro.gd), que anima por código:
#   corpo (quadril, 0,50 m) · cabeca (pescoço, 1,12 m) · coxa_e/coxa_d (quadril, x ±0,12)
#   canela_e/canela_d (joelho, 0,26 m) · braco_e/braco_d (ombro, 1,04 m, x ±0,30)
# AS MESMAS MEDIDAS ESTÃO EM npc/tropeiro.gd (HIP_Y, KNEE_Y, SHOULDER_Y...): mudou aqui, mude lá.
# A direita do personagem fica no -X do Blender (ele olha para -Y).
# Materiais com nome "pele", "poncho", "chapeu" mudam de cor no jogo (cada tropeiro de um jeito).
# joaquim.py e bando_corvo.py leem esta receita e usam as constantes da cabeça e a palma().
import glob
import math
import os

import bpy
from mathutils import Vector

pele = F.material("pele", (0.36, 0.62, 0.20), rugosidade=0.55)
pele_clara = F.material("pele_clara", (0.80, 0.82, 0.42), rugosidade=0.6)
pinta = F.material("pele_pinta", (0.24, 0.44, 0.14), rugosidade=0.6)
boca = F.material("boca", (0.18, 0.12, 0.06))
olho = F.material("olho", (0.88, 0.62, 0.16), rugosidade=0.25)
pupila = F.material("pupila", (0.03, 0.03, 0.03), rugosidade=0.2)
brilho_olho = F.material("olho_brilho", (0.98, 0.97, 0.92), rugosidade=0.2)
chapeu = F.material("chapeu", (0.45, 0.28, 0.15), rugosidade=0.9)
fita = F.material("chapeu_fita", (0.24, 0.14, 0.07))
pena_mat = F.material("pena", (0.93, 0.91, 0.86), rugosidade=0.6)
pena_ponta = F.material("pena_ponta", (0.30, 0.22, 0.16), rugosidade=0.6)
poncho = F.material("poncho", (0.17, 0.32, 0.52), rugosidade=0.95)
franja = F.material("poncho_franja", (0.13, 0.25, 0.42), rugosidade=0.95)
faixa_v = F.material("faixa_vermelha", (0.62, 0.17, 0.12), rugosidade=0.95)
faixa_c = F.material("faixa_creme", (0.88, 0.80, 0.62), rugosidade=0.95)
camisa = F.material("camisa", (0.90, 0.86, 0.74), rugosidade=0.95)
camisa_dobra = F.material("camisa_dobra", (0.80, 0.75, 0.62), rugosidade=0.95)
colete = F.material("colete", (0.45, 0.26, 0.13), rugosidade=0.75)
couro = F.material("couro", (0.36, 0.21, 0.11), rugosidade=0.7)
calca = F.material("calca", (0.66, 0.58, 0.44), rugosidade=0.95)
bota = F.material("bota", (0.38, 0.22, 0.12), rugosidade=0.7)
sola = F.material("sola", (0.16, 0.10, 0.06), rugosidade=0.8)
metal = F.material("metal", (0.70, 0.64, 0.52), rugosidade=0.35, metal=0.8)
cabo = F.material("cabo", (0.20, 0.14, 0.10))
corda = F.material("corda", (0.70, 0.56, 0.36), rugosidade=0.95)
mochila_mat = F.material("mochila", (0.48, 0.29, 0.15), rugosidade=0.75)
manta = F.material("manta", (0.86, 0.79, 0.62), rugosidade=1.0)
manta_ponta = F.material("manta_ponta", (0.66, 0.58, 0.44), rugosidade=1.0)
madeira = F.material("cajado", (0.42, 0.27, 0.15), rugosidade=0.8)
for _m in (poncho, franja, faixa_v, faixa_c):   # o poncho é uma folha só: visto dos dois lados
    _m.use_backface_culling = False

# Juntas (iguais às do npc/tropeiro.gd).
QUADRIL, JOELHO, OMBRO, PESCOCO = 0.50, 0.26, 1.04, 1.12
QX, OX = 0.12, 0.30                 # quadril e ombro, para cada lado
BRACO_DIR = (0.34, -0.08, -1.0)     # o braço pendurado (x vezes o lado)
# Cabeça: crânio e queixo são elipsoides ((y, z) do centro, (raios x, y, z)).
CRANIO = ((0.02, 1.31), (0.31, 0.26, 0.20))
QUEIXO = ((-0.07, 1.21), (0.286, 0.22, 0.121))
BOCA_Z = 1.285                      # a linha da boca, no meio
OLHO_X, OLHO_Y, OLHO_Z = 0.15, -0.10, 1.47
partes = {k: [] for k in ("corpo", "cabeca", "coxa_e", "coxa_d", "canela_e", "canela_d", "braco_e", "braco_d")}
LADOS = (("d", -1.0), ("e", 1.0))   # direita do personagem = -X


def liso(ob):
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def bm_fora(ob):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


def elipsoide(nome, cyz, raios, mat, detalhe=3):
    (cy, cz), (rx, ry, rz) = cyz, raios
    return F.esfera(nome, (0, cy, cz), 1.0, mat, escala=(rx, ry, rz), detalhe=detalhe)


def palma(s):
    """Centro da mão do lado s (-1 direita, +1 esquerda), com o braço pendurado."""
    d = Vector((s * BRACO_DIR[0], BRACO_DIR[1], BRACO_DIR[2])).normalized()
    return Vector((s * OX, 0, OMBRO)) + d * 0.405


def desenho():
    imgs = sorted(glob.glob(os.path.join(DESENHOS, "tropeiro*.*")))
    if imgs:
        F.referencia(imgs[0], "frente", altura=1.95, x=1.2)


# ------------------------------------------------------------------ corpo

TRONCO = (Vector((0, 0.03, 0.82)), (0.30, 0.27, 0.32))


def no_tronco(x, z, fora=0.0):
    """Ponto na frente do colete em (x, z), afastado `fora` da pele."""
    c, (rx, ry, rz) = TRONCO
    q = max(0.0, 1.0 - (x / rx) ** 2 - ((z - c.z) / rz) ** 2)
    return Vector((x, c.y - ry * math.sqrt(q) - fora, z))


def tronco():
    c = partes["corpo"]
    c.append(F.esfera("assento", (0, 0.01, 0.56), 0.2, calca, escala=(1.35, 1.05, 0.75), detalhe=3))
    cen, (rx, ry, rz) = TRONCO
    c.append(F.esfera("colete", tuple(cen), 1.0, colete, escala=(rx, ry, rz), detalhe=3))
    c.append(F.esfera("camisa", (0, -0.12, 0.94), 0.16, camisa, escala=(0.85, 0.75, 1.2), detalhe=2))
    for k, z in enumerate((1.02, 0.94, 0.86)):   # botões na frente da camisa
        y = -0.12 - 0.12 * math.sqrt(max(0.0, 1 - ((z - 0.94) / 0.192) ** 2)) - 0.003
        c.append(F.esfera("botao%d" % k, (0, y, z), 0.011, couro, detalhe=1))


def alcas():
    # Duas alças de couro cruzadas no peito (por cima do colete).
    c = partes["corpo"]
    for _, s in LADOS:
        pts = [no_tronco(s * 0.2 * (1 - t) - s * 0.2 * t, 1.07 - 0.42 * t, 0.012) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
        c.append(F.tubo("alca", pts, [0.018] * len(pts), couro, lados=4))


def guaiaca():
    c = partes["corpo"]
    c.append(F.cilindro("guaiaca", (0, 0, 0.575), 0.29, 0.07, couro, lados=16, raio_topo=0.295))
    fivela = F.cilindro("fivela", (0, -0.285, 0.61), 0.042, 0.02, metal, lados=10, giro=(90, 0, 0))
    fivela.scale = (1.3, 1.0, 1.0)
    c.append(fivela)
    c.append(F.caixa("fivela_miolo", (0, -0.306, 0.61), (0.05, 0.01, 0.028), couro))
    for _, s in LADOS:   # bolsinhas na frente
        c.append(F.caixa("bolsinha", (s * 0.17, -0.265, 0.56), (0.11, 0.06, 0.1), mochila_mat, giro=(0, 0, s * -18), chanfro=0.012))
        c.append(F.caixa("bolsinha_tampa", (s * 0.17, -0.29, 0.59), (0.115, 0.02, 0.05), couro, giro=(0, 0, s * -18), chanfro=0.006))


def faca_e_laco():
    c = partes["corpo"]
    # Faca na bainha, do lado esquerdo (+X).
    c.append(F.caixa("bainha", (0.275, -0.1, 0.5), (0.035, 0.075, 0.24), couro, giro=(0, -10, 0), chanfro=0.008))
    c.append(F.tora("cabo_faca", (0.296, -0.1, 0.62), (0.308, -0.1, 0.72), 0.02, cabo, lados=6))
    # Laço de corda enrolado, pendurado atrás da faca.
    for k in range(3):
        r = 0.1 - k * 0.008
        pts = []
        for j in range(17):
            a = math.tau * j / 16
            pts.append(Vector((0.3 + k * 0.012, 0.1 + math.cos(a) * r, 0.47 + math.sin(a) * r * 1.15)))
        c.append(F.tubo("laco%d" % k, pts, [0.014] * len(pts), corda, lados=5, tampa=False))


def poncho_azul():
    # Poncho sobre os ombros: aberto na frente (aparece o colete), até a cintura dos lados e em
    # ponta atrás. Faixa vermelha e creme em zigue-zague perto da barra, franja azul na borda.
    n = 40
    # altura da barra conforme o ângulo a partir da frente: aberto no meio da frente (aparece o
    # colete), pontas na frente, recortado nos braços, em ponta comprida atrás.
    perfil = ((0, 1.0), (22, 0.8), (50, 0.7), (76, 0.96), (90, 0.99), (104, 0.96), (140, 0.66), (180, 0.5))
    def barra_z(graus):
        g = abs((graus + 180) % 360 - 180)
        for (g0, z0), (g1, z1) in zip(perfil, perfil[1:]):
            if g <= g1:
                u = (g - g0) / (g1 - g0)
                u = u * u * (3 - 2 * u)
                return z0 + (z1 - z0) * u
        return perfil[-1][1]
    def anel(k, t):
        a = math.tau * k / n - math.pi / 2          # k=0 aponta para a frente (-Y)
        ca, sa = math.cos(a), math.sin(a)
        tr = max(0.0, sa)
        pescoco = Vector((ca * 0.19, sa * 0.17, 1.16))
        ombro = Vector((ca * 0.37, sa * (0.31 + 0.02 * tr), 0.99))
        barra = Vector((ca * 0.42, sa * (0.37 + 0.05 * tr), barra_z(360.0 * k / n)))
        if t < 0:
            return pescoco.lerp(ombro, t + 1)
        p = ombro.lerp(barra, t)
        p += Vector((ca, sa, 0)) * 0.03 * math.sin(math.pi * t)   # o pano estufa um pouco
        return p
    ts = (-1.0, -0.4, 0.0, 0.35, 0.68, 0.71, 0.83, 0.86, 1.0)
    vs = [tuple(anel(k, t)) for t in ts for k in range(n)]
    fs, mf = [], []
    for i in range(len(ts) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            c_, d = b + n, a + n
            if i in (4, 6):                       # filetes vermelhos
                fs.append((a, b, c_, d))
                mf.append(1)
            elif i == 5:                          # a faixa: triângulos alternados (zigue-zague)
                if k % 2 == 0:
                    fs += [(a, b, c_), (a, c_, d)]
                else:
                    fs += [(a, b, d), (b, c_, d)]
                mf += [1, 2] if k % 2 == 0 else [2, 1]
            else:
                fs.append((a, b, c_, d))
                mf.append(0)
    ob = F.malha("poncho", vs, fs, mats=[poncho, faixa_v, faixa_c], mat_faces=mf)
    bm_fora(ob)
    partes["corpo"].append(ob)
    # Franja: fiapos pendurados na barra.
    base = [Vector(vs[(len(ts) - 1) * n + k]) for k in range(n)]
    fv, ff = [], []
    for k in range(n):
        a, b = base[k], base[(k + 1) % n]
        for j in range(3):
            p = a.lerp(b, (j + 0.5) / 3)
            o = Vector((p.x, p.y, 0)).normalized() * 0.012
            i = len(fv)
            fv += [tuple(p - o * 0.2), tuple(p + Vector((0, 0, -0.06)) + o), tuple(p + Vector((0.012, 0.012, 0)))]
            ff.append((i, i + 1, i + 2))
    partes["corpo"].append(F.malha("franja", fv, ff, franja))


def mochila():
    c = partes["corpo"]
    c.append(F.caixa("mochila", (0, 0.45, 0.86), (0.44, 0.2, 0.36), mochila_mat, giro=(6, 0, 0), chanfro=0.035))
    c.append(F.caixa("mochila_tampa", (0, 0.555, 0.95), (0.4, 0.025, 0.19), couro, giro=(6, 0, 0), chanfro=0.012))
    for _, s in LADOS:
        c.append(F.caixa("mochila_tira", (s * 0.11, 0.57, 0.89), (0.03, 0.012, 0.15), couro, giro=(6, 0, 0)))
        c.append(F.caixa("mochila_fivela", (s * 0.11, 0.575, 0.845), (0.04, 0.01, 0.03), metal, giro=(6, 0, 0)))
        c.append(F.caixa("mochila_bolso", (s * 0.235, 0.45, 0.8), (0.04, 0.14, 0.18), couro, chanfro=0.012))
    # O pelego enrolado por cima, amarrado com duas tiras.
    c.append(F.tora("manta", (-0.37, 0.43, 1.13), (0.37, 0.43, 1.13), 0.1, manta, miolo=manta_ponta, lados=12))
    for _, s in LADOS:
        c.append(F.tora("manta_tira", (s * 0.2 - 0.014, 0.43, 1.13), (s * 0.2 + 0.014, 0.43, 1.13), 0.105, couro, lados=12))


# ------------------------------------------------------------------ cabeça

def cabeca():
    c = partes["cabeca"]
    c.append(elipsoide("cranio", *CRANIO, pele))
    c.append(elipsoide("queixo", *QUEIXO, pele_clara))


def _cara_y(x, z):
    """Onde fica a pele da frente da cara (y) no ponto (x, z): crânio e queixo são elipsoides."""
    melhor = 0.0
    for (cy, cz), (rx, ry, rz) in (CRANIO, QUEIXO):
        q = 1.0 - (x / rx) ** 2 - ((z - cz) / rz) ** 2
        if q > 0:
            melhor = min(melhor, cy - ry * math.sqrt(q))
    return melhor - 0.004


def _faixa(nome, xs, z_cima, z_baixo, mat, afasta=0.0, linhas=5):
    """Pedaço da cara (boca, lenço) entre duas curvas, dividido em linhas para seguir a curva da pele."""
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


def boca_fechada():
    # Boca de sapo fechada: uma linha comprida, de canto a canto, com as pontas subindo um pouco.
    c = partes["cabeca"]
    L = 0.27
    xs = [L * (k / 16 * 2 - 1) for k in range(17)]
    cima = lambda x: BOCA_Z + 0.03 * (x / L) ** 4
    baixo = lambda x: cima(x) - 0.012
    c.append(_faixa("boca", xs, cima, baixo, boca, afasta=0.005, linhas=2))
    for _, s in LADOS:
        x = s * 0.035
        c.append(F.esfera("narina", (x, _cara_y(x, 1.385) - 0.002, 1.385), 0.011, boca, detalhe=1))


def olhos():
    c = partes["cabeca"]
    for _, s in LADOS:
        x = s * OLHO_X
        c.append(F.esfera("olho_volta", (x, OLHO_Y, OLHO_Z), 0.095, pele, detalhe=2))
        c.append(F.esfera("olho", (x, OLHO_Y - 0.052, OLHO_Z + 0.012), 0.074, olho, detalhe=2))
        c.append(F.esfera("pupila", (x * 0.97, OLHO_Y - 0.122, OLHO_Z + 0.014), 0.036, pupila, escala=(1.35, 0.5, 0.8), detalhe=2))
        c.append(F.esfera("brilho", (x * 0.97 + 0.014, OLHO_Y - 0.134, OLHO_Z + 0.03), 0.009, brilho_olho, detalhe=1))
        # pálpebra pesada por cima (o olhar tranquilo do desenho)
        p = F.esfera("palpebra", (x, OLHO_Y - 0.035, OLHO_Z + 0.058), 0.083, pele, escala=(1.02, 1.0, 0.5), detalhe=2)
        c.append(p)


def pintas():
    c = partes["cabeca"]
    for k, (x, y, z) in enumerate(((0.2, 0.12, 1.36), (-0.22, 0.1, 1.34), (0.08, 0.24, 1.3), (-0.1, 0.22, 1.38))):
        p = F.esfera("pinta%d" % k, (x, y, z), 0.026, pinta, escala=(1, 1, 0.4), detalhe=1)
        p.rotation_euler = Vector((x, y - 0.02, z - 1.31)).to_track_quat("Z", "Y").to_euler()
        c.append(p)


ABA_Z, ABA_GIRO = 1.545, -12.0


def chapeu_aba():
    # Aba larga de couro, bem levantada dos lados (como no desenho), com espessura.
    n, aneis = 28, (0.17, 0.28, 0.38)
    vs, fs = [], []
    for esp in (0.0, -0.018):
        for r in aneis:
            for k in range(n):
                a = math.tau * k / n
                ca, sa = math.cos(a), math.sin(a)
                sobe = 0.13 * abs(ca) ** 3 * ((r - aneis[0]) / (aneis[-1] - aneis[0])) ** 1.5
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
    aba.location = (0, 0.05, ABA_Z)
    aba.rotation_euler = (math.radians(ABA_GIRO), 0, 0)
    partes["cabeca"].append(aba)


def chapeu_copa():
    c = partes["cabeca"]
    copa = F.esfera("chapeu_copa", (0, 0.06, ABA_Z + 0.12), 0.17, chapeu, escala=(1.0, 1.05, 1.05), detalhe=2, suave=False)
    for v in copa.data.vertices:          # copa alta, achatada em cima, com o vinco do meio (amassado)
        if v.co.z < -0.12:
            v.co.z = -0.12
        if v.co.z > 0.09:
            v.co.z = 0.09 + (v.co.z - 0.09) * 0.4 - 0.05 * math.exp(-(v.co.x / 0.05) ** 2)
    copa.data.update()
    F.bagunca(copa, 0.006, semente=3)
    copa.rotation_euler = (math.radians(ABA_GIRO), 0, 0)
    c.append(copa)
    fx = F.cilindro("chapeu_fita", (0, 0.056, ABA_Z + 0.01), 0.172, 0.035, fita, lados=16)
    fx.rotation_euler = (math.radians(ABA_GIRO), 0, 0)
    c.append(fx)


def pena():
    # Pena branca de ponta escura, presa na fita do lado esquerdo, apontando para cima e para trás.
    c = partes["cabeca"]
    for nome, mat, z, esc in (("pena", pena_mat, 0.0, (0.018, 0.034, 0.12)), ("pena_ponta", pena_ponta, 0.105, (0.016, 0.03, 0.045))):
        p = F.esfera(nome, (0.16 + z * 0.4, 0.13 + z * 0.3, ABA_Z + 0.15 + z * 0.85), 1.0, mat, escala=esc, detalhe=2)
        p.rotation_euler = (math.radians(-18), math.radians(28), 0)
        c.append(p)


# ------------------------------------------------------------------ pernas e botas

def coxas():
    for lado, s in LADOS:
        x = s * QX
        partes["coxa_" + lado].append(liso(F.tubo("coxa", [Vector((x, 0, QUADRIL + 0.04)), Vector((x * 1.06, -0.012, 0.38)), Vector((x, 0, JOELHO))], [0.118, 0.11, 0.095], calca, lados=10)))


def canelas():
    for lado, s in LADOS:
        x = s * QX
        c = partes["canela_" + lado]
        c.append(F.esfera("joelho", (x, -0.005, JOELHO), 0.096, calca, detalhe=2))
        c.append(liso(F.tubo("canela", [Vector((x, 0, JOELHO)), Vector((x, 0.005, 0.2))], [0.094, 0.09], calca, lados=10)))


def botas():
    for lado, s in LADOS:
        x = s * QX
        c = partes["canela_" + lado]
        c.append(liso(F.tubo("bota", [Vector((x, 0, 0.215)), Vector((x, 0.005, 0.12)), Vector((x, -0.01, 0.04))], [0.088, 0.082, 0.084], bota, lados=10)))
        c.append(liso(F.tubo("bota_dobra", [Vector((x, 0, 0.235)), Vector((x, 0, 0.19))], [0.102, 0.1], bota, lados=10)))
        c.append(F.esfera("bico", (x, -0.075, 0.055), 0.09, bota, escala=(1.0, 1.5, 0.62), detalhe=2))
        c.append(F.caixa("sola", (x, -0.055, 0.013), (0.18, 0.3, 0.026), sola, chanfro=0.01))


# ------------------------------------------------------------------ braços e mãos

def bracos():
    for lado, s in LADOS:
        om = Vector((s * OX, 0, OMBRO))
        d = Vector((s * BRACO_DIR[0], BRACO_DIR[1], BRACO_DIR[2])).normalized()
        cot = om + d * 0.19
        pulso = om + d * 0.36
        c = partes["braco_" + lado]
        c.append(F.esfera("ombro", om, 0.082, camisa, detalhe=2))
        c.append(liso(F.tubo("manga", [om, cot], [0.08, 0.074], camisa, lados=8)))
        c.append(liso(F.tubo("manga_dobrada", [cot - d * 0.03, cot + d * 0.02], [0.083, 0.08], camisa_dobra, lados=8)))
        c.append(liso(F.tubo("antebraco", [cot, pulso], [0.062, 0.055], pele, lados=8)))


def maos():
    for lado, s in LADOS:
        d = Vector((s * BRACO_DIR[0], BRACO_DIR[1], BRACO_DIR[2])).normalized()
        p = palma(s)
        c = partes["braco_" + lado]
        c.append(F.esfera("palma", p, 0.07, pele, escala=(0.85, 1.0, 1.05), detalhe=2))
        # dedões grossos, meio fechados (a mão direita segura o cajado)
        for k, ang in enumerate((-40, -10, 20)):
            a = math.radians(ang)
            dd = (d * 0.8 + Vector((-s * 0.25, math.sin(a) * 0.9 - 0.3, 0))).normalized()
            ponta = p + dd * 0.095
            c.append(liso(F.tubo("dedo_mao", [p, p + dd * 0.05, ponta], [0.029, 0.026, 0.023], pele, lados=6)))
            c.append(F.esfera("ponta_dedo_mao", ponta, 0.028, pele_clara, detalhe=1))
        polegar = p + Vector((-s * 0.01, -0.065, 0.035))
        c.append(liso(F.tubo("polegar", [p, polegar], [0.029, 0.025], pele, lados=6)))


def cajado():
    # Cajado de galho na mão direita, do chão até acima da cabeça, com o castão torto.
    p = palma(-1.0)
    x, y = p.x - 0.03, p.y - 0.045
    pts = [Vector((x - 0.01, y, 0.02)), Vector((x + 0.008, y, 0.45)), Vector((x - 0.006, y, 0.95)),
           Vector((x, y, 1.28)), Vector((x + 0.025, y - 0.01, 1.37)), Vector((x + 0.05, y, 1.4))]
    s = F.tubo("cajado", pts, [0.02, 0.022, 0.023, 0.026, 0.03, 0.026], madeira, lados=7)
    F.bagunca(s, 0.003, semente=11)
    partes["braco_d"].append(liso(s))
    for k, z in enumerate((0.7, 1.12)):
        partes["braco_d"].append(F.esfera("no_galho%d" % k, (x + 0.018, y, z), 0.016, madeira, detalhe=1))


def juntar_pecas():
    for nome, lista in partes.items():
        if lista:
            F.juntar(nome, lista)


PASSOS = [
    ("procurando o seu desenho (tropeiro)", desenho),
    ("o corpo troncudo, o colete e a camisa", tronco),
    ("as alças cruzadas no peito", alcas),
    ("a guaiaca com a fivela e as bolsinhas", guaiaca),
    ("a faca e o laço de corda", faca_e_laco),
    ("o poncho azul com a faixa e a franja", poncho_azul),
    ("a mochila com o pelego enrolado", mochila),
    ("a cabeçona", cabeca),
    ("a boca fechada, de canto a canto", boca_fechada),
    ("os olhos dourados", olhos),
    ("as pintas", pintas),
    ("a aba do chapéu de couro", chapeu_aba),
    ("a copa amassada e a fita", chapeu_copa),
    ("a pena no chapéu", pena),
    ("as coxas (calça cáqui)", coxas),
    ("as canelas", canelas),
    ("as botas", botas),
    ("os braços de manga dobrada", bracos),
    ("as mãos", maos),
    ("o cajado na mão direita", cajado),
    ("separando as peças por junta (para o jogo animar)", juntar_pecas),
]
