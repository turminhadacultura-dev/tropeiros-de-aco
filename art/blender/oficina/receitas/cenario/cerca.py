# Receita: lance de cerca de madeira da beira da estrada (art/modelos/cenario/cerca.glb). 3 m (eixo X), ~1,1 m.
# Do desenho estrada.png: moirões roliços tortos e duas varas pregadas; os lances se emendam pelas pontas.
import random
import pecas as P

madeira = F.material("cerca", (0.42, 0.30, 0.19))
madeira_clara = F.material("cerca_clara", (0.62, 0.48, 0.32))
madeira_velha = F.material("cerca_velha", (0.50, 0.44, 0.36))
capim = F.material("capim", (0.55, 0.55, 0.25), rugosidade=1.0)
rnd = random.Random(6)
partes = []


def moiroes():
    for k, x in enumerate((-1.5, 0.0, 1.5)):
        m = F.tora("moirao%d" % k, (x, 0, -0.2), (x + rnd.uniform(-0.04, 0.04), rnd.uniform(-0.03, 0.03), 1.15), 0.075, madeira, madeira_clara, lados=6)
        F.bagunca(m, 0.01, semente=k)
        partes.append(m)


def varas():
    for k, z in enumerate((0.5, 0.92)):
        v = F.tora("vara%d" % k, (-1.6, -0.08, z + rnd.uniform(-0.03, 0.03)), (1.6, -0.08, z + rnd.uniform(-0.05, 0.05)), 0.045,
                   madeira_velha if k else madeira, madeira_clara, lados=6)
        F.bagunca(v, 0.008, semente=10 + k)
        partes.append(v)


def capim_no_pe():
    for k, x in enumerate((-1.5, 0.0, 1.5)):
        partes.append(F.tufo("capim%d" % k, (x, 0, 0), 0.18, 0.3, capim, pontas=6, semente=k))


PASSOS = [
    ("procurando o desenho da estrada", lambda: P.desenho(DESENHOS, "cerca", 1.4)),
    ("três moirões tortos", moiroes),
    ("duas varas pregadas", varas),
    ("capim no pé dos moirões", capim_no_pe),
    ("juntando", lambda: F.juntar("cerca", partes)),
]
