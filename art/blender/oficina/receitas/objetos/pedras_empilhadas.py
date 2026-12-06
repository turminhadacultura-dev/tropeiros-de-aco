# Receita: pedras empilhadas (marco de caminho dos tropeiros) (art/modelos/objetos/pedras_empilhadas.glb). ~0,9 m.
import random
import pecas as P

partes = []


def pilha():
    rnd = random.Random(11)
    z, r = 0.0, 0.32
    for k in range(4):
        h = r * rnd.uniform(0.45, 0.6)
        g = rnd.uniform(0.42, 0.55)
        m = F.material("pedra%d" % k, (g, g * 0.97, g * 0.92))
        p = P.elip("pedra%d" % k, (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), z + h), (r, r * rnd.uniform(0.8, 1.0), h), m,
                   giro=(0, 0, rnd.uniform(0, 360)), detalhe=2, suave=False)
        F.bagunca(p, r * 0.06, semente=k)
        partes.append(p)
        z += h * 1.8
        r *= 0.75


def musgo():
    m = F.material("musgo", (0.25, 0.38, 0.12), rugosidade=1.0)
    partes.append(P.elip("musgo", (0.15, -0.1, 0.12), (0.16, 0.12, 0.08), m, detalhe=1))


def seta_pintada():
    v = F.material("tinta_vermelha", (0.72, 0.18, 0.10))
    partes.append(F.caixa("seta", (0.0, -0.3, 0.32), (0.22, 0.01, 0.04), v, giro=(-12, 0, 0)))
    for d in (-1, 1):
        partes.append(F.caixa("seta_ponta%d" % (d + 1), (0.1, -0.3, 0.32 + d * 0.025), (0.09, 0.01, 0.035), v, giro=(-12, d * 40, 0)))


PASSOS = [
    ("procurando um desenho das pedras", lambda: P.desenho(DESENHOS, "pedras", 1.0)),
    ("empilhando quatro pedras", pilha),
    ("musgo no pé", musgo),
    ("seta pintada de vermelho", seta_pintada),
    ("juntando", lambda: F.juntar("pedras_empilhadas", partes)),
]
