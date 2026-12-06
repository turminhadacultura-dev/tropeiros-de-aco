# Receita: onça-pintada (art/modelos/bichos/onca.glb). ~2,3 m com o rabo, 0,9 m na cabeça.
# Peças para o jogo animar (medidas do jogo): "corpo" (tronco, cabeça e rabo), quatro pernas presas no alto
# (x ±0,15, altura 0,58; frente z -0,4, trás z 0,42): "perna_fd", "perna_fe", "perna_td", "perna_te"
# (d = direita do bicho), e "olhos" (o jogo os faz brilhar no escuro).
import math
import random

from mathutils import Vector

import pecas as P
from pecas import G, GR

ouro = F.material("onca_ouro", (0.86, 0.60, 0.22), rugosidade=0.8)
ouro_esc = F.material("onca_ouro_escuro", (0.72, 0.47, 0.16), rugosidade=0.8)
creme = F.material("onca_creme", (0.93, 0.86, 0.70), rugosidade=0.8)
preto = F.material("onca_preto", (0.10, 0.08, 0.06), rugosidade=0.8)
nariz = F.material("onca_nariz", (0.35, 0.18, 0.15), rugosidade=0.5)
olho = F.material("onca_olho", (0.85, 0.80, 0.35), rugosidade=0.2, brilho=1.5)
corpo, olhos = [], []
pernas = {"perna_fd": [], "perna_fe": [], "perna_td": [], "perna_te": []}
rnd = random.Random(17)
TRONCO = ((0, 0.6, 0.05), (0.26, 0.27, 0.62))


def tronco():
    corpo.append(P.elip("tronco", G(*TRONCO[0]), GR(*TRONCO[1]), ouro, detalhe=3))
    corpo.append(P.elip("barriga", G(0, 0.5, 0.05), GR(0.22, 0.18, 0.55), creme, detalhe=3))
    corpo.append(P.elip("ombros", G(0, 0.66, -0.36), GR(0.25, 0.22, 0.22), ouro))
    corpo.append(P.elip("ancas", G(0, 0.64, 0.42), GR(0.24, 0.23, 0.22), ouro))
    corpo.append(P.elip("peito", G(0, 0.66, -0.52), GR(0.17, 0.18, 0.2), ouro))


def cabeca():
    corpo.append(P.elip("cabeca", G(0, 0.74, -0.74), GR(0.17, 0.15, 0.17), ouro, detalhe=3))
    corpo.append(P.elip("focinho", G(0, 0.67, -0.87), GR(0.1, 0.075, 0.08), creme))
    corpo.append(P.elip("queixo", G(0, 0.62, -0.83), GR(0.08, 0.04, 0.07), creme))
    corpo.append(P.elip("nariz", G(0, 0.72, -0.94), GR(0.035, 0.025, 0.02), nariz))
    for sx in (-1, 1):
        corpo.append(P.elip("orelha", G(sx * 0.11, 0.87, -0.7), GR(0.05, 0.05, 0.025), ouro_esc))
        corpo.append(P.elip("orelha_preta", G(sx * 0.11, 0.875, -0.69), GR(0.035, 0.035, 0.012), preto))
        corpo.append(P.elip("bochecha", G(sx * 0.06, 0.67, -0.9), GR(0.05, 0.04, 0.04), creme))
    for k in range(14):
        u = Vector((rnd.uniform(-1, 1), rnd.uniform(0.0, 1), rnd.uniform(-1, 0.2))).normalized()
        pt = Vector((0, 0.74, -0.74)) + Vector((u.x * 0.17, u.y * 0.15, u.z * 0.17))
        pc = P.elip("pinta_cabeca%d" % k, G(pt.x, pt.y, pt.z), (0.02, 0.02, 0.006), preto, detalhe=1)
        pc.rotation_euler = Vector(G(u.x, u.y, u.z)).to_track_quat("Z", "Y").to_euler()
        corpo.append(pc)


def rosetas():
    c, r = TRONCO
    for k in range(56):
        u = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.3, 1), rnd.uniform(-1, 1))).normalized()
        pt = Vector(c) + Vector((u.x * r[0], u.y * r[1], u.z * r[2]))
        nrm = Vector((u.x / r[0], u.y / r[1], u.z / r[2])).normalized()
        bp, bn = Vector(G(*pt)), Vector(G(*nrm))
        tam = rnd.uniform(0.045, 0.07)
        giro = bn.to_track_quat("Z", "Y").to_euler()
        anel = P.elip("roseta%d" % k, tuple(bp + bn * 0.004), (tam, tam * 0.85, 0.012), preto, detalhe=1)
        anel.rotation_euler = giro
        miolo = P.elip("miolo%d" % k, tuple(bp + bn * 0.01), (tam * 0.55, tam * 0.45, 0.012), ouro_esc, detalhe=1)
        miolo.rotation_euler = giro
        corpo.extend([anel, miolo])


def rabo():
    pts = [(0, 0.66, 0.62), (0, 0.5, 0.9), (0, 0.32, 1.15), (0, 0.3, 1.4), (0, 0.38, 1.55)]
    for k in range(len(pts) - 1):
        mat = preto if k >= 2 and k % 2 == 1 else ouro
        r0, r1 = 0.07 - k * 0.009, 0.07 - (k + 1) * 0.009
        corpo.append(F.tubo("rabo%d" % k, [G(*pts[k]), G(*pts[k + 1])], [r0, r1], mat, lados=7))
        corpo.append(F.esfera("rabo_junta%d" % k, G(*pts[k + 1]), r1, mat, detalhe=1))


def as_pernas():
    for nome, z, sx in (("perna_fd", -0.4, 1), ("perna_fe", -0.4, -1), ("perna_td", 0.42, 1), ("perna_te", 0.42, -1)):
        lista = pernas[nome]
        x = sx * 0.15
        frente = z < 0
        meio = (x, 0.3, z + (0.02 if frente else 0.06))
        lista.append(P.linha("perna", [G(x, 0.62, z), G(*meio), G(x, 0.06, z)], 0.085 if frente else 0.08, ouro, lados=8, raio_fim=0.06))
        lista.append(P.elip("coxa", G(x, 0.5, z + (0.0 if frente else 0.04)), GR(0.08, 0.14, 0.11), ouro))
        lista.append(P.elip("pata", G(x, 0.045, z - 0.04), GR(0.08, 0.045, 0.1), creme))
        for k in range(3):
            lista.append(P.elip("pinta%d" % k, G(x + sx * 0.066, 0.18 + k * 0.12, z + rnd.uniform(-0.03, 0.03)), (0.006, 0.026, 0.026), preto, detalhe=1))


def os_olhos():
    for sx in (-1, 1):
        olhos.append(P.elip("olho", G(sx * 0.068, 0.775, -0.875), GR(0.024, 0.017, 0.012), olho))
        olhos.append(P.elip("pupila", G(sx * 0.068, 0.775, -0.886), GR(0.006, 0.014, 0.004), preto, detalhe=1))


def juntar_tudo():
    F.juntar("corpo", corpo)
    for nome, lista in pernas.items():
        F.juntar(nome, lista)
    F.juntar("olhos", olhos)


PASSOS = [
    ("procurando um desenho da onça", lambda: P.desenho(DESENHOS, "onca", 1.2)),
    ("tronco forte e barriga creme", tronco),
    ("cabeçona, focinho e orelhas", cabeca),
    ("as rosetas pretas", rosetas),
    ("rabo comprido com anéis", rabo),
    ("as quatro pernas (peças para andar)", as_pernas),
    ("olhos amarelos (brilham no escuro)", os_olhos),
    ("separando as peças", juntar_tudo),
]
