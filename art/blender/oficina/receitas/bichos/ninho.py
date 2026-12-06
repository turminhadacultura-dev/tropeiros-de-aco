# Receita: ninho de quero-quero no chão do campo, com 3 ovos pintados (art/modelos/bichos/ninho.glb). ~0,45 m.
import math
import random
import pecas as P

palha = F.material("ninho_palha", (0.42, 0.36, 0.22), rugosidade=1.0)
palha_clara = F.material("ninho_palha_clara", (0.62, 0.55, 0.36), rugosidade=1.0)
ovo = F.material("ovo", (0.55, 0.52, 0.30), rugosidade=0.5)
pinta = F.material("ovo_pinta", (0.12, 0.10, 0.06))
partes = []


def ninho():
    partes.append(P.elip("ninho", (0, 0, 0.01), (0.22, 0.22, 0.03), palha))
    rnd = random.Random(2)
    for k in range(14):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.13, 0.21)
        b = a + rnd.uniform(0.4, 0.8)
        partes.append(P.linha("graveto%d" % k, [(math.cos(a) * r, math.sin(a) * r, 0.03), (math.cos(b) * r, math.sin(b) * r, 0.035)], 0.006, palha_clara, lados=3))


def ovos():
    rnd = random.Random(5)
    for k in range(3):
        a = math.tau * k / 3
        c = (math.cos(a) * 0.055, math.sin(a) * 0.055, 0.045)
        o = P.elip("ovo%d" % k, c, (0.03, 0.042, 0.028), ovo, giro=(0, 0, math.degrees(a) + 90))
        partes.append(o)
        for d in range(4):
            partes.append(P.elip("pinta%d%d" % (k, d), (c[0] + rnd.uniform(-0.018, 0.018), c[1] + rnd.uniform(-0.02, 0.02), 0.07), (0.006, 0.005, 0.003), pinta, detalhe=1))


PASSOS = [
    ("procurando um desenho do ninho", lambda: P.desenho(DESENHOS, "ninho", 0.5)),
    ("ninho raso de palha", ninho),
    ("três ovos pintados", ovos),
    ("juntando", lambda: F.juntar("ninho", partes)),
]
