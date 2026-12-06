# Receita: araucária adulta madura (art/modelos/vegetacao/araucaria_adulta.glb e _longe.glb).
# ~19 m; copa em cúpula: galhos em andares, pontas subindo em candelabro, tufos nas pontas.
import arvore

A = arvore.Araucaria("araucaria_adulta", DESENHOS, semente=101, H=19.0)
LONGE = 0.12
ANDARES = [(0.58, 6, 6.2, 16.4), (0.66, 6, 5.4, 16.9), (0.74, 5, 4.4, 17.5), (0.83, 5, 3.3, 18.0), (0.91, 5, 2.3, 18.5)]
pontas = {}


def andar(k):
    def galhos():
        z, n, L, alvo = ANDARES[k]
        pontas[k] = A.galhos(z * A.H, n, L, alvo, r=0.2, lados=4)
    def folhas():
        A.tufos(pontas[k], raio=2.0, altura=1.45, meio=False)
    return galhos, folhas


PASSOS = [("procurando o seu desenho (araucaria)", A.desenho),
          ("erguendo o tronco de 19 metros", lambda: A.tronco(0.66, 0.34, tocos=6))]
for k in range(len(ANDARES)):
    g, f = andar(k)
    PASSOS.append(("galhos do %dº andar da copa" % (k + 1), g))
    PASSOS.append(("tufos de folhas do %dº andar" % (k + 1), f))
PASSOS += [("o tufo do topo", lambda: A.tufo_topo(1.8, 1.4)),
           ("juntando tudo numa peça só", A.juntar),
           ("sombreando o miolo da copa", lambda: A.sombrear(6.5))]
