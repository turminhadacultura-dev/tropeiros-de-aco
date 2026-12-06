# Receita: árvore do capão de mata, copa redonda (art/modelos/vegetacao/arvore_capao.glb e _longe.glb).
# Desenho: art/desenhos/vegetacao/caminho.jpg (a árvore laranja da direita e as verdes do meio). ~8 m.
# No jogo a mesma árvore sai de dois jeitos: copa de outono (laranja) e copa verde.
import plantas
from mathutils import Vector

P = plantas.Planta("arvore_capao", DESENHOS, semente=66)
LONGE = 0.3
casca = P.material("casca", "casca_capao", (0.38, 0.29, 0.22))
copa = P.material("copa", "copa_capao", (0.72, 0.38, 0.13))
C = Vector((0.25, 0.1, 3.2))   # onde o tronco abre em galhos


def fazer_tronco():
    P.tronco([(0, 0, -0.3), (0.02, 0, 0.0), (0.1, 0.04, 1.6), C], [0.42, 0.3, 0.25, 0.2], casca, lados=7)


def galhos():
    for fim, curva in (((-1.4, 0.5, 5.2), 0.2), ((1.7, -0.4, 5.0), 0.3), ((0.4, 1.2, 5.8), 0.1), ((0.2, -1.0, 6.0), 0.2)):
        P.galho(C, fim, 0.16, 0.07, casca, curva=curva)


PASSOS = [
    ("procurando o seu desenho (caminho)", lambda: P.desenho(16.0, (-3.0, 10.0, -1.0))),
    ("o tronco", fazer_tronco),
    ("os galhos abrindo", galhos),
    ("a copa: o miolo", lambda: P.bolotas(4, 1.35, 4.4, 0.9, copa, centro=C, chao=1.0)),
    ("a copa: as bolotas de fora", lambda: P.bolotas(8, 1.2, 3.4, 2.1, copa, centro=C, chao=0.4)),
    ("folhinhas soltas na borda da copa", lambda: P.folhas_soltas(90, 0.45, copa)),
    ("juntando tudo numa peça só", P.juntar),
    ("sombreando o miolo da copa", lambda: P.sombrear(3.0)),
]
