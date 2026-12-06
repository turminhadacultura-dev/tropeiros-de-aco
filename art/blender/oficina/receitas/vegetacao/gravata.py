# Receita: gravatá (bromélia de chão) da mata (art/modelos/vegetacao/gravata.glb), com versão de longe.
# Do desenho "mata fechada.png" / cenario.png: roseta de folhas duras e pontudas, com o miolo avermelhado. ~0,8 m.
import math
import random
import pecas as P

folha = F.material("folha_gravata", (0.38, 0.50, 0.22), rugosidade=0.7)
folha_esc = F.material("folha_gravata_escura", (0.26, 0.38, 0.16), rugosidade=0.7)
miolo = F.material("miolo_gravata", (0.75, 0.22, 0.12), rugosidade=0.6)
LONGE = 0.45
rnd = random.Random(21)
partes = []


def roseta():
    for k in range(18):
        a = k * 2.39996
        anel = k / 18
        L = 0.55 - anel * 0.25
        sobe = 0.25 + anel * 0.5
        base = (math.cos(a) * 0.04, math.sin(a) * 0.04, 0.02)
        meio = (math.cos(a) * L * 0.5, math.sin(a) * L * 0.5, sobe * L * 0.9)
        ponta = (math.cos(a) * L, math.sin(a) * L, sobe * L * 0.6 + rnd.uniform(-0.03, 0.03))
        f = P.linha("folha%d" % k, P.curva(base, meio, ponta, 4), 0.04, folha if k % 2 else folha_esc, lados=3, raio_fim=0.003)
        f.scale = (1.0, 1.0, 0.6)
        partes.append(f)


def o_miolo():
    partes.append(P.elip("miolo", (0, 0, 0.07), (0.045, 0.045, 0.03), miolo))
    for k in range(5):
        a = k * math.tau / 5
        partes.append(P.linha("bractea%d" % k, [(0, 0, 0.1), (math.cos(a) * 0.09, math.sin(a) * 0.09, 0.2)], 0.018, miolo, lados=3, raio_fim=0.002))


PASSOS = [
    ("procurando o desenho da mata", lambda: P.desenho(DESENHOS, "mata", 1.0)),
    ("roseta de folhas pontudas", roseta),
    ("miolo vermelho", o_miolo),
    ("juntando", lambda: F.juntar("gravata", partes)),
]
