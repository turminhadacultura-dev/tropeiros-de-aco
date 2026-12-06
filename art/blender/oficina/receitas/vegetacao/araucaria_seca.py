# Receita: araucária seca, morta (art/modelos/vegetacao/araucaria_seca.glb e _longe.glb).
# ~17 m, cinzenta, só galhos tortos subindo, com forquilhas, sem folhas.
import math
import arvore
from mathutils import Vector

A = arvore.Araucaria("araucaria_seca", DESENHOS, semente=707, H=17.0)
LONGE = 0.2
ANDARES = [(0.42 + 0.11 * k, 3 if k % 2 else 2, 5.0 - 0.7 * k) for k in range(5)]


def andar(k):
    def f():
        z, n, L = ANDARES[k]
        z *= A.H
        pts = A.galhos(z, n, L, z + L * 1.3, lados=5, r=0.2, curva=1.6, cor="seca")
        for p, LL in pts:     # forquilha: um galho fino saindo do meio, mais para cima
            a = p[2]
            d = (p[-1] - p[0]).normalized()
            fim = a + (d * 0.5 + Vector((0, 0, 0.9))).normalized() * LL * 0.45
            meio = (a + fim) / 2 + Vector((A.rnd.uniform(-0.2, 0.2), A.rnd.uniform(-0.2, 0.2), 0))
            A.partes.append(arvore.F.tubo("forquilha", [a, meio, fim], [0.1, 0.06, 0.02], A.m["seca"], lados=4))
    return f


PASSOS = [("procurando o seu desenho (araucaria)", A.desenho),
          ("o tronco seco", lambda: A.tronco(0.6, 0.12, tocos=10, cor="seca"))]
for k in range(len(ANDARES)):
    PASSOS.append(("galhos secos do %dº andar" % (k + 1), andar(k)))
PASSOS += [("juntando tudo numa peça só", A.juntar),
           ("sombreando", lambda: A.sombrear(4.0))]
