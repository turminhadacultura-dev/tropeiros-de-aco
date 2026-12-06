# Receita: araucária gigante centenária (art/modelos/vegetacao/araucaria_gigante.glb e _longe.glb).
# ~25 m; tronco grosso e liso, copa larga e chata no alto (guarda-chuva), pontas bem viradas para cima.
import arvore

A = arvore.Araucaria("araucaria_gigante", DESENHOS, semente=303, H=25.0)
LONGE = 0.12
ANDARES = [(0.74, 7, 9.0, 24.0), (0.80, 7, 7.4, 24.2), (0.86, 6, 5.6, 24.4), (0.92, 6, 4.0, 24.6), (0.97, 5, 2.6, 24.8)]
pontas = {}


def andar(k):
    def galhos():
        z, n, L, alvo = ANDARES[k]
        pontas[k] = A.galhos(z * A.H, n, L, alvo, r=0.28, curva=3.2, lados=4)
    def folhas():
        A.tufos(pontas[k], raio=2.3, altura=1.5, meio=False)
    return galhos, folhas


PASSOS = [("procurando o seu desenho (araucaria)", A.desenho),
          ("erguendo o tronco centenário de 25 metros", lambda: A.tronco(1.0, 0.45, segs=12, tocos=9))]
for k in range(len(ANDARES)):
    g, f = andar(k)
    PASSOS.append(("galhos do %dº andar do guarda-chuva" % (k + 1), g))
    PASSOS.append(("tufos de folhas do %dº andar" % (k + 1), f))
PASSOS += [("o tufo do topo", lambda: A.tufo_topo(2.0, 1.5)),
           ("juntando tudo numa peça só", A.juntar),
           ("sombreando o miolo da copa", lambda: A.sombrear(9.0))]
