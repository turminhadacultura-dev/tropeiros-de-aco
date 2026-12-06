# Receita: pedra do campo e da mata, variação 1 (art/modelos/vegetacao/pedra_1.glb), com versão de longe.
# São centenas no mapa: forma simples. Material "pedra" (o jogo põe a textura de rocha) e "musgo" em cima.
import math
import random
import pecas as P

pedra = F.material("pedra", (0.50, 0.49, 0.45), rugosidade=0.95)
musgo = F.material("musgo", (0.30, 0.40, 0.16), rugosidade=1.0)
liquen = F.material("liquen", (0.76, 0.74, 0.55), rugosidade=1.0)
LONGE = 0.35
rnd = random.Random(1 * 31)
partes = []
RX = (1.0, 1.35, 0.75)[1 - 1]


def bloco():
    p = P.elip("pedra", (0, 0, RX * 0.18), (RX, RX * rnd.uniform(0.7, 0.95), RX * rnd.uniform(0.45, 0.7)), pedra, detalhe=3, suave=False)
    for v in p.data.vertices:          # faces de lasca: achata uns lados e afunda a base no chão
        c = v.co
        if c.z < -0.2 * RX:
            c.z = -0.2 * RX
        k = math.sin(c.x * 3.1 + 1) * math.cos(c.y * 2.7) * 0.12 * RX
        c.x += k
        c.z += abs(k) * 0.5
    p.data.update()
    F.bagunca(p, 0.05 * RX, semente=1)
    partes.append(p)


def pedra_menor():
    a = rnd.uniform(0, math.tau)
    q = P.elip("pedrinha", (math.cos(a) * RX * 1.05, math.sin(a) * RX * 0.9, 0.05), (RX * 0.3, RX * 0.25, RX * 0.18), pedra, detalhe=2, suave=False)
    F.bagunca(q, 0.03 * RX, semente=1 + 9)
    partes.append(q)


def musgo_em_cima():
    m = P.elip("musgo", (RX * 0.2, -RX * 0.1, RX * 0.5), (RX * 0.45, RX * 0.4, RX * 0.12), musgo, detalhe=2)
    F.bagunca(m, 0.03 * RX, semente=1 + 3)
    partes.append(m)


def liquens():
    for k in range(6):
        a = rnd.uniform(0, math.tau)
        partes.append(P.elip("liquen%d" % k, (math.cos(a) * RX * 0.8, math.sin(a) * RX * 0.65, RX * rnd.uniform(0.1, 0.35)),
                             (RX * 0.15, RX * 0.15, RX * 0.03), liquen, giro=(math.degrees(math.sin(a)) * 1.2, -math.degrees(math.cos(a)) * 1.2, 0), detalhe=1))


PASSOS = [
    ("procurando um desenho de pedra", lambda: P.desenho(DESENHOS, "pedra", 1.5)),
    ("bloco de pedra lascado", bloco),
    ("uma pedra menor do lado", pedra_menor),
    ("musgo em cima", musgo_em_cima),
    ("manchas de líquen", liquens),
    ("juntando", lambda: F.juntar("pedra_1", partes)),
]
