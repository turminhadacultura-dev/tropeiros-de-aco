# Receita: galho seco com a casa de marimbondo pendurada (art/modelos/bichos/casa_marimbondo.glb). ~2,6 m.
# A boca da casa fica embaixo, em x 0,62, altura 1,88 (medidas do jogo): é dali que sai o enxame.
import math
import pecas as P
from pecas import G, GR

madeira = F.material("galho_seco", (0.35, 0.27, 0.19))
papel = F.material("papel_marimbondo", (0.58, 0.54, 0.46), rugosidade=1.0)
faixa = F.material("papel_marimbondo_faixa", (0.44, 0.40, 0.34), rugosidade=1.0)
boca = F.material("boca_casa", (0.10, 0.09, 0.08))
marimbondo = F.material("marimbondo", (0.75, 0.55, 0.10))
partes = []


def galho():
    partes.append(P.linha("tronco", [G(0, -0.2, 0), G(0.05, 1.3, 0), G(0.02, 2.6, 0.05)], 0.07, madeira, lados=7, raio_fim=0.035))
    partes.append(P.linha("braco", [G(0.03, 2.25, 0), G(0.5, 2.45, 0.05), G(0.9, 2.5, 0.1)], 0.035, madeira, lados=6, raio_fim=0.015))
    partes.append(P.linha("galhinho", [G(0.04, 1.6, 0), G(-0.35, 1.9, -0.1)], 0.025, madeira, lados=5, raio_fim=0.01))


def casa():
    c = (0.62, 2.14, 0.07)
    partes.append(P.elip("casa", G(*c), GR(0.17, 0.27, 0.17), papel, detalhe=3))
    for k in range(4):
        y = 2.3 - k * 0.1
        r = 0.17 * math.sqrt(max(1 - ((y - 2.14) / 0.27) ** 2, 0.05)) + 0.006
        partes.append(P.elip("faixa%d" % k, G(0.62, y, 0.07), GR(r, 0.018, r), faixa))
    partes.append(P.elip("bojo", G(0.62, 1.95, 0.07), GR(0.12, 0.08, 0.12), faixa))
    partes.append(P.elip("boca", G(0.62, 1.88, 0.07), GR(0.045, 0.02, 0.045), boca))
    partes.append(P.linha("cabinho", [G(0.62, 2.38, 0.07), G(0.63, 2.5, 0.09)], 0.025, madeira))


def sentinelas():
    for k, a in enumerate((0.5, 2.2, 4.0)):
        p = G(0.62 + math.cos(a) * 0.17, 2.1 + k * 0.05, 0.07 + math.sin(a) * 0.17)
        partes.append(P.elip("marimbondo%d" % k, p, (0.012, 0.025, 0.012), marimbondo, giro=(0, 0, math.degrees(a))))


PASSOS = [
    ("procurando um desenho da casa de marimbondo", lambda: P.desenho(DESENHOS, "marimbondo", 2.8)),
    ("galho seco espetado", galho),
    ("casa de papel em camadas", casa),
    ("uns marimbondos de sentinela", sentinelas),
    ("juntando", lambda: F.juntar("casa_marimbondo", partes)),
]
