# Receita: chão debaixo da araucária, com pinhões, falhas de pinha e grimpas secas
# (art/modelos/vegetacao/chao_pinhoes.glb). ~2 m de roda, rente ao chão (ideia do desenho caminho.jpg).
import math
import random
import pecas as P

pinhao = F.material("pinhao", (0.50, 0.22, 0.10), rugosidade=0.5)
falha = F.material("falha_pinha", (0.70, 0.58, 0.38), rugosidade=1.0)
grimpa = F.material("grimpa_seca", (0.48, 0.32, 0.16), rugosidade=1.0)
LONGE = 0.4
rnd = random.Random(77)
partes = []


def grimpas():
    for k in range(9):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.2, 1.0)
        c = (math.cos(a) * r, math.sin(a) * r, 0.02)
        d = rnd.uniform(0, math.tau)
        L = rnd.uniform(0.25, 0.45)
        partes.append(P.linha("grimpa%d" % k, [c, (c[0] + math.cos(d) * L, c[1] + math.sin(d) * L, 0.03)], 0.012, grimpa, lados=3))
        for j in range(3):
            t = 0.25 + j * 0.25
            b = (c[0] + math.cos(d) * L * t, c[1] + math.sin(d) * L * t, 0.03)
            partes.append(F.tufo("espinho%d%d" % (k, j), b, 0.06, 0.04, grimpa, pontas=4, semente=k * 3 + j, camadas=1))


def pinhoes():
    for k in range(12):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.1, 0.9)
        partes.append(P.elip("pinhao%d" % k, (math.cos(a) * r, math.sin(a) * r, 0.018), (0.018, 0.045, 0.018), pinhao, giro=(0, 0, rnd.uniform(0, 180)), detalhe=1))


def falhas():
    for k in range(16):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.1, 1.0)
        partes.append(P.elip("falha%d" % k, (math.cos(a) * r, math.sin(a) * r, 0.006), (0.012, 0.04, 0.005), falha, giro=(0, 0, rnd.uniform(0, 180)), detalhe=1))


PASSOS = [
    ("grimpas secas caídas", grimpas),
    ("pinhões no chão", pinhoes),
    ("falhas da pinha", falhas),
    ("juntando", lambda: F.juntar("chao_pinhoes", partes)),
]
