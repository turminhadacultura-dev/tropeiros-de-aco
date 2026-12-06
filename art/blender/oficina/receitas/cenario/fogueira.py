# Receita: fogueira do esconderijo (art/modelos/cenario/fogueira.glb).
# Só pedras, cinza e tições: o fogo, a brasa, a fumaça e a luz continuam sendo do jogo.
# Centro no (0, 0, 0); a roda de pedras tem ~0,75 m de raio.

import math
import random

pedra = F.material("pedra_fogo", (0.38, 0.37, 0.36), rugosidade=0.9)
pedra_clara = F.material("pedra_fogo_clara", (0.48, 0.46, 0.44), rugosidade=0.9)
cinza = F.material("cinza", (0.27, 0.26, 0.25), rugosidade=1.0)
carvao = F.material("carvao", (0.11, 0.09, 0.08), rugosidade=1.0)
brasa_madeira = F.material("tição", (0.30, 0.20, 0.13))
partes = []
rnd = random.Random(1771)


def cinzas():
    partes.append(F.cilindro("cinzas", (0, 0, 0.0), 0.55, 0.025, cinza, lados=9))


def pedras():
    n = 10
    for k in range(n):
        a = math.tau * k / n + rnd.uniform(-0.12, 0.12)
        r = rnd.uniform(0.15, 0.21)
        s = F.esfera("pedra%d" % k, (math.cos(a) * 0.75, math.sin(a) * 0.75, r * 0.35), r,
                     pedra if k % 3 else pedra_clara, escala=(1.15, 1.0, 0.75), detalhe=1, suave=False)
        F.bagunca(s, r * 0.18, semente=k)
        partes.append(s)


def tições():
    # Tições meio queimados, cruzados por cima da brasa.
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        fora = (math.cos(a) * 0.6, math.sin(a) * 0.6, 0.05)
        dentro = (math.cos(a) * -0.08, math.sin(a) * -0.08, 0.22)
        partes.append(F.tora("ticao%d" % k, fora, dentro, 0.06, brasa_madeira, carvao, lados=6, raio_b=0.045))


def carvões():
    for k in range(6):
        a = rnd.uniform(0, math.tau)
        d = rnd.uniform(0.2, 0.45)
        c = F.esfera("carvao%d" % k, (math.cos(a) * d, math.sin(a) * d, 0.03), 0.045, carvao, escala=(1.3, 1, 0.6), detalhe=1, suave=False)
        partes.append(c)


def juntar():
    F.juntar("fogueira", partes)


PASSOS = [
    ("espalhando a cinza", cinzas),
    ("arrumando a roda de pedras", pedras),
    ("cruzando os tições", tições),
    ("pedaços de carvão", carvões),
    ("juntando tudo numa peça só", juntar),
]
