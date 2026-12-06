# Receita: erva-mate, arvoreta de copa fechada e redonda (art/modelos/vegetacao/arvore_erva_mate.glb e _longe.glb).
# Vive à sombra das araucárias. ~5 m, tronco curto, copa densa verde-escura. Material "copa_erva".
import plantas
from mathutils import Vector

P = plantas.Planta("arvore_erva_mate", DESENHOS, semente=415)
LONGE = 0.3
casca = P.material("casca", "casca_erva", (0.55, 0.50, 0.43))
copa = P.material("copa", "copa_erva", (0.18, 0.30, 0.12))
C = Vector((0.1, 0.0, 1.6))


def fazer_tronco():
    P.tronco([(0, 0, -0.2), (0.02, 0, 0.6), C], [0.18, 0.15, 0.12], casca, lados=6)
    for fim in ((-0.8, 0.3, 2.8), (0.9, -0.2, 2.9), (0.1, 0.8, 3.2)):
        P.galho(C, fim, 0.09, 0.05, casca, curva=0.15)


PASSOS = [
    ("procurando o seu desenho (caminho)", lambda: P.desenho(8.0, (-3.0, 10.0, -1.0))),
    ("o tronco curto", fazer_tronco),
    ("a copa: o miolo", lambda: P.bolotas(3, 1.15, 4.6, 0.6, copa, centro=(0, 0, 0), chao=2.6)),
    ("a copa: bolotas em volta", lambda: P.bolotas(9, 0.85, 4.3, 1.5, copa, centro=(0, 0, 0), chao=2.0)),
    ("folhinhas soltas", lambda: P.folhas_soltas(60, 0.3, copa)),
    ("juntando tudo numa peça só", P.juntar),
    ("sombreando o miolo", lambda: P.sombrear(1.8)),
]
