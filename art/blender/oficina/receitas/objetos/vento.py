# Receita: touceira de capim-rabo-de-burro, alta e dourada, com plumas (art/modelos/objetos/vento.glb). ~1,5 m.
import math
import random
import pecas as P

talo = F.material("talo", (0.60, 0.55, 0.30), rugosidade=1.0)
folha = F.material("folha_capim", (0.55, 0.52, 0.25), rugosidade=1.0)
pluma = F.material("pluma", (0.92, 0.82, 0.60), rugosidade=1.0)
partes = []
rnd = random.Random(5)


def folhas():
    for k in range(12):
        a = rnd.uniform(0, math.tau)
        h = rnd.uniform(0.4, 0.75)
        d = (math.cos(a), math.sin(a))
        partes.append(P.linha("folha%d" % k, P.curva((d[0] * 0.04, d[1] * 0.04, 0), (d[0] * 0.15, d[1] * 0.15, h), (d[0] * 0.4, d[1] * 0.4, h * 0.55), 5),
                              0.018, folha, lados=3, raio_fim=0.003))


def talos_e_plumas():
    for k in range(14):
        a = rnd.uniform(0, math.tau)
        lean = rnd.uniform(0.1, 0.35)
        h = rnd.uniform(1.0, 1.5)
        p0 = (math.cos(a) * 0.05, math.sin(a) * 0.05, 0)
        p2 = (p0[0] + math.cos(a) * (lean * h + 0.1), p0[1] + math.sin(a) * (lean * h + 0.1), h)
        p1 = (p0[0] + math.cos(a) * lean * h * 0.4, p0[1] + math.sin(a) * lean * h * 0.4, h * 0.6)
        partes.append(P.linha("talo%d" % k, P.curva(p0, p1, p2, 4), 0.01, talo, lados=4, raio_fim=0.005))
        partes.append(P.elip("pluma%d" % k, p2, (0.035, 0.035, 0.13), pluma, giro=(math.degrees(-math.sin(a) * lean), math.degrees(math.cos(a) * lean), 0), detalhe=1))


PASSOS = [
    ("procurando um desenho do capim", lambda: P.desenho(DESENHOS, "vento", 1.6)),
    ("folhas compridas na base", folhas),
    ("talos altos com plumas douradas", talos_e_plumas),
    ("juntando", lambda: F.juntar("vento", partes)),
]
