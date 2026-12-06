# Receita: rede de dormir entre dois paus fincados, na toca (art/modelos/cenario/toca_rede.glb).
# Ideia do desenho toca-frente.jpg. ~3 m de ponta a ponta (eixo X), rede a ~0,7 m do chão.
import math
import pecas as P

madeira = F.material("madeira", (0.38, 0.26, 0.16))
madeira_clara = F.material("madeira_clara", (0.58, 0.43, 0.27))
rede = F.material("rede", (0.72, 0.28, 0.18), rugosidade=1.0)
listra = F.material("rede_listra", (0.88, 0.76, 0.45), rugosidade=1.0)
corda = F.material("corda", (0.66, 0.56, 0.40))
cobertor = F.material("cobertor", (0.25, 0.32, 0.45), rugosidade=1.0)
partes = []
X = 1.5


def paus():
    for s in (-1, 1):
        m = F.tora("pau%d" % (s + 1), (s * X, 0, -0.3), (s * (X + 0.08), 0, 1.75), 0.08, madeira, madeira_clara, lados=7)
        F.bagunca(m, 0.008, semente=s + 2)
        partes.append(m)
        partes.append(F.tora("escora%d" % (s + 1), (s * (X + 0.6), 0, 0), (s * (X + 0.05), 0, 1.2), 0.04, madeira, lados=5))


def a_rede():
    n, m = 14, 6
    vs, fs = [], []
    for i in range(n + 1):
        u = i / n
        x = -X * 0.78 + u * X * 1.56
        z = 0.72 + (1.0 - math.sin(u * math.pi)) * 0.35 - math.sin(u * math.pi) * 0.12
        larg = 0.2 + 0.32 * math.sin(u * math.pi)
        for j in range(m + 1):
            v = j / m * 2 - 1
            vs.append((x, v * larg, z + 0.16 * v * v * math.sin(u * math.pi)))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            fs.append((a, a + m + 1, a + m + 2, a + 1))
    r = F.malha("rede", vs, fs, rede)
    partes.append(r)
    for s in (-1, 1):
        partes.append(P.linha("punho%d" % (s + 1), [(s * X * 0.78, 0, 1.07), (s * X * 0.95, 0, 1.4), (s * X, 0, 1.55)], 0.015, corda, lados=4))
        partes.append(P.anel("amarra%d" % (s + 1), (s * (X + 0.03), 0, 1.55), 0.09, 0.02, corda))


def cobertor_dobrado():
    c = F.caixa("cobertor", (0.3, 0.05, 0.66), (0.5, 0.35, 0.06), cobertor, chanfro=0.02)
    F.bagunca(c, 0.01, semente=4)
    partes.append(c)


PASSOS = [
    ("procurando o desenho da toca", lambda: P.desenho(DESENHOS, "toca", 2.5)),
    ("dois paus fincados com escora", paus),
    ("rede listrada pendurada", a_rede),
    ("cobertor dobrado em cima", cobertor_dobrado),
    ("juntando", lambda: F.juntar("toca_rede", partes)),
]
