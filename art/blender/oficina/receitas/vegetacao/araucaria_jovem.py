# Receita: araucária jovem (art/modelos/vegetacao/araucaria_jovem.glb e _longe.glb). ~4,8 m.
# Pela referência araucaria.png: já tem a forma de candelabro, em miniatura, com pompons redondos.
import arvore

A = arvore.Araucaria("araucaria_jovem", DESENHOS, semente=505, H=4.8)
LONGE = 0.35
ANDARES = [(0.55, 5, 1.25, 3.9), (0.68, 5, 1.0, 4.2), (0.8, 4, 0.7, 4.5)]
pontas = {}


def andar(k):
    def galhos():
        z, n, L, alvo = ANDARES[k]
        pontas[k] = A.galhos(z * A.H, n, L, alvo, r=0.06, curva=2.2)
    def folhas():
        A.tufos(pontas[k], raio=0.48, altura=0.4, meio=False)
    return galhos, folhas


PASSOS = [("procurando o seu desenho (araucaria)", A.desenho),
          ("o tronquinho", lambda: A.tronco(0.16, 0.05, segs=6, lados=6, tocos=2))]
for k in range(len(ANDARES)):
    g, f = andar(k)
    PASSOS.append(("galhos do %dº andar" % (k + 1), g))
    PASSOS.append(("pompons do %dº andar" % (k + 1), f))
PASSOS += [("o pompom do topo", lambda: A.tufo_topo(0.55, 0.4)),
           ("juntando tudo numa peça só", A.juntar),
           ("sombreando por dentro", lambda: A.sombrear(1.6))]
